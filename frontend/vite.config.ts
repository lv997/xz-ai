import { fileURLToPath, URL } from "node:url";

import { defineConfig, loadEnv } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const proxyTarget = env.VITE_DEV_API_PROXY_TARGET || "http://127.0.0.1:8765";
  const base = env.VITE_PUBLIC_BASE_PATH || "/xzai/";

  return {
    base,
    plugins: [vue()],
    resolve: {
      alias: {
        "@": fileURLToPath(new URL("./src", import.meta.url))
      }
    },
    server: {
      host: "127.0.0.1",
      proxy: {
        "/xzai/api/health": {
          target: proxyTarget,
          changeOrigin: true,
          rewrite: () => "/health"
        },
        "/xzai/api": {
          target: proxyTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/xzai\/api/, "/api")
        },
        "/api": {
          target: proxyTarget,
          changeOrigin: true
        }
      }
    }
  };
});
