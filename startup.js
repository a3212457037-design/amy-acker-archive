// Deferred scripts normally finish before this reader runs. A failed request
// must not leave the static page with half-initialized event handlers.
(() => {
 const en = document.documentElement.lang === 'en';
 const main = document.querySelector('main');
 const catalogs = __CATALOG__;
 const lite = __LITE__;
 const fullPage = !!document.querySelector('script[defer][src^="/assets/data."]');
 const notice = document.createElement('div');
 notice.id = 'load-error';
 notice.className = 'wrap archive-text';
 notice.setAttribute('role', 'alert');
 function showRetry(action) {
  const button = document.createElement('button');
  button.textContent = en ? 'Could not load the archive. Retry' : '档案加载失败，点击重试';
  button.onclick = action;
  notice.replaceChildren(button);
  main.prepend(notice);
 }
 if (typeof ARCHIVE_PACK === 'undefined' || !ARCHIVE_PACK.zh?.art || !ARCHIVE_PACK.en?.art) {
  showRetry(() => location.reload());
  return;
 }
 function missing() {
  if (fullPage) return Object.keys(catalogs).filter(lang => {
   const data = ARCHIVE_PACK[lang];
   return !data.cards || !data.videos || !data.cap?.length;
  }).map(lang => catalogs[lang]);
  const data = ARCHIVE_PACK[en ? 'en' : 'zh'];
  return data.cards && data.videos && ARCHIVE_PACK.zh.cards ? [] : [lite];
 }
 function retry() {
  notice.remove();
  main.setAttribute('aria-busy','true');
  main.insertBefore(notice,main.firstChild);
  notice.textContent = en ? 'Loading the archive…' : '正在加载档案…';
  Promise.allSettled(missing().map(url => new Promise((resolve,reject) => {
   const script = document.createElement('script');
   script.src = url;
   script.onload = resolve;
   script.onerror = () => {script.remove();reject(Error(url))};
   document.head.append(script);
  }))).then(() => {
   main.removeAttribute('aria-busy');
   notice.remove();
   if (missing().length) showRetry(retry);
   else start();
  });
 }
 if (missing().length) retry();
 else start();
 function start() {
__READER__
 }
})();
