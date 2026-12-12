/* Woolph Marketing — homepage behavior (scroll reveal + enquiry form) */
(function () {
  'use strict';

  /* Sticky header: compact state once the page is scrolled */
  var header = document.querySelector('.wm-header');
  if (header) {
    var setScrolled = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', setScrolled, { passive: true });
    setScrolled();
  }

  /* ── Scroll reveal ───────────────────────────────────────────────────────
     Elements start visible (so the page works without JS), then are hidden
     and revealed once they scroll into view. */
  var reveals = document.querySelectorAll('.mk-reveal');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (reveals.length && 'IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.setAttribute('data-state', 'shown');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

    reveals.forEach(function (el) {
      el.setAttribute('data-state', 'hidden');
      io.observe(el);
    });

    // Fail-safe: IntersectionObserver callbacks can be delayed or skipped when
    // the page is scrolled quickly. Anything at or above the bottom of the
    // viewport is revealed here too, so content can never stay invisible.
    var ticking = false;
    function revealPassed() {
      ticking = false;
      var limit = window.innerHeight * 0.92;
      reveals.forEach(function (el) {
        if (el.getAttribute('data-state') === 'hidden' && el.getBoundingClientRect().top < limit) {
          el.setAttribute('data-state', 'shown');
          io.unobserve(el);
        }
      });
    }
    // A short timer (not requestAnimationFrame) so this still runs when a tab
    // or embedded view is not painting frames.
    function onScroll() {
      if (!ticking) { ticking = true; window.setTimeout(revealPassed, 60); }
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    window.addEventListener('load', onScroll);
    window.setTimeout(onScroll, 400);
    window.setTimeout(onScroll, 1500);

    // Last line of defense: a slow check that stops itself once everything
    // is visible. Covers views where scroll events or frames are throttled.
    var poll = window.setInterval(function () {
      revealPassed();
      if (!document.querySelector('.mk-reveal[data-state="hidden"]')) window.clearInterval(poll);
    }, 500);
  }

  /* Pricing buttons preselect the enquiry form's plan field */
  document.querySelectorAll('[data-plan]').forEach(function (a) {
    a.addEventListener('click', function () {
      var sel = document.getElementById('enquiry-plan');
      if (sel) sel.value = a.getAttribute('data-plan');
    });
  });

  /* "Book a call" buttons preselect how the visitor wants to start */
  document.querySelectorAll('[data-start]').forEach(function (a) {
    a.addEventListener('click', function () {
      var sel = document.getElementById('enquiry-start');
      if (sel) sel.value = a.getAttribute('data-start');
    });
  });

  /* ── Enquiry form → Formspree ────────────────────────────────────────────
     Same endpoint and field names as the previous site (name, email,
     company, message), so notification emails keep their format. */
  var form = document.getElementById('enquiry');
  var status = document.getElementById('form-status');
  if (!form || !status) return;

  var FALLBACK_EMAIL = 'woolphllc@gmail.com';

  function setStatus(kind, text) {
    status.className = 'wm-formFeedback ' + (kind === 'success' ? 'wm-formFeedbackSuccess' : 'wm-formFeedbackError');
    status.textContent = text;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    // The form has `novalidate`, so run the browser's checks ourselves.
    var fields = form.querySelectorAll('input, textarea');
    var firstInvalid = null;
    fields.forEach(function (f) {
      var bad = !f.checkValidity();
      f.setAttribute('aria-invalid', bad ? 'true' : 'false');
      if (bad && !firstInvalid) firstInvalid = f;
    });
    if (firstInvalid) {
      firstInvalid.focus();
      setStatus('error', 'Please fill in your name, a valid reply email, a phone number, and a short message.');
      return;
    }

    var btn = form.querySelector('.wm-submitButton');
    var label = btn.textContent;
    btn.textContent = 'Sending…';
    btn.disabled = true;

    fetch(form.action, {
      method: 'POST',
      body: new FormData(form),
      headers: { Accept: 'application/json' }
    })
      .then(function (res) {
        if (!res.ok) throw new Error('Formspree responded ' + res.status);
        form.reset();
        setStatus('success', 'Thanks, your enquiry was sent. Aaron will reply by email, usually within one business day.');
      })
      .catch(function () {
        status.className = 'wm-formFeedback wm-formFeedbackError';
        status.textContent = 'Something went wrong sending that. Please email ';
        var a = document.createElement('a');
        a.href = 'mailto:' + FALLBACK_EMAIL;
        a.textContent = FALLBACK_EMAIL;
        status.appendChild(a);
        status.appendChild(document.createTextNode(' directly.'));
      })
      .then(function () {
        btn.textContent = label;
        btn.disabled = false;
      });
  });

  // Clear the invalid flag as people fix a field.
  form.addEventListener('input', function (e) {
    if (e.target.getAttribute && e.target.getAttribute('aria-invalid') === 'true' && e.target.checkValidity()) {
      e.target.setAttribute('aria-invalid', 'false');
    }
  });
})();
