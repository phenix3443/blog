// 主题内置的 lightGallery 2.9 有三处要补，主题的初始化参数又不开放配置，只能在事件上处理：
// 关闭后不把焦点还给触发的图片链接；缩小按钮的 aria-label 误用了放大的文案；
// 主题开了 allowMediaOverlap 和 toggleThumb，第一次 Esc 只收起缩略图栏，第二次才关闭。
(() => {
  const gallery = document.getElementById('content');
  if (!gallery) return;
  const labels = { 'lg-close': '关闭', 'lg-zoom-in': '放大', 'lg-zoom-out': '缩小', 'lg-toggle-thumb': '显示或隐藏缩略图', 'lg-download': '下载' };
  let trigger;
  gallery.addEventListener('click', event => { trigger = event.target.closest('a.lightgallery') ?? trigger; }, true);
  gallery.addEventListener('lgAfterOpen', () => {
    for (const [name, label] of Object.entries(labels)) {
      document.querySelectorAll(`.lg-container .${name}`).forEach(button => button.setAttribute('aria-label', label));
    }
  });
  gallery.addEventListener('lgAfterClose', () => trigger?.focus());
  // 捕获阶段先于 lightGallery 挂在 window 上的 keydown 处理。
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape') document.querySelector('.lg-outer.lg-visible')?.classList.remove('lg-components-open');
  }, true);
})();
