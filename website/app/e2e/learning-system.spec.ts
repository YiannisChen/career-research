import fs from 'node:fs';
import { expect, test } from '@playwright/test';
import { parse } from 'yaml';

const path = parse(fs.readFileSync('../../knowledge/paths.yaml', 'utf8'))[0];
const slugs: string[] = path.modules.flatMap((m: { concepts: string[] }) => m.concepts);

for (const width of [390, 1280]) {
  test(`product → concept → path → product, ${width}px`, async ({ page, context }) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto('/products/amazon-aurora-dsql');
    await page.locator('#needs a[data-term]').first().click();
    await expect(page.locator('.term-pop')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('.term-pop')).toHaveCount(0);
    await page.locator('#needs a[data-term]').first().click();
    await page.locator('.term-pop a').click();
    await expect(page).toHaveURL(/learning\/concepts\//);
    await page.locator('.crumbs a').nth(1).click();
    await expect(page).toHaveURL(/learning\/paths\/database$/);
    const [product] = await Promise.all([context.waitForEvent('page'), page.locator('main a[href="/products/amazon-aurora-dsql"]').click()]);
    await expect(product.locator('#needs')).toBeVisible();
  });

  test(`pages read without sideways scrolling, ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 844 });
    for (const url of [`/learning/paths/${path.id}`, ...slugs.map((s) => `/learning/concepts/${s}`), '/products/amazon-aurora-dsql', '/products/amazon-aurora', '/learning']) {
      await page.goto(url);
      expect(await page.evaluate(() => document.documentElement.scrollWidth), url).toBeLessThanOrEqual(width);
    }
  });
}

test('answers start folded, and a self mark reaches the prompt and the path', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await page.goto('/learning/concepts/b-plus-tree');
  await expect(page.locator('#check details[open]')).toHaveCount(0);
  await page.locator('[data-mastery]').selectOption('explain');
  await page.goto('/learning/concepts/clustered-index');
  await page.getByRole('button', { name: '复制学习提示词' }).click();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toContain('B+ 树：能讲');
  expect(copied).not.toContain('{{marks}}');
  await page.goto('/learning/paths/database');
  await expect(page.locator('[data-mark-of="b-plus-tree"]').first()).toHaveText('能讲');
});
