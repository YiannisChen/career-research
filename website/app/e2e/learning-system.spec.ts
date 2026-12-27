import fs from 'node:fs';
import { expect, test } from '@playwright/test';
import { parse } from 'yaml';

const dir = '../../knowledge/paths';
const paths = fs.readdirSync(dir).map((f) => parse(fs.readFileSync(`${dir}/${f}`, 'utf8')));
const slugs = fs.readdirSync('../../knowledge/concepts').filter((f) => f !== 'README.md').map((f) => f.slice(0, -3));

for (const width of [390, 1280]) {
  test(`product → concept → path → product, ${width}px`, async ({ page, context }) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto('/products/amazon-aurora-dsql');
    await page.locator('#needs a[data-term]').first().click();
    await expect(page.locator('.term-pop')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('.term-pop')).toHaveCount(0);
    await page.locator('#needs a[data-term]').first().click();
    // From a reading page, the concept opens beside it.
    const [concept] = await Promise.all([context.waitForEvent('page'), page.locator('.term-pop a').click()]);
    await concept.setViewportSize({ width, height: 844 });
    await expect(concept).toHaveURL(/learning\/concepts\//);
    // Breadcrumbs stay in the tab.
    await concept.locator('.crumbs a').nth(1).click();
    await expect(concept).toHaveURL(/learning\/paths\/database$/);
    const [product] = await Promise.all([context.waitForEvent('page'), concept.locator('main a[href="/products/amazon-aurora-dsql"]').first().click()]);
    await expect(product.locator('#needs')).toBeVisible();
  });

  test(`paths and concepts read without sideways scrolling, ${width}px`, async ({ page }) => {
    test.setTimeout(180_000);
    await page.setViewportSize({ width, height: 844 });
    for (const url of [...paths.map((p) => `/learning/paths/${p.id}`), ...slugs.map((s) => `/learning/concepts/${s}`), '/products/amazon-aurora-dsql', '/products/amazon-aurora', '/learning', '/learning/cs', '/learning/eng', '/learning/journeys/mysql-to-dsql', '/learning/journeys/deploy-this-site', '/learning/journeys/reliable-agent-execution', '/learning/plan', '/learning/practice', '/learning/records', '/learning/tasks/V01', '/learning/tasks/V14']) {
      await page.goto(url);
      expect(await page.evaluate(() => document.documentElement.scrollWidth), url).toBeLessThanOrEqual(width);
    }
  });
}

test('the chapter tree follows the path the reader came from, and moves in the same tab', async ({ page, context }) => {
  await page.setViewportSize({ width: 1280, height: 844 });
  await page.goto('/learning/paths/dsa');
  const [concept] = await Promise.all([context.waitForEvent('page'), page.locator('#map a', { hasText: 'B+ 树' }).click()]);
  await concept.setViewportSize({ width: 1280, height: 844 });
  await expect(concept).toHaveURL(/b-plus-tree\?path=dsa$/);
  await expect(concept.locator('.tree [data-path=dsa] a[aria-current=page]')).toContainText('B+ 树');
  await expect(concept.locator('.crumbs a').nth(1)).toHaveText('Data Structures & Algorithms');
  await concept.locator('.tree [data-path=dsa] a', { hasText: '红黑树' }).click();
  await expect(concept).toHaveURL(/red-black-tree\?path=dsa$/);
  await concept.setViewportSize({ width: 390, height: 844 });
  await expect(concept.locator('.tree')).toBeHidden();
  await expect(concept.locator('.tree-fold:not([hidden]) summary').first()).toContainText('知识地图');
});

test('search on the hub finds concepts', async ({ page }) => {
  await page.goto('/learning');
  await page.getByRole('searchbox', { name: '搜索全部资料' }).fill('红黑树');
  await expect(page.locator('[data-results] a[href="/learning/concepts/red-black-tree"]')).toBeVisible();
});

test('reading state: visiting is not reading; a mark is shared across paths and survives export', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  const mark = (slug: string) => page.locator(`[data-mark-of="${slug}"]`).first();
  await page.goto('/learning/concepts/b-plus-tree');
  await expect(page.locator('#check details[open]')).toHaveCount(0);
  await expect(mark('b-plus-tree')).toHaveAttribute('data-read', 'reading');
  await page.locator('[data-read-toggle]').first().click();
  await expect(mark('b-plus-tree')).toHaveAttribute('data-read', 'done');
  await page.reload();
  await expect(page.locator('[data-read-toggle]').last()).toHaveText('✓ 已读 · 撤销');
  for (const path of ['database', 'dsa']) {
    await page.goto(`/learning/paths/${path}`);
    await expect(mark('b-plus-tree')).toHaveAttribute('data-read', 'done');
    await expect(page.locator('.concept-list [data-mark-of="b-plus-tree"] i')).toHaveText('✓');
    await expect(mark('b-plus-tree').locator('b')).toHaveCount(0);
  }
  await page.goto('/learning');
  await expect(page.locator('[data-recent-concepts] .mark')).toHaveAttribute('data-read', 'done');

  await page.goto('/learning/concepts/clustered-index');
  await page.getByRole('button', { name: '复制学习提示词' }).click();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toContain('B+ 树：读过');

  await page.goto('/learning/records');
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: '导出学习数据' }).click()]);
  const file = await download.path();
  await page.evaluate(() => localStorage.clear());
  await page.locator('[data-import]').setInputFiles(file);
  await page.goto('/learning/concepts/b-plus-tree');
  await expect(mark('b-plus-tree')).toHaveAttribute('data-read', 'done');
  // Undo goes back to "opened", not to never seen.
  await page.locator('[data-read-toggle]').first().click();
  await expect(mark('b-plus-tree')).toHaveAttribute('data-read', 'reading');
});

test('the end of a long read only suggests marking it; evidence shows as its own badge', async ({ page }) => {
  await page.clock.install();
  await page.goto('/learning/concepts/class-design-warmup');
  const hint = page.locator('[data-read-hint]');
  await page.locator('[data-read-end]').scrollIntoViewIfNeeded();
  await expect(hint).toBeHidden();
  await page.clock.fastForward('01:00');
  await page.clock.runFor(2000);
  for (let i = 0; i < 50; i++) await page.clock.runFor(1000);
  await expect(hint).toBeVisible();
  const mark = page.locator('.study-bar [data-mark-of]');
  await expect(mark).toHaveAttribute('data-read', 'reading');
  await page.evaluate(() => localStorage.setItem('learning:attempts', JSON.stringify([{ id: '1', task: 'V02', date: '2026-12-01', mode: 'independent', result: 'pass', counts: true }])));
  await page.reload();
  await expect(mark.locator('b')).toHaveText('已验证');
  await expect(mark).toHaveAttribute('data-read', 'reading');
});

test('own notes survive an export and import', async ({ page }) => {
  await page.goto('/learning/concepts/quorum');
  await page.locator('.my-notes summary').click();
  await page.locator('[data-field=questions]').fill('W + R > N 之后还缺什么？');
  await page.locator('[data-field=links]').fill('https://example.com/quorum-sim');
  await page.goto('/learning/records');
  await expect(page.locator('[data-records]')).toContainText('W + R > N');
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: '导出学习数据' }).click()]);
  const file = await download.path();
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await expect(page.locator('[data-records] li')).toHaveCount(0);
  await page.locator('[data-import]').setInputFiles(file);
  await expect(page.locator('[data-records]')).toContainText('W + R > N');
});

test('an engineering case links problem, concepts, build and check', async ({ page, context }) => {
  await page.goto('/learning');
  await page.getByRole('link', { name: '从 MySQL 到 Aurora DSQL' }).click();
  await expect(page.locator('[data-journey]')).toContainText('验证：');
  const [concept] = await Promise.all([context.waitForEvent('page'), page.locator('[data-journey] a[href*="/concepts/b-plus-tree"]').click()]);
  await expect(concept.locator('main')).toContainText('工程案例：');
});

test('only independent, proven work counts, and it comes back for a retest', async ({ page }) => {
  await page.goto('/learning');
  await expect(page.locator('[data-browse] h2')).toHaveText(['继续学习', '知识库', '工程实践']);
  await page.goto('/learning/tasks/V02');
  await expect(page.locator('[data-rubric]')).toBeHidden();
  const record = async (mode: string, proof: string) => {
    if (!(await page.locator('details.record').getAttribute('open') !== null)) await page.locator('details.record summary').click();
    await page.locator(`[name=mode][value=${mode}]`).check();
    await page.locator('[name=result][value=pass]').check();
    await page.locator('[name=proof]').fill(proof);
    await page.getByRole('button', { name: '保存记录' }).click();
  };
  const line = 'PASS V02 2026-12-28 tests=8/8 solution=0123abcd';
  await record('ai', line);
  await expect(page.locator('[data-task-status]')).toContainText('还没有独立证据');
  await record('independent', 'it works');
  await expect(page.locator('[data-record-note]')).toContainText('不计入');
  await record('independent', line);
  await expect(page.locator('[data-task-status]')).toContainText('复测');
  await page.goto('/learning/records');
  await expect(page.locator('[data-attempts]')).toContainText('独立通过一次');
});

test('an answer has to be written before the rubric counts for anything', async ({ page }) => {
  await page.goto('/learning/tasks/V01');
  page.once('dialog', (d) => d.accept());
  await page.getByRole('button', { name: '提交作答，看评分要点' }).click();
  await expect(page.locator('[data-rubric]')).toBeVisible();
  await page.locator('[data-answer]').fill('先看了要点之后才写的作答，'.repeat(5));
  await page.locator('details.record summary').click();
  await page.locator('[data-accept]').check();
  await page.locator('[name=mode][value=independent]').check();
  await page.locator('[name=result][value=pass]').check();
  await page.getByRole('button', { name: '保存记录' }).click();
  await expect(page.locator('[data-record-note]')).toContainText('不计入');
});
