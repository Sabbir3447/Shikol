// Demo login: checks the form shape only, then opens the chosen app. There is no real sign-in yet.
var form = document.getElementById('login');
var phone = document.getElementById('phone');
var pass = document.getElementById('pass');
var go = document.getElementById('go');

function toAscii(s) {
  return s.replace(/[০-৯]/g, function (d) { return '০১২৩৪৫৬৭৮৯'.indexOf(d); }).replace(/\s/g, '');
}
function setError(field, msg) {
  document.getElementById('f-' + field).classList.toggle('bad', !!msg);
  document.getElementById('e-' + field).textContent = msg;
}

document.getElementById('toggle').addEventListener('click', function () {
  var hidden = pass.type === 'password';
  pass.type = hidden ? 'text' : 'password';
  this.textContent = hidden ? 'লুকান' : 'দেখান';
  this.setAttribute('aria-label', hidden ? 'পাসওয়ার্ড লুকান' : 'পাসওয়ার্ড দেখান');
});

form.addEventListener('submit', function (e) {
  e.preventDefault();
  var okPhone = /^01\d{9}$/.test(toAscii(phone.value));
  var okPass = pass.value.length >= 4;
  setError('phone', okPhone ? '' : 'নম্বরটি ১১ সংখ্যার হতে হবে এবং ০১ দিয়ে শুরু হবে, যেমন ০১৭১২৩৪৫৬৭৮।');
  setError('pass', okPass ? '' : 'পাসওয়ার্ড কমপক্ষে ৪ অক্ষরের হতে হবে।');
  if (!okPhone) { phone.focus(); return; }
  if (!okPass) { pass.focus(); return; }
  go.disabled = true;
  go.textContent = 'ঢুকছে...';
  var target = form.querySelector('input[name=role]:checked').value;
  setTimeout(function () { location.href = target; }, 500);
});
