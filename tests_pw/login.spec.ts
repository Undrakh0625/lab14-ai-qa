import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// TODO Ажил 3: AI-ийн санал болгосон (self-healing) локатортой тест
// TODO Ажил 3: getByRole('button', { name: 'Нэвтрэх' }) семантик локатортой тест

// Ажил 3 — self-healing: Gemini-ийн санал болгосон локатор (Python-оос TS руу хөрвүүлсэн).
// form.auth-form зөвхөн шинэчилсэн дизайнд байгаа тул demo-v2.html-ийг шууд заана.
test('self-healing локатор — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('form.auth-form').getByRole('button', { name: 'Нэвтрэх' }).click();
});

// Ажил 3 — семантик локатор: id, class-аас хамаарахгүй, хэрэглэгчид харагдах дүр + нэрээр.
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
