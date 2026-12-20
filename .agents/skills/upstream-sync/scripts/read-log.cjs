const origin = 'https://kuaigeyun.com';
const days = process.argv.slice(2);
let stage = '检查日期参数';

async function readGroups(page, requestedDays) {
  const panel = page.getByRole('tabpanel', { name: '全部', exact: true });
  const groups = [];
  for (const day of requestedDays) {
    stage = day + ' 日期组缺失、重复或边界不明，请在「全部」核对';
    const heading = panel.getByText(day, { exact: true }).filter({ visible: true });
    await heading.first().waitFor();
    const texts = await heading.evaluateAll(nodes => nodes
      .filter(node => !node.closest('nav,button,[role="navigation"]'))
      .map(node => node.parentElement.innerText));
    if (texts.length !== 1 || !texts[0].startsWith(day + '\n') ||
        /\n\d{4}-\d{2}-\d{2}(?:\n|$)/.test(texts[0])) throw new Error();
    groups.push(texts[0]);
  }
  return groups;
}

async function main() {
  if (!days.length || new Set(days).size !== days.length ||
      days.some(day => !/^\d{4}-\d{2}-\d{2}$/.test(day) ||
        new Date(day).toISOString().slice(0, 10) !== day)) throw new Error();
  stage = '独立采集需要 Node 18+，请指定新版 Node 或使用浏览器导入';
  if (Number(process.versions.node.split('.')[0]) < 18) throw new Error();
  stage = '请检查 riveredge-frontend 的 Playwright 依赖';
  const { chromium } = require('../../../../kuaigeyun-mes/riveredge-frontend/node_modules/playwright');
  const { KUAIGEYUN_USERNAME: username, KUAIGEYUN_PASSWORD: password, ...env } = process.env;
  stage = '请同时配置账号和密码环境变量，或全部移除后手动登录';
  if (!!username !== !!password) throw new Error();
  stage = '无法启动 Chromium，请检查 Playwright 浏览器安装及图形会话';
  const browser = await chromium.launch({ channel: 'chromium', headless: !!username, env });
  try {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, locale: 'zh-CN' });
    page.setDefaultTimeout(30000);
    stage = '无法打开工作台，请检查网络';
    await page.goto(origin + '/system/dashboard/workplace', { waitUntil: 'domcontentloaded' });
    if (username) {
      stage = '登录页地址或表单不符，已停止填写';
      const isLogin = url => url.origin === origin && url.pathname === '/login';
      await page.waitForURL(isLogin);
      const user = page.getByPlaceholder('请输入用户名');
      await user.waitFor();
      if (!isLogin(new URL(page.url()))) throw new Error();
      await user.fill(username);
      if (!isLogin(new URL(page.url()))) throw new Error();
      await page.getByPlaceholder('请输入密码').fill(password);
      await page.getByRole('button', { name: /^登\s*录$/ }).click();
    } else {
      console.error('请在打开的 Chromium 中完成登录（5 分钟内），无需在终端输入密码。');
    }
    stage = '未进入工作台，请检查登录状态、验证提示或更新日志入口';
    const log = page.getByRole('button', { name: /更新日志/ });
    await log.waitFor({ timeout: username ? 60000 : 300000 });
    if (new URL(page.url()).origin !== origin) throw new Error();
    await log.click();
    await page.getByRole('tab', { name: '全部', exact: true }).click();
    console.log(JSON.stringify(await readGroups(page, days)));
  } finally {
    await browser.close();
  }
}

module.exports = { readGroups };

if (require.main === module) main().catch(() => {
  console.error(stage);
  process.exitCode = 1;
});
