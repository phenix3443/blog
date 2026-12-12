import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { chromium } from 'playwright';

const server = spawn('python3', ['-u', '-m', 'http.server', '0', '--bind', '127.0.0.1', '--directory', 'public'], {
  stdio: ['ignore', 'pipe', 'ignore'],
});
let browser;
try {
  const base = await new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error('测试服务器启动超时')), 10000);
    server.once('error', reject);
    server.once('exit', code => reject(new Error(`测试服务器退出：${code}`)));
    server.stdout.on('data', data => {
      const port = String(data).match(/port (\d+)/)?.[1];
      if (port) {
        clearTimeout(timeout);
        resolve(`http://127.0.0.1:${port}`);
      }
    });
  });
  browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => {
    if (response.url().startsWith(base) && response.status() >= 400) {
      errors.push(`${response.status()} ${response.url()}`);
    }
  });
  const screenshots = join(tmpdir(), 'blog-fixit-validation');
  await mkdir(screenshots, { recursive: true });
  await page.goto(base, { waitUntil: 'networkidle' });
  assert.equal(await page.title(), "phenix3443's blog");
  assert.equal(await page.locator('html').getAttribute('lang'), 'zh-CN');
  assert.equal(await page.locator('link[rel="canonical"]').getAttribute('href'), 'https://blog.panghuli.cn/');
  assert.equal(await page.locator('.summary').count(), 10);
  assert.ok(await page.locator('.contribution-graph').count() > 0);
  assert.equal(await page.locator('.home-profile').getAttribute('data-fullscreen') !== null, true);
  const statisticIds = ['site_uv', 'site_pv'];
  for (const id of statisticIds) {
    assert.equal(await page.locator(`#header-desktop .header-stats-pill #visitor_${id}`).count(), 1);
    assert.equal(await page.locator(`#header-desktop .header-stats-pill #visitor_${id}`).innerText(), '—');
  }
  assert.equal(await page.locator('footer .footer-line.visitor').count(), 0);
  assert.match(await page.locator('footer .footer-line.powered').innerText(), /由\s*Hugo\s*与\s*FixIt\s*驱动/);
  assert.match(await page.locator('#header-desktop .header-stats-pill').innerText(), /\d+\s*篇.*\d+.*字.*\d+\s*图/s);
  assert.equal(await page.getByRole('button', { name: /blog 子菜单/ }).count(), 0);
  await page.screenshot({ path: join(screenshots, 'home-desktop.png') });

  await page.getByRole('button', { name: '搜索', exact: true }).first().click();
  await page.getByRole('searchbox').fill('Chezmoi');
  await page.locator('.aa-Item').first().waitFor();
  assert.match(await page.locator('.aa-Item').first().innerText(), /Chezmoi/i);
  await page.getByRole('button', { name: 'Close Search Dialog' }).click();

  await page.getByRole('button', { name: '切换主题', exact: true }).first().click();
  await page.getByRole('button', { name: '切换主题', exact: true }).first().click();
  assert.equal(await page.locator('html').getAttribute('data-theme-mode'), 'dark');
  await page.reload({ waitUntil: 'networkidle' });
  assert.equal(await page.locator('html').getAttribute('data-theme-mode'), 'dark');
  await page.screenshot({ path: join(screenshots, 'home-dark.png') });

  for (const path of ['/archives/', '/categories/', '/tags/', '/about/', '/posts/cryptography-in-blockchain/']) {
    const response = await page.goto(base + path, { waitUntil: 'networkidle' });
    assert.equal(response.status(), 200, path);
    if (path.includes('cryptography')) {
      assert.ok(await page.locator('.katex').count() > 0, '公式应由 KaTeX 渲染');
      await page.screenshot({ path: join(screenshots, 'article.png') });
    }
    if (path === '/about/') assert.match(await page.locator('main').innerText(), /I['’]m phenix3443/);
    if (path === '/archives/') {
      assert.ok(await page.locator('main a[href*="/posts/"]').count() > 0);
      assert.ok(await page.locator('main a[href="/archives/page/2/"]').count() > 0);
    }
  }

  await page.goto(base + '/posts/ethereum/uniswap/v2/uniswap-v2-overview/', { waitUntil: 'networkidle' });
  const figure = page.locator('#content figure.post-figure').filter({ has: page.locator('img[src*="xyz"]') });
  assert.equal(await figure.count(), 1, '单独成段的图片应渲染为 figure');
  const offsets = await figure.locator('img').evaluate(img => {
    const box = img.getBoundingClientRect();
    const column = document.querySelector('#content').getBoundingClientRect();
    return [box.left - column.left, column.right - box.right];
  });
  assert.ok(offsets[0] > 0 && Math.abs(offsets[0] - offsets[1]) <= 1, `图片应居中：${offsets}`);
  const indents = await page.evaluate(() => {
    const indent = el => el && parseFloat(getComputedStyle(el).textIndent) / parseFloat(getComputedStyle(el).fontSize);
    return [indent(document.querySelector('#content > p')), indent(document.querySelector('#content li')), indent(document.querySelector('#content figure')), indent(document.querySelector('#content > p *'))];
  });
  assert.deepEqual(indents, [2, 0, 0, 0], `正文段落首行缩进两字，列表、图片和段内元素不缩进：${indents}`);

  await page.setViewportSize({ width: 1920, height: 900 });
  const figureSize = async (path, src) => {
    await page.goto(base + path, { waitUntil: 'networkidle' });
    const img = page.locator(`#content figure.post-figure img[src*="${src}"]`);
    await img.scrollIntoViewIfNeeded();
    await img.evaluate(el => el.decode());
    return img.evaluate(el => [el.clientWidth, el.getBoundingClientRect().height, innerHeight, parseFloat(getComputedStyle(document.documentElement).fontSize)]);
  };
  const [smallWidth] = await figureSize('/posts/geth/geth-node/', 'geth-node.drawio.svg');
  assert.equal(smallWidth, 401, `图按自身宽度显示，不放大：${smallWidth}`);
  const [tallWidth, tallHeight, viewport, rem] = await figureSize('/posts/taiko/taiko-contracts/', 'TaikoL1.svg');
  assert.ok(tallHeight <= viewport - 10 * rem + 1, `图高不超过视口减 10rem：${tallHeight}/${viewport}`);
  assert.ok(Math.abs(tallWidth / tallHeight - 748.97 / 1805) < 0.02, `限高时保持宽高比：${tallWidth}x${tallHeight}`);

  const phone = await browser.newContext({ viewport: { width: 375, height: 812 }, hasTouch: true, isMobile: true });
  const viewerPage = await phone.newPage();
  viewerPage.on('pageerror', error => errors.push(error.message));
  await viewerPage.goto(base + '/posts/taiko/taiko-core/', { waitUntil: 'networkidle' });
  const zoomLink = viewerPage.getByRole('link', { name: '数据流图' });
  await zoomLink.scrollIntoViewIfNeeded();
  await zoomLink.tap();
  const viewer = viewerPage.getByRole('dialog');
  await viewer.locator('.lg-current.lg-zoomable .lg-image').waitFor();
  await viewer.getByRole('button', { name: '缩小' }).waitFor();
  await viewer.getByRole('button', { name: '放大' }).tap();
  await viewerPage.waitForFunction(() => new DOMMatrix(getComputedStyle(document.querySelector('.lg-current .lg-image')).transform).a > 1);
  await viewerPage.keyboard.press('Escape');
  await viewerPage.locator('.lg-container.lg-show').waitFor({ state: 'detached' });
  assert.ok(await zoomLink.evaluate(link => link === document.activeElement), '关闭查看器后焦点回到配图链接');
  await phone.close();

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base, { waitUntil: 'networkidle' });
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), '手机页面不应横向溢出');
  await page.locator('#menu-toggle-mobile').click();
  await page.locator('#header-mobile').getByRole('link', { name: '关于', exact: true }).click();
  await page.waitForURL('**/about/');
  await page.screenshot({ path: join(screenshots, 'about-mobile.png') });
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto(base + '/posts/openclaw-architecture/', { waitUntil: 'networkidle' });
  await page.locator('#header-desktop .language-switch button').click();
  await page.locator('#fi-submenu-language-desktop a', { hasText: 'English' }).click();
  await page.waitForURL('**/en/posts/openclaw-architecture/');
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
  assert.match(await page.locator('h1').innerText(), /OpenClaw/i);

  const statsContext = await browser.newContext();
  await statsContext.route('https://blog.panghuli.cn/**', async route => {
    const url = new URL(route.request().url());
    const response = await statsContext.request.get(base + url.pathname + url.search);
    await route.fulfill({ response });
  });
  const fixtureCounts = { page_pv: 11, page_uv: 7, today_pv: 30, today_uv: 19, site_pv: 1000, site_uv: 300 };
  let counterLoads = 0;
  await statsContext.route('https://blog.panghuli.cn/api/visitor-stats', route => {
    counterLoads += 1;
    assert.equal(route.request().method(), 'POST');
    return route.fulfill({ contentType: 'application/json', body: JSON.stringify(fixtureCounts) });
  });
  const statsPage = await statsContext.newPage();
  for (const path of ['/', '/posts/cryptography-in-blockchain/']) {
    await statsPage.goto('https://blog.panghuli.cn' + path, { waitUntil: 'networkidle' });
    for (const id of ['site_uv', 'site_pv']) {
      assert.equal(await statsPage.locator(`#header-desktop .header-stats-pill #visitor_${id}`).count(), 1);
      assert.equal(await statsPage.locator(`#header-desktop .header-stats-pill #visitor_${id}`).innerText(), String(fixtureCounts[id]));
    }
  }
  assert.equal(counterLoads, 2, '每页只加载一次计数服务');
  await statsContext.close();
  assert.deepEqual(errors, []);
  console.log(`首页、搜索、主题切换、归档、分类、标签、关于、公式、配图居中、手机上点开配图缩放、手机导航及六项访问统计集成检查通过。截图：${screenshots}`);
} finally {
  await browser?.close();
  server.kill();
}
