import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const target = process.env.AGENTSHIELD_FRONTEND_API_ORIGIN ?? 'http://127.0.0.1:8000'
const endpoint = new URL(target)
if (!['127.0.0.1', 'localhost', '[::1]'].includes(endpoint.hostname) ||
    !['http:', 'https:'].includes(endpoint.protocol) || target !== endpoint.origin) {
  throw new Error('Development proxy requires an explicit loopback origin.')
}
const proxy = {
  '^/api/v1/(?:tools|policies|authorisations|audit-events|research/dataset|demo/(?:scenarios|comparison|session(?:/end)?)|decisions/[0-9a-f-]{36})(?:\\?|$)': { target, changeOrigin: true },
  '^/health(?:\\?|$)': { target, changeOrigin: true },
}
export default defineConfig({
  plugins: [react()],
  server: { host: '127.0.0.1', port: 5173, strictPort: true, proxy },
  preview: { host: '127.0.0.1', port: 4173, strictPort: true, proxy },
})
