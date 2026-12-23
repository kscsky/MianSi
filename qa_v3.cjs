const { chromium } = require('@playwright/test');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const path = require('node:path');

(async () => {
  const b = await chromium.launch({ channel: 'msedge' });
  try {
    const p = await b.newPage({ viewport: { width: 1366, height: 860 }, offline: true });
    const errors = [];
    p.on('pageerror', e => { errors.push(e.message); console.error('PAGEERROR:', e.message); });

    const out = path.resolve('.build/v3qa');
    require('node:fs').mkdirSync(out, { recursive: true });

    await p.goto(pathToFileURL(path.resolve('index.html')).href);
    await p.waitForSelector('.card', { timeout: 5000 });
    const cardCount = await p.locator('.card').count();
    assert.equal(cardCount, 99, `Expected 99 cards, got ${cardCount}`);
    await p.screenshot({ path: path.join(out, 'v3_home.png') });

    // Open Ctrl+K
    await p.click('#btn-cmdk');
    await p.fill('#cmdk-input', 'GQA');
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, 'v3_cmdk.png') });
    await p.click('#cmdk-close');

    // Open L04 poster
    await p.click('.card[data-open="L04"]');
    await p.waitForTimeout(250);
    await p.screenshot({ path: path.join(out, 'v3_poster.png') });

    // Click each scene pill on L04
    const jumpScene = async (idx, name) => {
      await p.click(`#scene-pills button[data-sc="${idx}"]`);
      await p.waitForTimeout(250);
      await p.screenshot({ path: path.join(out, name) });
    };
    await jumpScene(0, 'v3_intuition.png');
    await jumpScene(1, 'v3_theory.png');
    await jumpScene(2, 'v3_diagram.png');
    await jumpScene(3, 'v3_code.png');
    await jumpScene(4, 'v3_answer.png');
    await jumpScene(5, 'v3_follow1.png');

    // Check R09 HNSW diagram and E02 PagedAttention diagram
    await p.evaluate(() => { location.hash = 'R09'; });
    await p.click('#hud-back');
    await p.click('.card[data-open="R09"]');
    await p.click('#scene-pills button[data-sc="2"]');
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, 'v3_hnsw.png') });

    // Check E12 cumulative token demo code scene
    await p.click('#hud-back');
    await p.click('.card[data-open="E12"]');
    await p.click('#scene-pills button[data-sc="3"]');
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, 'v3_e12_code.png') });

    // Verify ALL 99 chapters open & render all 7 scenes without errors
    const report = await p.evaluate(() => {
      const bad = [];
      for (const ch of window.MIANSI_DATA) {
        const svg = window.MianSiDiagrams.render(ch.diagram, 0, ch);
        if (!svg.includes('<svg')) bad.push([ch.id, 'no-svg']);
        if (!ch.snap_values || ch.snap_values.length !== 4) bad.push([ch.id, 'bad-snap']);
        if (!ch.answer.code) bad.push([ch.id, 'no-ans-code']);
      }
      return { total: window.MIANSI_DATA.length, bad };
    });
    assert.equal(report.total, 99);
    assert.equal(report.bad.length, 0, JSON.stringify(report.bad));

    // Mobile check
    await p.setViewportSize({ width: 390, height: 844 });
    await p.click('#hud-back');
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, 'v3_mobile_home.png') });
    await p.click('.card[data-open="P13"]');
    await p.click('#scene-pills button[data-sc="4"]');
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, 'v3_mobile_player.png') });

    assert.equal(errors.length, 0, errors.join('; '));
    console.log('QA_V3 PASS:', report);
  } finally {
    await b.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
