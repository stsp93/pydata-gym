import type { ExecuteResponse } from "../types/api";

export type PyodideRuntimeState =
  | "idle"
  | "booting"
  | "loading_packages"
  | "running"
  | "ready"
  | "error";

export interface PyodideStatus {
  state: PyodideRuntimeState;
  message: string;
  pythonVersion: string;
}

type StatusListener = (status: PyodideStatus) => void;

const EXEC_TIMEOUT_MS = 15_000;

interface PendingExecution {
  id: number;
  mode: "run" | "test";
  resolve: (result: ExecuteResponse) => void;
  timer: ReturnType<typeof setTimeout> | null;
}

function getDemoDataBaseUrl(): string {
  const base = import.meta.env.BASE_URL || "/";
  const resolved = new URL(base, window.location.href).href;
  return `${resolved.endsWith("/") ? resolved : `${resolved}/`}demo-data/`;
}

class PyodideRuntimeManager {
  private worker: Worker | null = null;
  private nextId = 1;
  private pending: PendingExecution | null = null;
  private queue: Array<() => void> = [];
  private listeners = new Set<StatusListener>();
  private status: PyodideStatus = {
    state: "idle",
    message: "Python WASM loads on first run",
    pythonVersion: "3.12 (Pyodide WASM)",
  };

  getStatus(): PyodideStatus {
    return this.status;
  }

  subscribe(listener: StatusListener): () => void {
    this.listeners.add(listener);
    listener(this.status);
    return () => {
      this.listeners.delete(listener);
    };
  }

  private setStatus(next: PyodideStatus): void {
    this.status = next;
    for (const listener of this.listeners) {
      listener(next);
    }
  }

  private ensureWorker(): Worker {
    if (this.worker) return this.worker;

    const worker = new Worker(new URL("./pyodideWorker.ts", import.meta.url), {
      type: "module",
    });

    worker.onmessage = (event: MessageEvent) => {
      const msg = event.data as
        | {
            type: "status";
            state: PyodideRuntimeState;
            message: string;
            pythonVersion?: string;
          }
        | { type: "exec_start"; id: number }
        | { type: "result"; id: number; payload: ExecuteResponse };

      if (msg.type === "status") {
        this.setStatus({
          state: msg.state,
          message: msg.message,
          pythonVersion: msg.pythonVersion || this.status.pythonVersion,
        });
        return;
      }

      if (msg.type === "exec_start" && this.pending && this.pending.id === msg.id) {
        const active = this.pending;
        active.timer = setTimeout(() => {
          if (!this.pending || this.pending.id !== active.id) return;
          this.terminateAndFailTimeout(active);
        }, EXEC_TIMEOUT_MS);
        return;
      }

      if (msg.type === "result" && this.pending && this.pending.id === msg.id) {
        const active = this.pending;
        if (active.timer) clearTimeout(active.timer);
        this.pending = null;
        active.resolve(msg.payload);
        this.drainQueue();
      }
    };

    worker.onerror = (err) => {
      const msg = err.message || "Pyodide Web Worker crashed";
      this.setStatus({
        state: "error",
        message: msg,
        pythonVersion: this.status.pythonVersion,
      });
      if (this.pending) {
        const active = this.pending;
        if (active.timer) clearTimeout(active.timer);
        this.pending = null;
        active.resolve({
          mode: active.mode,
          success: false,
          all_passed: false,
          timed_out: false,
          exit_code: 1,
          duration_ms: 0,
          stdout: "",
          stderr: msg,
          tests:
            active.mode === "test"
              ? [{ name: "Worker error", passed: false, message: msg, line: null }]
              : [],
          figures: [],
          progress: null,
        });
      }
      worker.terminate();
      this.worker = null;
      this.drainQueue();
    };

    this.worker = worker;
    return worker;
  }

  warmUp(): void {
    if (this.worker) return;
    const worker = this.ensureWorker();
    worker.postMessage({ type: "init", dataBaseUrl: getDemoDataBaseUrl() });
  }

  private terminateAndFailTimeout(active: PendingExecution): void {
    this.worker?.terminate();
    this.worker = null;
    this.pending = null;
    this.setStatus({
      state: "idle",
      message: "Worker restarted after timeout",
      pythonVersion: this.status.pythonVersion,
    });
    active.resolve({
      mode: active.mode,
      success: false,
      all_passed: false,
      timed_out: true,
      exit_code: 124,
      duration_ms: EXEC_TIMEOUT_MS,
      stdout: "",
      stderr: `Execution timed out after ${EXEC_TIMEOUT_MS / 1000}s (check for infinite loops).`,
      tests:
        active.mode === "test"
          ? [
              {
                name: "Execution timeout",
                passed: false,
                message: `Timed out after ${EXEC_TIMEOUT_MS / 1000}s`,
                line: null,
              },
            ]
          : [],
      figures: [],
      progress: null,
    });
    this.drainQueue();
  }

  private drainQueue(): void {
    const next = this.queue.shift();
    if (next) next();
  }

  execute(code: string, mode: "run" | "test", testCode: string): Promise<ExecuteResponse> {
    return new Promise<ExecuteResponse>((resolve) => {
      const start = () => {
        const id = this.nextId++;
        this.pending = { id, mode, resolve, timer: null };
        const worker = this.ensureWorker();
        worker.postMessage({
          type: "execute",
          id,
          code,
          mode,
          testCode,
          dataBaseUrl: getDemoDataBaseUrl(),
        });
      };

      if (this.pending) {
        this.queue.push(start);
      } else {
        start();
      }
    });
  }
}

export const pyodideRuntime = new PyodideRuntimeManager();
