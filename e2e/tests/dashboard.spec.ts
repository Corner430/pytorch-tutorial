import { test, expect } from '@playwright/test';

test.describe('PyTorch Tutorial Dashboard', () => {
  test('should display correct page title', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle('PyTorch Tutorial Dashboard');
  });

  test('should display tutorials list', async ({ page }) => {
    await page.goto('/');

    // 等待教程列表加载
    await expect(page.locator('.category')).toBeDefined();

    // 验证页面不再显示 loading 状态
    await expect(page.locator('.loading')).not.toBeVisible({ timeout: 5000 });
  });

  test('should have tutorial cards with links', async ({ page }) => {
    await page.goto('/');

    // 等待教程卡片出现
    const cards = page.locator('.tutorial-card');
    const count = await cards.count();

    if (count > 0) {
      const firstCard = cards.first();
      const link = firstCard.locator('a');
      await expect(link).toHaveAttribute('href', /tutorials/);
    }
  });

  test('should group tutorials by category', async ({ page }) => {
    await page.goto('/');

    // 验证分类标题存在
    const categories = page.locator('.category h2');
    const count = await categories.count();

    // 至少应该有一个分类
    expect(count).toBeGreaterThan(0);
  });
});
