import { defineConfig } from '@playwright/test'

const port = Number(process.env.AGENTSHIELD_PLAYWRIGHT_PORT ?? 5173)
const origin = `http://127.0.0.1:${port}`

export default defineConfig({
  testDir: './tests',
  use: { channel: 'chrome', baseURL: origin },
  webServer: {
    command: `npm run dev -- --port ${port}${port === 5173 ? "" : " --bypass-lock"}`,
    url: origin,
    reuseExistingServer: false,
  },
})
