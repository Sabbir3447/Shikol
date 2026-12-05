// Static mockup: UI state only. No data fetching or calculation here.
var ICONS = {
  home: '<path d="M3 11l9-8 9 8M5 10v10h14V10"/>',
  truck: '<path d="M2 6h12v10H2zM14 9h4l3 3v4h-7"/><circle cx="6" cy="18" r="1.5"/><circle cx="17" cy="18" r="1.5"/>',
  alert: '<path d="M12 3l10 18H2zM12 10v5M12 18v.5"/>',
  wallet: '<path d="M3 7h16a2 2 0 012 2v9H3zM3 7l2-3h12M16 13h3"/>',
  box: '<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.5M3 12h.5M3 18h.5"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  mic: '<path d="M12 3a3 3 0 013 3v5a3 3 0 01-6 0V6a3 3 0 013-3zM5 11a7 7 0 0014 0M12 18v3"/>',
  scan: '<path d="M4 8V5a1 1 0 011-1h3M16 4h3a1 1 0 011 1v3M20 16v3a1 1 0 01-1 1h-3M8 20H5a1 1 0 01-1-1v-3M4 12h16"/>'
};
document.querySelectorAll('i[data-i]').forEach(function (el) {
  el.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICONS[el.dataset.i] + '</svg>';
});

var views = document.querySelectorAll('.view');
var links = document.querySelectorAll('[data-nav] a');
function show() {
  var id = location.hash.replace('#/', '') || (views[0] && views[0].id);
  views.forEach(function (v) { v.classList.toggle('on', v.id === id); });
  links.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#/' + id); });
  var t = document.getElementById('title');
  var cur = document.querySelector('[data-nav] a.on');
  if (t && cur) t.textContent = cur.textContent.trim();
  window.scrollTo(0, 0);
}
if (views.length) { window.addEventListener('hashchange', show); show(); }

document.querySelectorAll('[data-returns]').forEach(function (box) {
  var out = document.getElementById(box.dataset.returns);
  box.addEventListener('change', function () { out.textContent = box.checked ? '৮' : '৪'; });
});

document.querySelectorAll('[data-confirm]').forEach(function (g) {
  var status = g.querySelector('.status');
  g.querySelectorAll('button').forEach(function (b) {
    b.addEventListener('click', function () {
      status.textContent = b.dataset.answer === 'yes' ? 'কনফার্ম হয়েছে' : 'বাতিল করা হয়েছে';
      status.className = 'status done';
      g.querySelectorAll('button').forEach(function (x) { x.disabled = true; });
    });
  });
});

var search = document.getElementById('stock-search');
if (search) {
  var rows = document.querySelectorAll('#stock-list .list-row');
  var none = document.getElementById('stock-empty');
  search.addEventListener('input', function () {
    var q = search.value.trim(), n = 0;
    rows.forEach(function (r) {
      var hit = r.textContent.indexOf(q) !== -1;
      r.style.display = hit ? '' : 'none';
      if (hit) n++;
    });
    none.style.display = n ? 'none' : 'block';
  });
}
