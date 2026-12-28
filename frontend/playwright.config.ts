import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',

  fullyParallel: false,

  forbidOnly: !!process.env['CI'],

  retries: process.env['CI'] ? 1 : 0,

  workers: 1,

  timeout: 30000,

  outputDir: 'e2e/test-results',

  reporter: [
    ['list'],
    [
      'html',
      {
        outputFolder: 'e2e/playwright-report',
        open: 'never',
      },
    ],
  ],

  use: {
    baseURL: 'http://localhost:4201',

    trace: 'retain-on-failure',

    screenshot: 'only-on-failure',

    video: 'off',
  },

  projects: [
    {
      name: 'chromium',

      use: {
        ...devices['Desktop Chrome'],
      },
    },
  ],

  webServer: {
    command: 'npx ng serve --port 4201 --host localhost',

    url: 'http://localhost:4201',

    reuseExistingServer: !process.env['CI'],

    timeout: 180000,
  },
});