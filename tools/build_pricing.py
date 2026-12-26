"""Build /pricing/index.html in the homepage (wm-) design.

Run from the repo root:  python3 tools/build_pricing.py
Edit prices and copy in the PRICING dict below.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_services import BASE, CSS_V, JS_V, enquiry_form  # noqa: E402
from services_content import SERVICES  # noqa: E402
from shop import PAYPAL_LIVE, REFUND_POLICY  # noqa: E402

e = lambda t: html.escape(t, quote=True)

TIERS = [
    {
        "id": "launch", "num": "01", "name": "Launch", "price": 350, "care": 39, "featured": False,
        "for": "A standalone one-page site or lead magnet: one offer, one audience, one clear next step.",
        "bullets": ["One mobile-first page", "Lead form or booking link", "Local SEO basics & Google-ready markup", "Live in about 3–5 business days"],
    },
    {
        "id": "business", "num": "02", "name": "Business", "price": 750, "care": 59, "featured": True,
        "for": "A multi-page website for a small business, church or ministry that needs to be found and trusted.",
        "bullets": ["Up to 5 pages (home, services, about, contact, plus one)", "Contact & enquiry forms with lead notifications", "On-page SEO, sitemap & Google Business Profile alignment", "Live in about 7 business days"],
    },
    {
        "id": "storefront", "num": "03", "name": "Storefront & Giving", "price": 1250, "care": 99, "featured": False,
        "for": "Everything in Business, plus a way to take payments: an online store, or online giving for churches and ministries.",
        "bullets": ["Online store or giving page (tithes, offerings, recurring gifts)", "Product or giving pages with secure checkout", "Order, payment & gift notifications", "Live in about 10–14 business days"],
    },
]

CARE = [
    "Hosting, SSL certificate & uptime monitoring",
    "Security and software updates",
    "Small content edits every month (text, photos, events, service times)",
    "Form and lead-notification upkeep",
    "Monthly check-in on traffic and search",
]

ADDONS = [
    ("missed-call", "Missed-call text-back", 49, "/services/marketing-automation-philadelphia/", "Every missed caller gets an instant text from your business."),
    ("reputation", "Reputation management", 149, "/services/reputation-management-philadelphia/", "Review requests, monitoring, and replies to every review."),
    ("social", "Social media posting", 149, "/services/social-media-management-philadelphia/", "A planned monthly calendar, written and scheduled for you."),
]
BUNDLE = 297  # all three add-ons
# Sold by quote: customers can add these to an order, but nothing is charged for them
# at checkout. To give one a set price, move it to ADDONS (and check BUNDLE).
QUOTE_ADDONS = [
    ("email", "Email campaigns", "/services/email-marketing-philadelphia/", "Newsletters, broadcasts and automated welcome sequences."),
    ("leads", "Lead generation", "/services/lead-generation-philadelphia/", "Landing pages, forms and fast follow-up for every enquiry."),
    ("automation", "Marketing automation", "/services/marketing-automation-philadelphia/", "Reminders, review requests and onboarding that run on their own."),
]
HOSTING = 20  # hosting-only plan, no Care plan
EDIT_RATE = 75  # per hour, for sites without a Care plan
EDIT_BLOCK = "30-minute"  # billing increment

FAQS = [
    ("Why is there a monthly Care plan?", "A website needs hosting, security updates, and small changes to stay useful. The Care plan covers all of that for a flat monthly price, so you never get a surprise bill for keeping your site online."),
    ("Is the Care plan required?", "No. You own your site either way. If you only need your site kept online, choose Hosting only for $20 a month: hosting, SSL, and uptime monitoring, with edits and updates billed at $75 an hour, in 30-minute blocks, when you need them. Or host it yourself and Woolph can hand over a simple workflow so you can manage it."),
    ("What is the difference between Hosting only and a Care plan?", "Hosting only keeps your site online and secure for $20 a month. A Care plan adds security and software updates, monthly content edits, form upkeep, and a monthly check-in on traffic and search."),
    ("How do payments work?", "Add a website to your cart and check out online. Builds are 50% to start and 50% at launch, paid " + ("on PayPal's secure page with PayPal or a card" if PAYPAL_LIVE else "through a PayPal invoice") + ". Care plans and add-ons are billed monthly from launch, with no long-term contract. Pay for a Care plan a year in advance and get two months free."),
    ("Is the deposit refundable?", REFUND_POLICY),
    ("Do I own my website?", "Yes. Your domain, your content, and your site belong to you. Sites are custom-coded, not locked inside a website-builder subscription."),
    ("How does online giving work for churches and ministries?", "Giving pages are connected to a secure payment provider so members and supporters can give once or set up recurring gifts from their phone. The payment provider's standard processing fees apply to each gift."),
    ("How much do edits cost without a Care plan?", "Edits, updates, and fixes on sites without a Care plan are $75 an hour, billed in 30-minute blocks, and you approve the estimate before any work starts. Care plan clients get small monthly edits included."),
    ("What if I need something that isn't listed?", "Larger sites, booking systems, memberships, and custom features are quoted separately. Send an enquiry with what you need and you'll get a straight answer."),
]


def money(n):
    return f"${n:,}"


def jsonld():
    offers = []
    for t in TIERS:
        offers.append({
            "@type": "Offer", "name": f"{t['name']} website build", "price": f"{t['price']}.00", "priceCurrency": "USD",
            "description": t["for"], "url": f"{BASE}/pricing/",
            "itemOffered": {"@type": "Service", "name": f"{t['name']} website", "provider": {"@id": f"{BASE}/#business"}},
        })
        offers.append({
            "@type": "Offer", "name": f"{t['name']} Care plan", "priceCurrency": "USD", "url": f"{BASE}/pricing/",
            "priceSpecification": {"@type": "UnitPriceSpecification", "price": f"{t['care']}.00", "priceCurrency": "USD", "unitCode": "MON", "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"}},
            "itemOffered": {"@type": "Service", "name": "Website Care plan: hosting, updates and edits"},
        })
    offers.append({
        "@type": "Offer", "name": "Hosting only", "priceCurrency": "USD", "url": f"{BASE}/pricing/",
        "priceSpecification": {"@type": "UnitPriceSpecification", "price": f"{HOSTING}.00", "priceCurrency": "USD", "unitCode": "MON"},
        "itemOffered": {"@type": "Service", "name": "Website hosting, SSL and uptime monitoring"},
    })
    offers.append({
        "@type": "Offer", "name": "Website edits and updates (without a Care plan)", "priceCurrency": "USD", "url": f"{BASE}/pricing/",
        "priceSpecification": {"@type": "UnitPriceSpecification", "price": f"{EDIT_RATE}.00", "priceCurrency": "USD", "unitCode": "HUR"},
        "itemOffered": {"@type": "Service", "name": "Website edits and updates"},
    })
    for _, name, price, href, _ in ADDONS:
        offers.append({
            "@type": "Offer", "name": name, "priceCurrency": "USD", "url": BASE + href,
            "priceSpecification": {"@type": "UnitPriceSpecification", "price": f"{price}.00", "priceCurrency": "USD", "unitCode": "MON"},
            "itemOffered": {"@type": "Service", "name": name},
        })
    graph = [
        {"@type": "WebPage", "@id": f"{BASE}/pricing/#page", "url": f"{BASE}/pricing/", "name": "Website pricing",
         "isPartOf": {"@id": f"{BASE}/#website"}, "about": {"@id": f"{BASE}/#business"}},
        {"@type": "OfferCatalog", "name": "Woolph Marketing website pricing", "itemListElement": offers},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
            {"@type": "ListItem", "position": 2, "name": "Pricing", "item": f"{BASE}/pricing/"}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def form():
    # The homepage form already carries the "How would you like to start?" and
    # "Interested in" selects, whose options match the tier buttons' data-plan values.
    return enquiry_form("Pricing page")


def page():
    title = "Website Pricing for Small Business & Churches | Woolph"
    desc = "Fixed-price websites from $350 plus Care plans from $39/mo for hosting, updates and edits. For Philadelphia small businesses, churches and ministries."
    url = f"{BASE}/pricing/"

    tiers = []
    for t in TIERS:
        badge = '\n          <p class="wm-tierBadge">Most popular</p>' if t["featured"] else ""
        bullets = "".join(f"<li>{e(b)}</li>" for b in t["bullets"])
        tiers.append(f"""        <article class="wm-tier{' wm-tierFeatured' if t['featured'] else ''}">{badge}
          <p class="wm-tierName"><span class="wm-serviceNumber">{t['num']}</span> {e(t['name'])}</p>
          <p class="wm-tierPrice"><span>{money(t['price'])}</span> one-time build</p>
          <p class="wm-tierFor">{e(t['for'])}</p>
          <ul class="wm-serviceBullets">{bullets}</ul>
          <p class="wm-tierCare">then <strong>{money(t['care'])}/mo</strong> Care plan</p>
          <a class="wm-tierAction" href="/checkout/?plan={t['id']}" aria-label="Add {e(t['name'])} to cart">Add to cart</a>
        </article>""")
    care = "".join(f"<li>{e(c)}</li>" for c in CARE)
    addons = "\n".join(
        f'          <li><span><a href="{href}">{e(n)}</a><small>{e(d)}</small></span><span class="wm-addonBuy"><span>{money(p)}/mo</span><button type="button" class="wm-addonToggle" data-addon="{i}" aria-pressed="false" aria-label="Add {e(n)} to cart">Add</button></span></li>'
        for i, n, p, href, d in ADDONS
    )
    separate = sum(a[2] for a in ADDONS)
    bundle_ids = ",".join(a[0] for a in ADDONS)
    quotes = "\n".join(
        f'          <li><span><a href="{href}">{e(n)}</a><small>{e(d)}</small></span><span class="wm-addonBuy"><span>Custom quote</span><button type="button" class="wm-addonToggle" data-addon="{i}" aria-pressed="false" aria-label="Add {e(n)} to cart">Add</button></span></li>'
        for i, n, href, d in QUOTE_ADDONS
    )
    faqs = "\n".join(f"        <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQS)
    footer_links = "\n".join(f'      <a href="/services/{x["slug"]}/">{e(x["name"])}</a>' for x in SERVICES)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#f6f4ee" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <meta property="og:site_name" content="Woolph Marketing" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{BASE}/images/og-image-2026.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(desc)}" />
  <meta name="twitter:image" content="{BASE}/images/og-image-2026.png" />
  <script type="application/ld+json">
{jsonld()}
  </script>
  <link rel="preconnect" href="https://api.fontshare.com" crossorigin />
  <link rel="preconnect" href="https://cdn.fontshare.com" crossorigin />
  <link href="https://api.fontshare.com/v2/css?f[]=zodiak@400,401,500,700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/site.css?v={CSS_V}" />
</head>
<body>
<main class="wm-site">
  <div class="wm-frame">

    <header class="wm-header">
      <a class="wm-wordmark" href="/" aria-label="Woolph Marketing home">
        <svg class="wm-wordmarkMark" viewBox="73.1 134.2 46.8 30.6" aria-hidden="true" focusable="false" fill="currentColor" stroke="currentColor" stroke-linejoin="miter"><path d="M88.162 134.827l8.377 19.315 8.357-19.268z" stroke-width=".833"/><path d="M73.554 134.664h12.171l9.525 21.97-4.513 7.816z" stroke-width=".511"/><path d="M119.435 134.664h-12.171l-9.525 21.97 4.513 7.816z" stroke-width=".511"/></svg>
        <span class="wm-wordmarkName">woolph</span>
        <span class="wm-wordmarkRule" aria-hidden="true"></span>
        <span class="wm-wordmarkLabel">marketing</span>
      </a>
      <nav class="wm-navigation" aria-label="Main navigation">
        <a href="/#services">Websites</a>
        <a href="/#growth" class="wm-navSecondary">Add-ons</a>
        <a href="/pricing/" aria-current="page">Pricing</a>
        <a href="/work/">Work</a>
        <a href="/about/" class="wm-navSecondary">About</a>
        <a href="tel:+12159893221" class="wm-navPhone">(215) 989-3221</a>
        <a href="https://cal.com/aaron-williams-woolph-marketing/20min" class="wm-navCta" target="_blank" rel="noopener">Book a call</a>
      </nav>
    </header>

    <nav class="wm-breadcrumb" aria-label="Breadcrumb">
      <a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Pricing</span>
    </nav>

    <section class="wm-pricing wm-pricingPage" aria-labelledby="pricing-title">
      <header class="wm-pricingIntro">
        <div>
          <p class="wm-eyebrow">Website pricing · Small businesses, churches &amp; ministries</p>
          <h1 id="pricing-title">One fixed price to build. One small monthly plan to keep it working.</h1>
        </div>
        <p>Every site is custom-coded and yours to keep. Choose the build that fits, then add a Care plan so hosting, updates and small edits are handled for you, with no long-term contract.</p>
      </header>

      <div class="wm-tiers">
{chr(10).join(tiers)}
      </div>

      <div class="wm-pricingCare">
        <div>
          <p class="wm-eyebrow">Care plan · monthly</p>
          <h2>What every Care plan covers</h2>
          <p class="wm-pricingNote">Pay a year in advance and get two months free. <a href="/services/website-care-plans-philadelphia/">What a Care plan covers →</a></p>
        </div>
        <ul class="wm-serviceBullets">{care}</ul>
      </div>

      <div class="wm-pricingHosting">
        <div>
          <p class="wm-eyebrow">Hosting only · monthly</p>
          <h2>Just need it kept online?</h2>
          <p class="wm-pricingNote">Fast hosting, SSL certificate and uptime monitoring for any Woolph site. Edits and updates are billed only when you need them, at {money(EDIT_RATE)}/hour in {EDIT_BLOCK} blocks.</p>
        </div>
        <div class="wm-hostingRates">
          <p class="wm-hostingPrice"><span>{money(HOSTING)}</span>/mo</p>
          <p class="wm-hostingRate">Edits &amp; updates <strong>{money(EDIT_RATE)}/hr</strong></p>
        </div>
      </div>

      <div class="wm-pricingAddons" id="addons">
        <div class="wm-pricingAddonsHead">
          <p class="wm-eyebrow">Growth add-ons · monthly</p>
          <h2>Add more when you're ready to grow</h2>
        </div>
        <ul class="wm-serviceHighlights">
{addons}
          <li class="wm-addonBundle"><span><strong>All three together</strong><small>Save {money(separate - BUNDLE)} a month compared with adding them separately.</small></span><span class="wm-addonBuy"><span>{money(BUNDLE)}/mo</span><button type="button" class="wm-addonToggle" data-addon="{bundle_ids}" aria-pressed="false" aria-label="Add all three to cart">Add</button></span></li>
{quotes}
        </ul>
      </div>

      <div class="wm-servicesCta">
        <p>Builds are 50% to start and 50% at launch. Not sure which fits? Tell Woolph what you need and get a straight recommendation.</p>
        <a class="wm-primaryAction" href="#enquiry">Ask about pricing</a>
      </div>
    </section>

    <section class="wm-svcSection wm-svcFaqWrap" aria-labelledby="faq-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">FAQ</p>
        <h2 id="faq-title">Pricing questions, answered</h2>
      </div>
      <div class="wm-svcFaq">
{faqs}
      </div>
    </section>

    <section class="wm-engagement wm-svcContact" aria-labelledby="contact-title">
      <div class="wm-engagementHeading">
        <p class="wm-eyebrow">Start a conversation</p>
        <h2 id="contact-title">Book a 20-minute call.</h2>
        <p class="wm-svcContactNote">You'll work with Aaron Williams directly: the person who plans the strategy also builds it, with no handoffs. Expect a reply within two business days.</p>
        <p class="wm-calRow"><a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Pick a time on my calendar</a><span>or send the form below and I'll reply by email.</span></p>
      </div>
{form()}
    </section>

    <footer class="wm-footer">
      <span>Woolph Marketing</span>
      <span>Philadelphia websites for small businesses, churches &amp; ministries</span>
      <a href="#enquiry">Contact Woolph</a>
    </footer>
    <nav class="wm-footerNav" aria-label="Services">
{footer_links}
      <a href="/pricing/">Pricing</a>
    </nav>
    <nav class="wm-footerNav wm-footerNavPlain" aria-label="Company">
      <a href="/about/">About</a>
      <a href="/work/">Work</a>
      <a href="/guides/website-cost-philadelphia/">Website cost guide</a>
      <a href="/guides/church-website-checklist/">Church website checklist</a>
      <a href="/contact/">Contact</a>
      <a href="tel:+12159893221">(215) 989-3221</a>
      <a href="mailto:woolphllc@gmail.com">woolphllc@gmail.com</a>
      <span>&copy; 2026 Woolph LLC · Philadelphia, PA</span>
    </nav>

  </div>
</main>
<script src="/assets/site.js?v={JS_V}" defer></script>
</body>
</html>
"""


if __name__ == "__main__":
    os.makedirs("pricing", exist_ok=True)
    with open("pricing/index.html", "w", encoding="utf-8") as fh:
        fh.write(page())
    print("wrote pricing/index.html")
