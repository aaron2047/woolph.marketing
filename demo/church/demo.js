(function () {
  var form = document.getElementById('give-form');
  if (form) {
    var fee = document.getElementById('fee'), total = document.getElementById('total'), msg = document.getElementById('give-msg');
    var other = form.querySelector('input[name="other"]');
    function amount() {
      var o = parseFloat(other.value);
      if (o > 0) return o;
      var r = form.querySelector('input[name="amt"]:checked');
      return r ? parseFloat(r.value) : 0;
    }
    function update() {
      var a = amount(), f = a ? Math.round((a * 0.029 + 0.3) * 100) / 100 : 0;
      var cover = form.querySelector('input[name="cover"]').checked;
      var freq = form.querySelector('input[name="freq"]:checked').value;
      fee.textContent = '$' + f.toFixed(2);
      total.textContent = '$' + (a + (cover ? f : 0)).toFixed(2) + (freq === 'weekly' ? ' weekly' : freq === 'monthly' ? ' monthly' : '');
    }
    other.addEventListener('input', function () {
      if (other.value) form.querySelectorAll('input[name="amt"]').forEach(function (r) { r.checked = false; });
      update();
    });
    form.addEventListener('change', function (ev) { if (ev.target.name === 'amt') other.value = ''; update(); });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      msg.textContent = 'This is a demo, so no payment was taken. On a live church site, this opens a secure checkout with Apple Pay, Google Pay or card.';
    });
    update();
  }
  var c = document.getElementById('connect-form');
  if (c) c.addEventListener('submit', function (ev) {
    ev.preventDefault();
    document.getElementById('connect-msg').textContent = 'This is a demo, so nothing was sent. On a live site, this note goes straight to the right person’s inbox.';
  });
})();
