/// <reference lib="webworker" />

const PYODIDE_VERSION = "0.27.5";
const PYODIDE_BASE_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const PYODIDE_MJS_URL = `${PYODIDE_BASE_URL}pyodide.mjs`;

interface PyodideInstance {
  runPythonAsync: (code: string) => Promise<unknown>;
  runPython: (code: string) => unknown;
  loadPackage: (packages: string | string[]) => Promise<void>;
  loadPackagesFromImports: (code: string) => Promise<void>;
  FS: {
    mkdirTree: (path: string) => void;
    writeFile: (path: string, data: string, opts?: { encoding: string }) => void;
  };
  globals: {
    get: (name: string) => unknown;
    set: (name: string, value: unknown) => void;
  };
}

interface InitMessage {
  type: "init";
  dataBaseUrl: string;
}

interface ExecuteMessage {
  type: "execute";
  id: number;
  code: string;
  mode: "run" | "test";
  testCode: string;
  dataBaseUrl: string;
}

type WorkerRequest = InitMessage | ExecuteMessage;

const ctx = self as unknown as DedicatedWorkerGlobalScope;

let pyodidePromise: Promise<PyodideInstance> | null = null;
const loadedPackages = new Set<string>();
let pythonVersion = "3.12 (Pyodide WASM)";

const HARNESS_BRIDGE_PY = `
import ast
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

import runner_harness

def _execute_in_pyodide(user_code: str, mode: str, test_code: str) -> str:
    os.environ["LAB_DATA_DIR"] = "/datasets"
    os.environ["MPLBACKEND"] = "Agg"
    os.environ["MPLCONFIGDIR"] = "/tmp/.mplconfig"
    Path("/tmp/.mplconfig").mkdir(parents=True, exist_ok=True)

    workdir = Path(tempfile.mkdtemp(prefix="ml_lab_run_", dir="/tmp"))
    prev_cwd = os.getcwd()
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    success = True
    all_passed = False
    tests = []
    figures = []

    try:
        os.chdir(workdir)
        sys.path.insert(0, str(workdir))
        for mod_name in ("solution", "submission"):
            sys.modules.pop(mod_name, None)

        captured_paths = runner_harness._setup_matplotlib_capture(
            workdir, user_code + "\\n" + (test_code if mode == "test" else "")
        )

        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            if mode == "run":
                user_file = workdir / "main.py"
                user_file.write_text(user_code, encoding="utf-8")
                ns = {"__name__": "__main__", "__file__": str(user_file)}
                try:
                    exec(compile(user_code, str(user_file), "exec"), ns)
                except BaseException as exc:
                    success = False
                    sys.stderr.write(runner_harness._format_user_traceback(exc, "main.py"))
            else:
                try:
                    parsed = ast.parse(test_code)
                    has_pytest = any(
                        isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
                        for node in parsed.body
                    )
                    if has_pytest:
                        all_passed, tests = runner_harness._run_pytest_suite(
                            workdir, user_code, test_code
                        )
                    else:
                        all_passed, tests = runner_harness._run_flat_assertions(
                            workdir, user_code, test_code
                        )
                    success = all_passed
                except BaseException as exc:
                    success = False
                    all_passed = False
                    sys.stderr.write(runner_harness._format_user_traceback(exc, "tests.py"))
                    tests.append(
                        {
                            "name": "Test runner error",
                            "passed": False,
                            "message": f"{type(exc).__name__}: {exc}",
                            "line": getattr(exc, "lineno", None),
                        }
                    )

        figures = runner_harness._sweep_figures(workdir, captured_paths)
    except BaseException as exc:
        success = False
        all_passed = False
        stderr_buf.write("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
    finally:
        try:
            os.chdir(prev_cwd)
        except Exception:
            os.chdir("/tmp")
        if str(workdir) in sys.path:
            sys.path.remove(str(workdir))
        for mod_name in ("solution", "submission"):
            sys.modules.pop(mod_name, None)
        shutil.rmtree(workdir, ignore_errors=True)

    return json.dumps(
        {
            "mode": mode,
            "success": bool(success),
            "all_passed": bool(all_passed),
            "exit_code": 0 if success else 1,
            "stdout": stdout_buf.getvalue(),
            "stderr": stderr_buf.getvalue(),
            "tests": tests,
            "figures": figures,
        }
    )
`;

function postStatus(
  state: "booting" | "loading_packages" | "running" | "ready" | "error",
  message: string
): void {
  ctx.postMessage({ type: "status", state, message, pythonVersion });
}

function detectExplicitPackages(code: string): string[] {
  const needed = new Set<string>();
  const rules: Array<[RegExp, string]> = [
    [/\b(?:import|from)\s+numpy\b/, "numpy"],
    [/\b(?:import|from)\s+pandas\b/, "pandas"],
    [/\b(?:import|from)\s+matplotlib\b|\.plot\s*\(/, "matplotlib"],
    [/\b(?:import|from)\s+sklearn\b/, "scikit-learn"],
    [/\b(?:import|from)\s+scipy\b/, "scipy"],
    [/\b(?:import|from)\s+pytest\b/, "pytest"],
  ];
  for (const [re, pkg] of rules) {
    if (re.test(code) && !loadedPackages.has(pkg)) {
      needed.add(pkg);
    }
  }
  return Array.from(needed);
}

async function ensurePyodide(dataBaseUrl: string): Promise<PyodideInstance> {
  if (pyodidePromise) return pyodidePromise;

  pyodidePromise = (async () => {
    postStatus("booting", "Loading Python WebAssembly runtime...");

    const [pyodideMod, datasetsRes, harnessRes] = await Promise.all([
      import(/* @vite-ignore */ PYODIDE_MJS_URL) as Promise<{
        loadPyodide: (opts: { indexURL: string }) => Promise<PyodideInstance>;
      }>,
      fetch(`${dataBaseUrl}datasets.json`),
      fetch(`${dataBaseUrl}runner_harness.py`),
    ]);

    if (!datasetsRes.ok) {
      throw new Error(`Failed to fetch datasets.json (HTTP ${datasetsRes.status})`);
    }
    if (!harnessRes.ok) {
      throw new Error(`Failed to fetch runner_harness.py (HTTP ${harnessRes.status})`);
    }

    const [pyodide, datasets, harnessSource] = await Promise.all([
      pyodideMod.loadPyodide({ indexURL: PYODIDE_BASE_URL }),
      datasetsRes.json() as Promise<Record<string, string>>,
      harnessRes.text(),
    ]);

    pyodide.FS.mkdirTree("/datasets");
    pyodide.FS.mkdirTree("/tmp/.mplconfig");
    for (const [filename, content] of Object.entries(datasets)) {
      pyodide.FS.writeFile(`/datasets/${filename}`, content, { encoding: "utf8" });
    }
    pyodide.FS.writeFile("/runner_harness.py", harnessSource, { encoding: "utf8" });

    await pyodide.runPythonAsync(`
import sys
if "/" not in sys.path:
    sys.path.insert(0, "/")
`);
    await pyodide.runPythonAsync(HARNESS_BRIDGE_PY);

    const ver = pyodide.runPython('import sys; sys.version.split()[0]');
    pythonVersion = `${String(ver)} (Pyodide WASM)`;
    postStatus("ready", `Python ${pythonVersion} ready`);
    return pyodide;
  })();

  pyodidePromise.catch(() => {
    pyodidePromise = null;
  });

  return pyodidePromise;
}

async function loadRequiredPackages(
  pyodide: PyodideInstance,
  userCode: string,
  testCode: string
): Promise<void> {
  const combined = `${userCode}\n${testCode}`;
  const missing = detectExplicitPackages(combined);
  if (missing.length > 0) {
    postStatus(
      "loading_packages",
      `Loading ${missing.join(", ")} (cached after first load)...`
    );
    await pyodide.loadPackage(missing);
    for (const pkg of missing) loadedPackages.add(pkg);
  }

  // Also let Pyodide discover any extra prebuilt imports in valid Python code
  for (const snippet of [userCode, testCode]) {
    if (!snippet.trim()) continue;
    try {
      await pyodide.loadPackagesFromImports(snippet);
    } catch {
      // SyntaxError or user-defined local import — let runner_harness report it normally
    }
  }
}

ctx.onmessage = async (event: MessageEvent<WorkerRequest>) => {
  const msg = event.data;

  if (msg.type === "init") {
    try {
      await ensurePyodide(msg.dataBaseUrl);
    } catch (err) {
      postStatus(
        "error",
        err instanceof Error ? err.message : "Failed to initialize Python WASM runtime"
      );
    }
    return;
  }

  if (msg.type === "execute") {
    try {
      const pyodide = await ensurePyodide(msg.dataBaseUrl);
      await loadRequiredPackages(pyodide, msg.code, msg.mode === "test" ? msg.testCode : "");

      // Signal main thread to start the strict execution timeout clock now that downloads finished
      ctx.postMessage({ type: "exec_start", id: msg.id });
      postStatus("running", msg.mode === "test" ? "Running tests..." : "Running Python...");

      const started = performance.now();
      pyodide.globals.set("__lab_user_code", msg.code);
      pyodide.globals.set("__lab_mode", msg.mode);
      pyodide.globals.set("__lab_test_code", msg.mode === "test" ? msg.testCode : "");

      const rawJson = String(
        await pyodide.runPythonAsync(
          "_execute_in_pyodide(__lab_user_code, __lab_mode, __lab_test_code)"
        )
      );
      const durationMs = Math.max(1, Math.round(performance.now() - started));
      const parsed = JSON.parse(rawJson) as Record<string, unknown>;

      postStatus("ready", `Python ${pythonVersion} ready`);
      ctx.postMessage({
        type: "result",
        id: msg.id,
        payload: {
          ...parsed,
          timed_out: false,
          duration_ms: durationMs,
          progress: null,
        },
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      postStatus("ready", `Python ${pythonVersion} ready`);
      ctx.postMessage({
        type: "result",
        id: msg.id,
        payload: {
          mode: msg.mode,
          success: false,
          all_passed: false,
          timed_out: false,
          exit_code: 1,
          duration_ms: 0,
          stdout: "",
          stderr: `Browser Python runtime error: ${message}`,
          tests:
            msg.mode === "test"
              ? [
                  {
                    name: "Pyodide runtime error",
                    passed: false,
                    message,
                    line: null,
                  },
                ]
              : [],
          figures: [],
          progress: null,
        },
      });
    }
  }
};
