import { expect, test } from '@playwright/test';

const PRODUCTS = ['aws-bedrock-agentcore', 'amazon-aurora-dsql'];

test('Companies → Amazon → AgentCore → 首选资料 takes three clicks', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Amazon', exact: true }).click();
  await page.locator('main .card').getByRole('link', { name: 'Bedrock AgentCore' }).click();
  await expect(page).toHaveURL(/aws-bedrock-agentcore/);
  const first = page.locator('[data-picks] a').first();
  await expect(first).toHaveAttribute('target', '_blank');
  await expect(first).toHaveAttribute('href', /^https:/);
});

test('the Lab in the DSQL learning path stays on the site', async ({ page }) => {
  await page.goto('/products/amazon-aurora-dsql');
  await expect(page.locator('[data-picks]').getByRole('link', { name: /本仓库 Lab/ })).toHaveAttribute('href', '/products/amazon-aurora-dsql/lab');
});

test('Amazon first screen shows the business layout, products and how it makes money', async ({ page }) => {
  await page.goto('/companies/amazon');
  for (const card of await page.locator('.cards.four > li').all()) await expect(card).toBeInViewport({ ratio: 1 });
  await expect(page.locator('.cards.four > li')).toHaveCount(4);
});

for (const slug of PRODUCTS) {
  test(`${slug}: no video, walkthrough or GIF request on first load`, async ({ page }) => {
    const requests: string[] = [];
    page.on('request', (r) => requests.push(r.url()));
    await page.goto(`/products/${slug}`, { waitUntil: 'networkidle' });
    // Scrolling would trigger lazy images too.
    await page.mouse.wheel(0, 20000);
    await page.waitForLoadState('networkidle');
    expect(requests.filter((u) => /youtube|ytimg|storylane|\.gif|fonts\.g/i.test(u))).toEqual([]);
  });

  test(`${slug}: a hash opens the folded section`, async ({ page }) => {
    await page.goto(`/products/${slug}#section-8`);
    await expect(page.locator('#section-8')).toHaveAttribute('open', '');
    await expect(page.locator('#section-8 summary')).toBeInViewport();
    await page.goto(`/products/${slug}#flow`);
    await expect(page.locator('#flow')).toBeInViewport();
  });

  test(`${slug}: every job card states the relation`, async ({ page }) => {
    await page.goto(`/products/${slug}`);
    const cards = page.locator('#jobs ~ ul.cards > li');
    expect(await cards.count()).toBeGreaterThan(0);
    for (const card of await cards.all()) await expect(card.locator('.relation')).toBeVisible();
  });

  test(`${slug}: no horizontal page scroll on a phone`, async ({ page }) => {
    await page.setViewportSize({ width: 360, height: 800 });
    await page.goto(`/products/${slug}`);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
  });
}
