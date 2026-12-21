import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import type { ProxyOptions } from 'vite'
import { defineConfig } from 'vite'

const apiTarget = process.env.VITE_PROXY_TARGET || 'http://127.0.0.1:8000'

function apiProxy(): ProxyOptions {
  return {
    target: apiTarget,
    changeOrigin: true,
    bypass(req) {
      // Keep React Router pages on the SPA; only forward API/XHR requests.
      const accept = req.headers.accept ?? ''
      if (accept.includes('text/html')) {
        return '/index.html'
      }
    },
  }
}

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      '/auth': apiProxy(),
      '/stores': apiProxy(),
      '/products': apiProxy(),
      '/categories': apiProxy(),
      '/product-types': apiProxy(),
      '/vendors': apiProxy(),
      '/compartments': apiProxy(),
      '/inventory': apiProxy(),
      '/purchases': apiProxy(),
      '/purchase-items': apiProxy(),
      '/bills': apiProxy(),
      '/bill-items': apiProxy(),
      '/product-suggestions': apiProxy(),
      '/category-suggestions': apiProxy(),
      '/ai': apiProxy(),
    },
  },
})
