const { execFileSync } = require('node:child_process');
const { chromium } = require('../../../../kuaigeyun-mes/riveredge-frontend/node_modules/playwright');

async function readLog(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new Error('请指定 YYYY-MM-DD');
  const origin = 'https://kuaigeyun.com';
  const browser = await chromium.launch({ channel: 'msedge' });
  try {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, locale: 'zh-CN' });
    page.setDefaultTimeout(60000);
    await page.goto(origin + '/system/dashboard/workplace', { waitUntil: 'domcontentloaded' });
    await page.waitForURL(url => url.origin === origin && url.pathname === '/login');
    const user = page.getByPlaceholder('请输入用户名');
    await user.waitFor();
    const credentials = JSON.parse(execFileSync('pwsh.exe', ['-NoProfile', '-NonInteractive', '-Command',
      "$ErrorActionPreference='Stop'; Get-Content -Raw -LiteralPath (Join-Path $env:LOCALAPPDATA 'StartechMES/upstream-sync.dpapi') | ConvertTo-SecureString | ConvertFrom-SecureString -AsPlainText"
    ], { encoding: 'utf8', windowsHide: true, stdio: ['ignore', 'pipe', 'ignore'] }));
    const login = new URL(page.url());
    if (login.origin !== origin || login.pathname !== '/login') throw new Error('登录地址不符');
    await user.fill(credentials.username);
    await page.getByPlaceholder('请输入密码').fill(credentials.password);
    await page.getByRole('button', { name: /^登\s*录$/ }).click();
    const log = page.getByRole('button', { name: /更新日志/ }).or(page.getByText('更新日志', { exact: true })).first();
    try {
      await log.click({ timeout: 90000 });
    } catch {
      console.error(new URL(page.url()).pathname === '/login' ? '仍在登录页' : '已离开登录页，未找到更新日志');
      throw new Error('无法打开日志');
    }
    const panel = page.getByRole('tabpanel', { name: '全部', exact: true });
    const heading = panel.getByText(date, { exact: true }).filter({ visible: true });
    await heading.first().waitFor();
    const groups = await heading.evaluateAll(nodes => nodes.filter(node => !node.closest('nav,button,[role="navigation"]')).map(node => node.parentElement.innerText));
    if (groups.length !== 1 || !groups[0].startsWith(date + '\n') || /\n\d{4}-\d{2}-\d{2}\n/.test(groups[0])) {
      throw new Error('日期组缺失或边界不明确，请在工作台人工核对');
    }
    console.log(groups[0]);
  } finally {
    await browser.close();
  }
}

readLog(process.argv[2]).catch(error => {
  console.error(error.name, error.stack?.match(/read-log\.cjs:\d+/)?.[0]);
  console.error(error.message.startsWith('日期组') ? error.message : '未取得日志。请检查日期、浏览器、网站登录状态及本机凭据。');
  process.exitCode = 1;
});
