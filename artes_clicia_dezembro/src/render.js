// Uso: node render.js <arquivo.html> <pasta_saida>
// Exporta cada .slide como PNG no tamanho exato (id = nome do arquivo).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  for (const el of await page.$$('.slide')) {
    const id = await el.getAttribute('id');
    await el.screenshot({ path: path.join(out, id + '.png') });
    console.log(id);
  }
  await browser.close();
})();
