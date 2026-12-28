import {
  test,
  expect,
  Page,
} from '@playwright/test';

const dashboard = {
  total_reports: 3000,
  phishing_reports: 850,
  spam_reports: 900,
  benign_reports: 1250,
  total_campaigns: 24,
  total_indicators: 14641,
  blocklisted_indicators: 3554,
  affected_reports: 800,
  pending_actions: 0,

  severity_distribution: {
    critical: 738,
    high: 112,
    medium: 298,
    low: 1852,
  },

  status_distribution: {
    new: 3000,
  },

  verdict_distribution: {
    phishing: 850,
    spam: 900,
    benign: 1250,
  },
};

const user = {
  id: 1,
  username: 'analyst',
  email: 'analyst@office.example',
  full_name: 'SOC Analyst',
  role: 'analyst',
  is_active: true,
};

const report = {
  id: 2,
  message_id: '<report-0002@mail.example>',
  sender: 'updates@portal1.test',
  sender_domain: 'portal1.test',
  subject: 'Account review #489',
  reported_by: 'user395@office.example',
  reported_at: '2026-12-01T10:00:00Z',
  status: 'new',
  risk_score: 100,
  verdict: 'phishing',
  severity: 'critical',
  url_count: 1,
  attachment_count: 1,
};

const campaign = {
  id: 1,
  campaign_id: 'CMP-TEST-001',
  sender_domain: 'portal1.test',
  subject_pattern: 'account review',
  first_seen: '2026-12-01T10:00:00Z',
  last_seen: '2026-12-01T12:00:00Z',
  report_count: 1,
  status: 'open',
};

const qualityChecks = Array.from(
  { length: 8 },
  (_, index) => ({
    check_id: `DQ${String(index + 1).padStart(2, '0')}`,
    name: `Quality check ${index + 1}`,
    source: 'bronze',
    checked: 3000,
    failed: 0,
    status: 'PASS',
    checked_at: '2026-12-23T10:00:00Z',
  }),
);

async function mockApi(page: Page): Promise<void> {
  await page.route(
    /https?:\/\/(127\.0\.0\.1|localhost):8000\/.*/,
    async (route) => {
      const request = route.request();

      const url = new URL(request.url());

      const path = url.pathname;

      const headers = {
        'Access-Control-Allow-Origin':
          'http://localhost:4201',

        'Access-Control-Allow-Methods':
          'GET, POST, PUT, PATCH, DELETE, OPTIONS',

        'Access-Control-Allow-Headers':
          'Authorization, Content-Type',

        'Access-Control-Allow-Credentials': 'true',
      };

      if (request.method() === 'OPTIONS') {
        await route.fulfill({
          status: 204,
          headers,
        });

        return;
      }

      const respond = async (data: unknown) => {
        await route.fulfill({
          status: 200,
          headers,
          json: data,
        });
      };

      if (path === '/auth/login') {
        await respond({
          access_token: 'mock-access-token',
          token_type: 'bearer',
          expires_in: 3600,
        });

        return;
      }

      if (path === '/auth/me') {
        await respond(user);
        return;
      }

      if (path === '/dashboard/summary') {
        await respond(dashboard);
        return;
      }

      if (path === '/queue') {
        const search = url.searchParams.get('search');

        const empty = search === 'nonexistent';

        await respond({
          total: empty ? 0 : 1,
          page: 1,
          page_size: 20,
          total_pages: empty ? 0 : 1,
          items: empty ? [] : [report],
        });

        return;
      }

      if (path === '/reports/2') {
        await respond({
          ...report,

          reply_to: 'desk@portal1.test',
          reply_to_domain: 'portal1.test',

          body: 'Synthetic email for investigation testing.',

          received_hosts: ['portal1.test'],

          urls: ['https://portal1.test/review'],

          url_domains: ['portal1.test'],

          attachment_hashes: ['a'.repeat(64)],

          has_url: true,
          has_attachment: true,
          domain_mismatch: false,

          verdict: {
            risk_score: 100,
            verdict: 'phishing',
            severity: 'critical',

            blocklisted_types: ['domain'],

            youngest_domain_days: 1,
            promotional_subject: false,

            points: {
              'Blocklisted domain': 60,
              'Sensitive subject term': 20,
              'Domain at most 30 days old': 20,
            },
          },

          indicators: [
            {
              id: 1,
              indicator_type: 'domain',
              indicator_value: 'portal1.test',
              source: 'sender_domain',
              is_blocklisted: true,
              threat_category: 'phishing',
              severity: 'high',
              reputation_score: 0,
              intel_source: 'synthetic_threat_feed',
              domain_age_days: 1,
              is_new_domain: true,
            },
          ],

          campaign_ids: ['CMP-TEST-001'],
        });

        return;
      }

      if (path === '/campaigns') {
        await respond({
          total: 1,
          page: 1,
          page_size: 10,
          total_pages: 1,
          items: [campaign],
        });

        return;
      }

      if (path === '/campaigns/CMP-TEST-001') {
        await respond({
          ...campaign,
          reports: [report],
        });

        return;
      }

      if (path === '/quality/results') {
        await respond(qualityChecks);
        return;
      }

      if (path === '/pipeline/runs') {
        await respond([
          {
            id: 1,
            seed: 42,
            target_layer: 'gold',
            status: 'PASS',
            started_at: '2026-12-23T10:00:00Z',
            finished_at: '2026-12-23T10:00:07Z',
            duration_seconds: 7,
            completed_stages: 9,
            failed_stage: null,

            stages: Array.from(
              { length: 9 },
              (_, index) => ({
                stage: `Pipeline Stage ${index + 1}`,
                module: `module_${index + 1}`,
                status: 'PASS',
                duration_seconds: 0.5,
                exit_code: 0,
              }),
            ),
          },
        ]);

        return;
      }

      await route.fulfill({
        status: 404,
        headers,
        json: {
          detail: 'Unknown test endpoint',
        },
      });
    },
  );
}

async function login(page: Page): Promise<void> {
  await page.goto('/login');

  await page
    .locator('input:not([type="password"]):not([type="hidden"])')
    .first()
    .fill('analyst');

  const password = page.locator('input[type="password"]');

  await password.fill('MockPassword123!');

  await password.press('Enter');

  await expect(page).toHaveURL(/\/dashboard$/);
}

test.beforeEach(async ({ page }) => {
  await mockApi(page);
});

test('Login page is accessible', async ({ page }) => {
  await page.goto('/login');

  await expect(
    page.locator('input[type="password"]'),
  ).toBeVisible();
});

test('Unauthenticated users are redirected', async ({
  page,
}) => {
  await page.goto('/dashboard');

  await expect(page).toHaveURL(/\/login$/);
});

test('Analyst can log in', async ({ page }) => {
  await login(page);

  await expect(
    page.getByRole('heading', {
      name: 'Dashboard',
    }),
  ).toBeVisible();
});

test('Dashboard displays report statistics', async ({
  page,
}) => {
  await login(page);

  await expect(page.getByText('3,000')).toBeVisible();

  await expect(page.getByText('850', {
    exact: true,
  })).toBeVisible();

  await expect(page.getByText('1,250')).toBeVisible();
});

test('Dashboard renders both charts', async ({ page }) => {
  await login(page);

  await expect(page.locator('canvas')).toHaveCount(2);
});

test('Triage queue displays reports', async ({ page }) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Triage Queue',
  }).click();

  await expect(
    page.getByText('Account review #489'),
  ).toBeVisible();
});

test('Triage queue handles empty search results', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Triage Queue',
  }).click();

  await page.getByLabel('Search reported emails')
    .fill('nonexistent');

  await page.getByRole('button', {
    name: 'Apply filters',
  }).click();

  await expect(
    page.getByText('No matching reports'),
  ).toBeVisible();
});

test('Queue rejects an invalid risk range', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Triage Queue',
  }).click();

  await page.getByLabel('Minimum risk').fill('90');

  await page.getByLabel('Maximum risk').fill('20');

  await page.getByRole('button', {
    name: 'Apply filters',
  }).click();

  await expect(
    page.getByText(
      'Minimum risk cannot exceed maximum risk.',
    ),
  ).toBeVisible();
});

test('Email investigation displays risk evidence', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Triage Queue',
  }).click();

  await page.getByText('Account review #489').click();

  await expect(page).toHaveURL(/\/reports\/2$/);

  await expect(
    page.getByText('Blocklisted domain'),
  ).toBeVisible();

  await expect(
    page.getByText('Risk score explanation'),
  ).toBeVisible();
});

test('Campaign explorer lists campaigns', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Campaigns',
  }).click();

  await expect(
    page.getByText('CMP-TEST-001'),
  ).toBeVisible();
});

test('Campaign details open associated reports', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Campaigns',
  }).click();

  await page.getByText('CMP-TEST-001').click();

  await expect(
    page.getByText('Associated emails'),
  ).toBeVisible();

  await page.getByText('Account review #489').click();

  await expect(page).toHaveURL(/\/reports\/2$/);
});

test('Data quality displays eight checks', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Data Quality',
  }).click();

  await expect(page.getByText('DQ01')).toBeVisible();

  await expect(page.getByText('DQ08')).toBeVisible();

  await expect(page.getByText('100%')).toBeVisible();
});

test('Pipeline history supports expand and collapse', async ({
  page,
}) => {
  await login(page);

  await page.getByRole('link', {
    name: 'Data Quality',
  }).click();

  await expect(
    page.getByText('Pipeline Stage 9'),
  ).toBeVisible();

  await page.getByRole('button', {
    name: /Pipeline Run #1/,
  }).click();

  await expect(
    page.getByText('Pipeline Stage 9'),
  ).not.toBeVisible();
});

test('Analyst can sign out', async ({ page }) => {
  await login(page);

  await page.getByRole('button', {
    name: 'Sign out',
  }).click();

  await expect(page).toHaveURL(/\/login$/);
});