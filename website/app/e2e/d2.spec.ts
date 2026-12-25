import { expect, test } from '@playwright/test';

const PRODUCTS = ['aws-bedrock-agentcore', 'amazon-aurora-dsql'];
const MODULES = ['', '/architecture', '/competitors', '/resources', '/lab', '/careers'];
const PAGES = ['/companies', '/companies/amazon', '/companies/amazon/competitors', '/jobs', ...PRODUCTS.flatMap((p) => MODULES.map((m) => `/products/${p}${m}`))];

test('Companies → Amazon → AgentCore → official guide takes three clicks', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Amazon', exact: true }).click();
  await page.locator('#layout ~ ul').getByRole('link', { name: 'Bedrock AgentCore' }).click();
  const guide = page.locator('#try').getByRole('link', { name: '官方开发指南' });
  await expect(guide).toHaveAttribute('target', '_blank');
  await expect(guide).toBeInViewport();
});

test('Amazon first screen shows the business layout, products and how it makes money', async ({ page }) => {
  await page.goto('/companies/amazon');
  await expect(page.locator('.stats')).toBeInViewport({ ratio: 1 });
  const cards = page.locator('#layout ~ ul > li');
  await expect(cards).toHaveCount(4);
  for (const card of await cards.all()) await expect(card.getByRole('heading')).toBeInViewport();
});

test('company filters live in the URL and survive going back', async ({ page }) => {
  await page.goto('/companies');
  const visible = page.locator('[data-item]:visible');
  await expect(visible).toHaveCount(24);
  await page.getByText('金融科技', { exact: true }).first().click();
  await page.getByText('列表', { exact: true }).click();
  await expect(visible).toHaveCount(4);
  await expect(page).toHaveURL(/industry=/);
  await page.getByRole('link', { name: 'Stripe', exact: true }).click();
  await page.goBack();
  await expect(visible).toHaveCount(4);
  await expect(page.locator('.directory')).toHaveAttribute('data-view', 'list');
});

test('jobs: open roles by default, filters, pages and scroll position', async ({ page }) => {
  await page.goto('/jobs');
  const visible = page.locator('[data-item]:visible');
  await expect(visible).toHaveCount(50);
  await expect(page.locator('[data-item]:visible[data-status=past]')).toHaveCount(0);
  await page.getByRole('button', { name: '2', exact: true }).click();
  await expect(page).toHaveURL(/page=2/);
  await page.locator('.pager').scrollIntoViewIfNeeded();
  await page.evaluate(() => scrollTo(0, 1500));
  const before = await page.evaluate(() => scrollY);
  const link = visible.nth(14).locator('a.title');
  await link.click();
  await page.goBack();
  await expect(page).toHaveURL(/page=2/);
  await expect.poll(() => page.evaluate(() => scrollY)).toBeGreaterThan(before - 400);
  await page.getByRole('combobox', { name: '公司' }).selectOption('Amazon');
  await page.getByText('实习', { exact: true }).first().click();
  for (const row of await visible.all()) await expect(row).toHaveAttribute('data-company', 'Amazon');
});

test('a job link that opens in a new tab works without scripts', async ({ browser }) => {
  const page = await (await browser.newContext({ javaScriptEnabled: false })).newPage();
  await page.goto('/jobs');
  await expect(page.locator('a.title').first()).toHaveAttribute('href', /^\/jobs\/JOB-/);
});

for (const slug of PRODUCTS) {
  test(`${slug}: every module has its own URL and is reachable from the tabs`, async ({ page }) => {
    await page.goto(`/products/${slug}`);
    for (const m of MODULES.slice(1)) {
      await page.locator(`.tabs a[href="/products/${slug}${m}"]`).click();
      await expect(page).toHaveURL(new RegExp(`${slug}${m}$`));
      await expect(page.locator('.tabs a[aria-current=page]')).toHaveAttribute('href', `/products/${slug}${m}`);
    }
  });

  test(`${slug}: every job row states the relation`, async ({ page }) => {
    await page.goto(`/products/${slug}/careers`);
    const rows = page.locator('#jobs .job-rows > li');
    expect(await rows.count()).toBeGreaterThan(0);
    for (const row of await rows.all()) await expect(row.locator('.relation')).toBeVisible();
  });

  test(`${slug}: videos show a thumbnail and load YouTube only after a click`, async ({ page }) => {
    const requests: string[] = [];
    page.on('request', (r) => requests.push(r.url()));
    await page.goto(`/products/${slug}/resources`, { waitUntil: 'networkidle' });
    await expect(page.locator('.video img').first()).toBeVisible();
    expect(requests.filter((u) => /youtube|ytimg/.test(u))).toEqual([]);
    await page.locator('.video button').first().click();
    await expect(page.locator('.video iframe')).toHaveAttribute('src', /youtube-nocookie/);
  });

  test(`${slug}: the architecture diagram enlarges`, async ({ page }) => {
    await page.goto(`/products/${slug}/architecture`);
    await page.locator('#diagram .diagram').first().click();
    await expect(page.locator('dialog.lightbox svg')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('dialog.lightbox')).not.toBeVisible();
  });
}

test('the DSQL lab link stays on the site', async ({ page }) => {
  await page.goto('/products/amazon-aurora-dsql/resources');
  await expect(page.locator('[data-picks]').getByRole('link', { name: /本仓库 Lab/ })).toHaveAttribute('href', '/products/amazon-aurora-dsql/lab');
});

test('no third-party media on first load, and no horizontal scroll on a phone', async ({ page }) => {
  test.setTimeout(90_000);
  const requests: string[] = [];
  page.on('request', (r) => requests.push(r.url()));
  await page.setViewportSize({ width: 360, height: 800 });
  for (const url of PAGES) {
    await page.goto(url, { waitUntil: 'networkidle' });
    expect(await page.evaluate(() => document.documentElement.scrollWidth), url).toBeLessThanOrEqual(360);
  }
  expect(requests.filter((u) => /youtube|ytimg|storylane|\.gif|fonts\.g/i.test(u))).toEqual([]);
});
