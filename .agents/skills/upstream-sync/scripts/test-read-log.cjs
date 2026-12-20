const assert = require('node:assert/strict');
const test = require('node:test');
const { chromium } = require('../../../../kuaigeyun-mes/riveredge-frontend/node_modules/playwright');
const { readGroups } = require('./read-log.cjs');

test('同一页面读取两天，排除日期导航并拒绝重复日期组', async () => {
  const browser = await chromium.launch({ channel: 'chromium' });
  try {
    const page = await browser.newPage();
    const dates = ['2026-12-18', '2026-12-19'];
    const groups = dates.map(day => day + '\n修复\n标题\n说明 ' + day);
    const html = groups.map(group => '<section>' + group.split('\n')
      .map(line => '<div>' + line + '</div>').join('') + '</section>').join('');
    await page.setContent('<div role="tabpanel" aria-label="全部"><button>' +
      dates[0] + '</button>' + html + '</div>');
    assert.deepEqual(await readGroups(page, dates), groups);
    await page.setContent('<div role="tabpanel" aria-label="全部">' + html + html + '</div>');
    await assert.rejects(readGroups(page, dates));
  } finally {
    await browser.close();
  }
});
