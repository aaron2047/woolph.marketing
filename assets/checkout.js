/* Woolph Marketing: cart + checkout. The cart itself is stored by site.js (window.wmCart). */
(function () {
  'use strict';
  var cartStore = window.wmCart;
  var REF_KEY = 'wm-order';
  function remember(v) { try { sessionStorage.setItem(REF_KEY, JSON.stringify(v)); } catch (e) {} }
  function recall() { try { return JSON.parse(sessionStorage.getItem(REF_KEY)); } catch (e) { return null; } }

  /* ── Thank-you page ── */
  if (document.querySelector('.wm-thanks')) {
    var last = recall();
    cartStore.clear();
    if (last) {
      document.getElementById('thanks-ref').textContent = 'Order ' + last.ref;
      if (last.invoice) {
        document.getElementById('thanks-pay').textContent =
          'Aaron will email a PayPal invoice for your ' + last.deposit + ' deposit. Nothing has been charged yet.';
      }
    }
    return;
  }

  var form = document.getElementById('checkout');
  if (!form) return;
  var shop = JSON.parse(document.getElementById('shop-data').textContent);
  var $ = function (id) { return document.getElementById(id); };
  var money = function (n) { return '$' + n.toLocaleString('en-US'); };
  var own = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  var addonIds = Object.keys(shop.addons);
  var setPrice = function (c) { return c.addons.filter(function (id) { return own(shop.addons, id); }); };
  var toQuote = function (c) { return c.addons.filter(function (id) { return own(shop.quotes, id); }); };
  var KEEP = ['care', 'hosting', 'none'];

  /* Start from the saved cart; ?plan=business in the address wins. */
  var saved = cartStore.get();
  var asked = new URLSearchParams(location.search).get('plan');
  if (asked && own(shop.tiers, asked)) saved.plan = asked;
  /* Drop ?plan= so a reload keeps later changes instead of switching back. */
  if (asked) history.replaceState(null, '', location.pathname);
  function setRadio(name, value) {
    form.querySelectorAll('input[name="' + name + '"]').forEach(function (i) { i.checked = i.value === value; });
  }
  if (saved.plan && own(shop.tiers, saved.plan)) setRadio('pick-plan', saved.plan);
  if (KEEP.indexOf(saved.keep) > -1) setRadio('pick-keep', saved.keep);
  form.querySelectorAll('input[name="pick-addon"]').forEach(function (i) { i.checked = saved.addons.indexOf(i.value) > -1; });

  function read() {
    return {
      plan: form.querySelector('input[name="pick-plan"]:checked').value,
      keep: form.querySelector('input[name="pick-keep"]:checked').value,
      addons: Array.prototype.map.call(form.querySelectorAll('input[name="pick-addon"]:checked'), function (i) { return i.value; })
    };
  }

  function price(c) {
    var t = shop.tiers[c.plan], lines = [[t.name + ' website', money(t.price)]], monthly = 0, picked = setPrice(c);
    if (c.keep === 'care') { monthly += t.care; lines.push([t.name + ' Care plan', money(t.care) + '/mo']); }
    if (c.keep === 'hosting') { monthly += shop.hosting; lines.push(['Hosting only', money(shop.hosting) + '/mo']); }
    if (picked.length === addonIds.length) {
      monthly += shop.bundle;
      lines.push(['Text-back, reputation and social', money(shop.bundle) + '/mo']);
    } else {
      picked.forEach(function (id) {
        monthly += shop.addons[id].price;
        lines.push([shop.addons[id].name, money(shop.addons[id].price) + '/mo']);
      });
    }
    toQuote(c).forEach(function (id) { lines.push([shop.quotes[id], 'Quote']); });
    return { tier: t, lines: lines, today: t.deposit, launch: t.price - t.deposit, monthly: monthly };
  }

  function hint(c) {
    var sum = 0, picked = setPrice(c);
    picked.forEach(function (id) { sum += shop.addons[id].price; });
    var all = addonIds.reduce(function (s, id) { return s + shop.addons[id].price; }, 0);
    if (picked.length === addonIds.length) return 'All three: you save ' + money(all - shop.bundle) + ' a month.';
    if (picked.length === addonIds.length - 1 && sum >= shop.bundle) {
      var missing = addonIds.filter(function (id) { return picked.indexOf(id) < 0; })[0];
      return 'Add ' + shop.addons[missing].name.toLowerCase() + ' and all three cost ' + money(shop.bundle) + '/mo, less than these two.';
    }
    return 'Choose all three for ' + money(shop.bundle) + '/mo instead of ' + money(all) + '.';
  }

  var btn = $('checkout-submit'), status = $('checkout-status');
  function render() {
    var c = read(), p = price(c), list = $('summary-lines');
    cartStore.set(c);
    list.textContent = '';
    p.lines.forEach(function (l) {
      var li = document.createElement('li');
      l.forEach(function (txt) { var s = document.createElement('span'); s.textContent = txt; li.appendChild(s); });
      list.appendChild(li);
    });
    $('care-price').textContent = money(p.tier.care) + '/mo';
    $('sum-today').textContent = money(p.today);
    $('sum-launch').textContent = money(p.launch);
    $('sum-monthly').textContent = p.monthly ? money(p.monthly) : '$0';
    $('sum-quote-row').hidden = !toQuote(c).length;
    $('addon-hint').textContent = hint(c);
    btn.textContent = p.tier.link ? 'Pay ' + money(p.today) + ' with PayPal' : 'Place order';
    $('checkout-fine').textContent = p.tier.link
      ? 'You finish on PayPal\'s secure page. Only the ' + money(p.today) + ' deposit is charged today.'
      : 'Nothing is charged now. Aaron emails a PayPal invoice for the ' + money(p.today) + ' deposit.';
  }
  form.addEventListener('change', function (ev) { if (/^pick-/.test(ev.target.name)) render(); });
  render();

  form.addEventListener('input', function (ev) {
    if (ev.target.getAttribute('aria-invalid') === 'true' && ev.target.checkValidity()) ev.target.setAttribute('aria-invalid', 'false');
  });

  function fail(text) { status.className = 'wm-formFeedback wm-formFeedbackError'; status.textContent = text; }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (btn.disabled) return;
    var bad = null;
    form.querySelectorAll('.wm-checkoutFields input').forEach(function (f) {
      var no = !f.checkValidity();
      f.setAttribute('aria-invalid', no ? 'true' : 'false');
      if (no && !bad) bad = f;
    });
    if (bad) { bad.focus(); fail('Please add your name, a valid email and a phone number.'); return; }

    var c = read(), p = price(c), d = new Date();
    var two = function (n) { return ('0' + n).slice(-2); };
    var ref = 'WM-' + two(d.getFullYear()) + two(d.getMonth() + 1) + two(d.getDate()) + '-' + Math.random().toString(36).slice(2, 6).toUpperCase();
    var body = new FormData();
    ['name', 'email', 'phone', 'company', 'message'].forEach(function (k) { body.append(k, form.elements[k].value); });
    body.append('_subject', 'New order ' + ref + ': ' + p.tier.name + ', ' + money(p.today) + ' deposit');
    body.append('order', ref);
    body.append('items', p.lines.map(function (l) { return l.join(' '); }).join('; '));
    body.append('due_today', money(p.today));
    body.append('due_at_launch', money(p.launch));
    body.append('monthly_from_launch', money(p.monthly));
    if (toQuote(c).length) body.append('quote_needed', toQuote(c).map(function (id) { return shop.quotes[id]; }).join(', '));
    body.append('payment', p.tier.link ? 'Sent to PayPal. Check PayPal for the payment before starting.' : 'Send a PayPal invoice for the deposit.');

    var label = btn.textContent;
    btn.disabled = true; btn.textContent = 'One moment…'; status.textContent = '';
    fetch(form.action, { method: 'POST', body: body, headers: { Accept: 'application/json' } })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        remember({ ref: ref, deposit: money(p.today), invoice: !p.tier.link });
        location.href = p.tier.link || '/checkout/thanks/';
      })
      .catch(function () {
        btn.disabled = false; btn.textContent = label;
        fail('Your order did not go through, and nothing was charged. Try again, or call (215) 989-3221.');
      });
  });

  /* Coming back from PayPal with the browser's Back button: make the button usable again. */
  window.addEventListener('pageshow', function (ev) { if (ev.persisted) { btn.disabled = false; render(); } });
})();
