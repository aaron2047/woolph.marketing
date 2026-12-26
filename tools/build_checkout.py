"""Build /checkout/ and /checkout/thanks/.

Run from the repo root:  python3 tools/build_checkout.py
Prices: tools/build_pricing.py.  PayPal links: tools/shop.py.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_pages import breadcrumb, footer, head, header, write, e  # noqa: E402
from build_pricing import ADDONS, BUNDLE, HOSTING, QUOTE_ADDONS, TIERS, money  # noqa: E402
from build_services import JS_V  # noqa: E402
from shop import DEPOSIT_SHARE, FORM_ENDPOINT, PAYPAL_LINKS, PAYPAL_LIVE, REFUND_POLICY  # noqa: E402


def deposit(t):
    d = t["price"] * DEPOSIT_SHARE
    assert d == int(d), "deposit must be whole dollars to match the PayPal link"
    return int(d)


def checkout_footer():
    # checkout.js uses the cart from site.js, so it has to load after it.
    tag = f'<script src="/assets/site.js?v={JS_V}" defer></script>'
    f = footer()
    assert tag in f
    return f.replace(tag, tag + f'\n<script src="/assets/checkout.js?v={JS_V}" defer></script>')


def shop_data():
    return {
        "tiers": {t["id"]: {"name": t["name"], "price": t["price"], "care": t["care"], "deposit": deposit(t),
                            "link": PAYPAL_LINKS[t["id"]]} for t in TIERS},
        "hosting": HOSTING,
        "addons": {i: {"name": n, "price": p} for i, n, p, _, _ in ADDONS},
        "bundle": BUNDLE,
        "quotes": {i: n for i, n, _, _ in QUOTE_ADDONS},
    }


def noindex(h):
    a = '<meta name="robots" content="index, follow, max-image-preview:large" />'
    assert a in h
    return h.replace(a, '<meta name="robots" content="noindex, follow" />')


def option(kind, name, value, title, note, price, checked=False, price_id=""):
    pid = f' id="{price_id}"' if price_id else ""
    return f"""          <label class="wm-pick">
            <input type="{kind}" name="{name}" value="{value}"{' checked' if checked else ''}>
            <span class="wm-pickBody"><strong>{e(title)}</strong><small>{e(note)}</small></span>
            <span class="wm-pickPrice"{pid}>{price}</span>
          </label>"""


def checkout():
    tiers = "\n".join(option("radio", "pick-plan", t["id"], t["name"], t["for"], money(t["price"]), t["featured"]) for t in TIERS)
    feat = next(t for t in TIERS if t["featured"])
    keep = "\n".join([
        option("radio", "pick-keep", "care", "Care plan", "Hosting, updates, monthly content edits and a check-in on traffic.", f"{money(feat['care'])}/mo", True, "care-price"),
        option("radio", "pick-keep", "hosting", "Hosting only", "Kept online and secure. Edits billed at $75 an hour when you need them.", f"{money(HOSTING)}/mo"),
        option("radio", "pick-keep", "none", "I'll host it myself", "Woolph hands over the finished site.", "$0"),
    ])
    addons = "\n".join(option("checkbox", "pick-addon", i, n, d, f"{money(p)}/mo") for i, n, p, _, d in ADDONS)
    quotes = "\n".join(option("checkbox", "pick-addon", i, n, d, "Custom quote") for i, n, _, d in QUOTE_ADDONS)
    data = json.dumps(shop_data(), ensure_ascii=False).replace("</", "<\\/")
    sep = sum(a[2] for a in ADDONS)
    return noindex(head("Checkout | Woolph Marketing", "Choose your website, Care plan and add-ons, then pay the deposit.", "/checkout/", [])) + header("pricing") + breadcrumb([("Home", "/"), ("Pricing", "/pricing/"), ("Checkout", None)]) + f"""
    <section class="wm-checkout" aria-labelledby="checkout-title">
      <header class="wm-checkoutHead">
        <h1 id="checkout-title">Your order</h1>
        <p>Pay half today to start. The other half, and any monthly plan, begins when your site launches.</p>
      </header>
      <noscript><p class="wm-checkoutNote">Checkout needs JavaScript. You can also order by phone at (215) 989-3221 or by email at woolphllc@gmail.com.</p></noscript>

      <form id="checkout" class="wm-checkoutGrid" action="{FORM_ENDPOINT}" method="POST" novalidate>
        <div class="wm-checkoutMain">
        <fieldset class="wm-pickGroup">
          <legend>Your website</legend>
{tiers}
        </fieldset>
        <fieldset class="wm-pickGroup">
          <legend>After launch</legend>
{keep}
        </fieldset>
        <fieldset class="wm-pickGroup">
          <legend>Add-on services</legend>
{addons}
          <p class="wm-pickHint" id="addon-hint">Choose all three for {money(BUNDLE)}/mo instead of {money(sep)}.</p>
        </fieldset>
        <fieldset class="wm-pickGroup">
          <legend>Services priced to fit</legend>
{quotes}
          <p class="wm-pickHint">Aaron sends a quote for these. Nothing is charged until you approve it.</p>
        </fieldset>
        <fieldset class="wm-pickGroup wm-checkoutFields">
          <legend>Your details</legend>
          <div class="wm-formGrid">
            <div class="wm-fieldGroup">
              <label class="wm-fieldLabel" for="co-name">Name</label>
              <input class="wm-fieldInput" id="co-name" name="name" autocomplete="name" required aria-invalid="false">
            </div>
            <div class="wm-fieldGroup">
              <label class="wm-fieldLabel" for="co-email">Email</label>
              <input class="wm-fieldInput" id="co-email" name="email" type="email" autocomplete="email" required aria-invalid="false">
            </div>
            <div class="wm-fieldGroup">
              <label class="wm-fieldLabel" for="co-phone">Phone</label>
              <input class="wm-fieldInput" id="co-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" pattern="[0-9\\(\\)+.\\-\\s]{{10,}}" required aria-invalid="false">
            </div>
            <div class="wm-fieldGroup">
              <label class="wm-fieldLabel" for="co-org">Business, church or ministry <span>(optional)</span></label>
              <input class="wm-fieldInput" id="co-org" name="company" autocomplete="organization">
            </div>
            <div class="wm-fieldGroup wm-fieldWide">
              <label class="wm-fieldLabel" for="co-notes">Anything Aaron should know? <span>(optional)</span></label>
              <textarea class="wm-fieldTextarea" id="co-notes" name="message"></textarea>
            </div>
          </div>
        </fieldset>
        </div>

        <aside class="wm-summary" aria-labelledby="summary-title">
          <h2 id="summary-title">Summary</h2>
          <ul id="summary-lines" class="wm-summaryLines"></ul>
          <dl class="wm-summaryTotals" aria-live="polite">
            <div class="wm-summaryToday"><dt>Due today</dt><dd id="sum-today"></dd></div>
            <div><dt>Due at launch</dt><dd id="sum-launch"></dd></div>
            <div><dt>Monthly, from launch</dt><dd id="sum-monthly"></dd></div>
            <div id="sum-quote-row" hidden><dt>Custom quote</dt><dd>To follow</dd></div>
          </dl>
          <button class="wm-submitButton" type="submit" id="checkout-submit">Continue</button>
          <p id="checkout-status" class="wm-formFeedback" role="status" aria-live="polite"></p>
          <p class="wm-summaryFine" id="checkout-fine"></p>
          <p class="wm-summaryFine">{e(REFUND_POLICY)}</p>
          <p class="wm-summaryFine">Questions first? <a href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book a 20-minute call</a></p>
        </aside>
      </form>
    </section>
    <script type="application/json" id="shop-data">{data}</script>
""" + checkout_footer()


def thanks():
    return noindex(head("Order received | Woolph Marketing", "Your Woolph Marketing order and what happens next.", "/checkout/thanks/", [])) + header() + f"""
    <section class="wm-checkout wm-thanks" aria-labelledby="thanks-title">
      <p class="wm-eyebrow" id="thanks-ref">Order received</p>
      <h1 id="thanks-title">Thank you. Let's build it.</h1>
      <p class="wm-heroDescription" id="thanks-pay">If you paid through PayPal, your receipt is on its way to your email.</p>
      <ol class="wm-svcProcess">
        <li><span class="wm-serviceNumber">01</span><h2>Aaron gets in touch</h2><p>Within one business day, to confirm your order and agree a start date.</p></li>
        <li><span class="wm-serviceNumber">02</span><h2>You send the basics</h2><p>Logo, photos, wording and any logins. Rough is fine.</p></li>
        <li><span class="wm-serviceNumber">03</span><h2>Your site gets built</h2><p>You review it before anything goes live.</p></li>
        <li><span class="wm-serviceNumber">04</span><h2>Launch</h2><p>The second half is due, and your monthly plan begins if you chose one.</p></li>
      </ol>
      <div class="wm-svcActions"><a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book your kickoff call</a></div>
    </section>
""" + checkout_footer()


if __name__ == "__main__":
    write("/checkout/", checkout())
    write("/checkout/thanks/", thanks())
    if not PAYPAL_LIVE:
        print("note: PayPal links not set for:", ", ".join(k for k, v in PAYPAL_LINKS.items() if not v))
