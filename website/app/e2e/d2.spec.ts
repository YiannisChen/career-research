import fs from 'node:fs';
import { expect, test } from '@playwright/test';
import { parse } from 'yaml';

// Counts come from the content, so editing it does not break the tests.
const plan: string[] = parse(fs.readFileSync('../../knowledge/learning-plan.yaml', 'utf8')).current ?? [];

const PRODUCTS = ['aws-bedrock-agentcore', 'amazon-aurora-dsql', 'databricks-lakebase', 'databricks-mlflow'];
const MODULES = ['', '/architecture', '/competitors', '/resources', '/lab', '/careers'];
const PAGES = ['/companies', '/companies/amazon', '/companies/amazon/competitors', '/companies/databricks', '/companies/databricks/business', '/companies/stripe/resources', '/learning', '/learning/cs', '/learning/projects', '/learning/industry', '/strategy', '/jobs', ...PRODUCTS.flatMap((p) => MODULES.map((m) => `/products/${p}${m}`))];

test('Companies → Amazon → AWS → AgentCore → official guide and competitors', async ({ page, context }) => {
  await page.goto('/companies');
  await page.getByRole('link', { name: 'Amazon', exact: true }).click();
  await expect(page).toHaveURL(/companies\/amazon$/);
  const [product] = await Promise.all([context.waitForEvent('page'), page.locator('#layout ~ ul').getByRole('link', { name: 'Bedrock AgentCore' }).click()]);
  await product.waitForLoadState();
  await expect(page).toHaveURL(/companies\/amazon$/);
  await expect(product.getByRole('link', { name: '官方开发指南' }).first()).toHaveAttribute('target', '_blank');
  await product.locator('.tabs a', { hasText: '竞品与取舍' }).click();
  await expect(product).toHaveURL(/agentcore\/competitors$/);
});

test('Companies → Databricks → Lakebase and MLflow open beside the company page', async ({ page, context }) => {
  await page.goto('/companies');
  await page.getByRole('link', { name: 'Databricks', exact: true }).click();
  await page.locator('.tabs a', { hasText: 'Products' }).click();
  await expect(page).toHaveURL(/databricks\/products$/);
  for (const name of ['Lakebase', 'MLflow']) {
    const [product] = await Promise.all([context.waitForEvent('page'), page.locator('.card.feature a', { hasText: name }).click()]);
    await product.waitForLoadState();
    await expect(product.locator('h1')).toContainText(name);
    await product.close();
  }
});

test('a role previews beside the list, and a modified click is left to the browser', async ({ page, context }) => {
  await page.goto('/jobs');
  await page.getByRole('searchbox').fill('backend');
  const link = page.locator('[data-item]:visible a.title').first();
  await link.click();
  await expect(page.locator('dialog.drawer [data-job]')).toBeVisible();
  await expect(page).toHaveURL(/jobs\?q=backend$/);
  await page.getByRole('button', { name: '关闭 ✕' }).last().click();
  await expect(page.locator('dialog.drawer')).not.toBeVisible();
  const [tab] = await Promise.all([context.waitForEvent('page'), link.click({ modifiers: ['ControlOrMeta'] })]);
  await tab.waitForLoadState();
  await expect(tab).toHaveURL(/jobs\/JOB-/);
  await expect(page.locator('dialog.drawer')).not.toBeVisible();
});

test('Learning is the front page and lists six categories with their own URLs', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Learning');
  await expect(page.locator('[data-active] .lib')).toHaveCount(plan.length);
  for (const id of ['dsa', 'python', 'cs', 'projects', 'interview', 'industry']) {
    await page.goto(`/learning/${id}`);
    await expect(page.locator('.tabs a[aria-current=page]')).toHaveAttribute('href', `/learning/${id}`);
    expect(await page.locator('[data-entry]').count()).toBeGreaterThan(3);
    for (const a of await page.locator('[data-entry] a.lib-name[href^=http]').all()) await expect(a).toHaveAttribute('target', '_blank');
  }
});

test('marking a resource puts it under 继续学习 and survives a reload', async ({ page }) => {
  await page.goto('/learning/projects');
  await page.getByRole('button', { name: '标为正在学：mini-SWE-agent' }).click();
  await page.locator('.lab-card .star').first().click();
  await page.goto('/learning');
  await expect(page.locator('[data-active] .lib')).toHaveCount(plan.length + 2);
  await page.reload();
  await expect(page.locator('[data-active]')).toContainText('mini-SWE-agent');
  await page.locator('[data-active] .lib', { hasText: 'mini-SWE-agent' }).locator('.star').click();
  await expect(page.locator('[data-active] .lib')).toHaveCount(plan.length + 1);
});

test('search and filters on the library', async ({ page }) => {
  await page.goto('/learning');
  await page.getByRole('searchbox', { name: '搜索全部资料' }).fill('neetcode');
  await expect(page.locator('[data-library] [data-entry]:visible', { hasText: 'NeetCode Roadmap' })).toHaveCount(1);
  await page.goto('/learning/python');
  await page.getByText('Reference', { exact: true }).first().click();
  await expect(page).toHaveURL(/level=reference/);
  for (const card of await page.locator('[data-entry]:visible').all()) await expect(card).toHaveAttribute('data-level', 'reference');
  await page.getByRole('searchbox', { name: '搜索资料' }).fill('zzzz');
  await expect(page.locator('[data-empty]')).toBeVisible();
});

test('own links stay in the browser, and labs and product research link both ways', async ({ page, context }) => {
  await page.goto('/learning/python');
  await page.locator('[data-note-form] [name=name]').fill('Cheat Sheet');
  await page.locator('[data-note-form] [name=url]').fill('https://example.com/sheet');
  await page.getByRole('button', { name: '添加' }).click();
  await page.reload();
  await expect(page.locator('[data-note-list]').getByRole('link', { name: 'Cheat Sheet' })).toHaveAttribute('target', '_blank');
  await page.goto('/learning/projects');
  await page.locator('.lab-card h3 a').first().click();
  await expect(page).toHaveURL(/\/lab$/);
  await page.goto('/learning/projects');
  const [product] = await Promise.all([context.waitForEvent('page'), page.locator('.lab-card').getByRole('link', { name: /产品研究/ }).first().click()]);
  await expect(product).toHaveURL(/\/products\//);
});

test('Strategy states the conclusion on the first screen and ends with the open questions', async ({ page }) => {
  await page.goto('/companies');
  await page.locator('.topbar').getByRole('link', { name: 'Strategy' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toContainText('AI Systems');
  await expect(page.locator('.chain')).toBeInViewport();
  for (const id of ['me', 'market', 'roles', 'gaps', 'next', 'open']) await expect(page.locator(`#${id}`)).toBeAttached();
  await expect(page.locator('main')).not.toContainText('2027-02 至 04');
});

test('Amazon first screen shows the business layout, products and how it makes money', async ({ page }) => {
  await page.goto('/companies/amazon');
  await expect(page.locator('.stats')).toBeInViewport({ ratio: 1 });
  const cards = page.locator('#layout ~ ul > li');
  expect(await cards.count()).toBeGreaterThan(1);
  for (const card of await cards.all()) await expect(card.getByRole('heading')).toBeInViewport();
});

test('company filters live in the URL and survive going back', async ({ page }) => {
  await page.goto('/companies');
  const visible = page.locator('[data-item]:visible');
  await expect(visible.first()).toBeVisible();
  const all = await visible.count();
  await page.getByText('金融科技', { exact: true }).first().click();
  await page.getByText('列表', { exact: true }).click();
  await expect.poll(() => visible.count()).toBeLessThan(all);
  const filtered = await visible.count();
  await expect(page).toHaveURL(/industry=/);
  await page.getByRole('link', { name: 'Stripe', exact: true }).click();
  await page.goBack();
  await expect(visible).toHaveCount(filtered);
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
  await visible.nth(14).locator('a.title').click();
  await expect(page.locator('dialog.drawer [data-job] h1')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page).toHaveURL(/page=2/);
  expect(await page.evaluate(() => scrollY)).toBeGreaterThan(before - 400);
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

  test(`${slug}: videos load YouTube only after a click`, async ({ page }) => {
    test.skip(!slug.startsWith('a'), 'thumbnails were fetched for the two AWS products only');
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
  expect(requests.filter((u) => !u.startsWith("http://localhost") && /youtube|ytimg|storylane|\.gif|fonts\.g/i.test(u))).toEqual([]);
});
