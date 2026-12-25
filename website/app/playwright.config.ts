import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: 'e2e',
  use: { baseURL: 'http://localhost:4322', channel: 'chrome', viewport: { width: 1440, height: 900 }, trace: 'off' },
  webServer: { command: 'npm run preview -- --port 4322', url: 'http://localhost:4322/companies', reuseExistingServer: false },
});
