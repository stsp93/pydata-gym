import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const base =
  process.env.VITE_BASE_PATH ||
  (process.env.VITE_STATIC_DEMO === "true" ? "./" : "/");

export default defineConfig({
  base,
  plugins: [react(), tailwindcss()],
  worker: {
    format: "es",
  },
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
