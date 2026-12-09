// Preview copy: no server behind these pages. Nothing is saved or sent.
(function () {
  var MSG = 'This is a preview, so nothing is saved or sent.';
  var COUNTS = { '2': 1657, '3': 222, '4': 303, '5': 392 };
  var box;
  function note(text) {
    if (!box) {
      box = document.createElement('div');
      box.setAttribute('role', 'status');
      box.style.cssText = 'position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:2147483647;max-width:calc(100vw - 32px);padding:12px 20px;border-radius:999px;background:rgba(28,28,30,.92);color:#fff;font:500 15px/1.35 -apple-system,BlinkMacSystemFont,"SF Pro Text",system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.25);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px);transition:opacity .25s;opacity:0;pointer-events:none;text-align:center';
      document.body.appendChild(box);
    }
    box.textContent = text || MSG;
    box.style.opacity = '1';
    clearTimeout(box.t);
    box.t = setTimeout(function () { box.style.opacity = '0'; }, 2600);
  }
  window.previewNote = note;
  var realFetch = window.fetch ? window.fetch.bind(window) : null;
  window.fetch = function (url, opts) {
    var u = typeof url === 'string' ? url : (url && url.url) || '';
    var json = function (status, body) {
      return Promise.resolve(new Response(JSON.stringify(body), { status: status, headers: { 'content-type': 'application/json' } }));
    };
    if (u.indexOf('/ping') === 0) return json(200, { ok: true });
    if (u.indexOf('/campaigns/audience') === 0) {
      var m = /list_id=(\d+)/.exec(u), f = /&f=([^&]*)/.exec(u);
      var n = m ? COUNTS[m[1]] || 0 : 0;
      if (f && decodeURIComponent(f[1]) !== '[]') n = Math.round(n * 0.38);
      return json(200, { n: n });
    }
    if (u.charAt(0) === '/') { note(); return json(400, { error: MSG }); }
    return realFetch ? realFetch(url, opts) : Promise.reject(new Error('offline'));
  };
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (f && f.hasAttribute && f.hasAttribute('data-preview-ok')) return;
    if (f && f.hasAttribute && f.hasAttribute('data-signout')) { e.preventDefault(); location.href = 'signin.html'; return; }
    e.preventDefault();
    e.stopImmediatePropagation();
    note();
  }, true);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-off]');
    if (a) { e.preventDefault(); note('Not part of this preview.'); }
  }, true);
})();
