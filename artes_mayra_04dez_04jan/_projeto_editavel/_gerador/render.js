// Renderiza cada HTML do manifest em PNG e reporta transbordo de conteúdo.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const man = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const only = process.argv[3];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const issues = [];
  for (const m of man) {
    if (only && !m.html.includes(only)) continue;
    await page.setViewportSize({ width: m.w, height: m.h });
    await page.goto('file://' + m.html);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => [...document.images].every(i => i.complete));
    const r = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll('.content').forEach(c => {
        let k = 1;
        // ajuste automático: reduz a escala da tipografia até caber (mín. 0,74)
        while ((c.scrollHeight > c.clientHeight + 1 || c.scrollWidth > c.clientWidth + 1) && k > 0.74) {
          k = +(k - 0.02).toFixed(2); c.style.setProperty('--k', k);
        }
        if (k < 1) { c.setAttribute('data-escala', k); out.push('escala ' + k); }
        if (c.scrollHeight > c.clientHeight + 1) out.push('OVERFLOW ' + (c.scrollHeight - c.clientHeight) + 'px');
      });
      const fams = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + f.weight + f.style);
      return { out, fams: fams.length };
    });
    if (r.out.length) issues.push(m.html.split('_projeto_editavel/')[1] + ': ' + r.out.join(', '));
    if (r.fams === 0) issues.push(m.html + ': fontes não carregadas');
    if (r.out.length) fs.writeFileSync(m.html, '<!DOCTYPE html>\n' + (await page.evaluate(() => document.documentElement.outerHTML)));
    await page.screenshot({ path: m.png, clip: { x: 0, y: 0, width: m.w, height: m.h } });
  }
  await browser.close();
  console.log(issues.length ? issues.join('\n') : 'sem transbordo');
})();
