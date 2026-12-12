"""Build /services/<slug>/index.html pages in the homepage (wm-) design.

Run from the repo root:  python3 tools/build_services.py
Content lives in tools/services_content.py.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from services_content import SERVICES, AUDIENCE_LABELS  # noqa: E402

BASE = "https://woolph.marketing"
CSS_V = "20261212a"
JS_V = "20261212a"
BY_SLUG = {s["slug"]: s for s in SERVICES}

e = lambda t: html.escape(t, quote=True)


def enquiry_form(service_name):
    """Same form as the homepage (same Formspree endpoint and fields) plus the page's service."""
    home = open("index.html", encoding="utf-8").read()
    m = re.search(r'(      <form id="enquiry".*?</form>)', home, re.S)
    if not m:
        sys.exit("Could not find the enquiry form in index.html")
    form = m.group(1)
    hidden = f'\n        <input type="hidden" name="service" value="{e(service_name)}">'
    return form.replace('novalidate>', 'novalidate>' + hidden, 1)


def hero_figure(s):
    im = s.get("image")
    if not im:
        return ""
    base = "https://images.unsplash.com/" + im["id"]
    q = "&fit=crop&crop=entropy&auto=format&q=70"
    srcset = ", ".join(f"{base}?w={w}&h={round(w / 1.15)}{q} {w}w" for w in (480, 760, 1100, 1500))
    ref = "?utm_source=woolph_marketing&utm_medium=referral"
    return f"""      <figure class="wm-heroArtwork wm-svcArtwork">
        <img class="wm-heroImage" src="{base}?w=1100&h=957{q}" srcset="{srcset}"
             sizes="(max-width: 640px) calc(100vw - 40px), (max-width: 900px) 45vw, 640px"
             width="1100" height="957" alt="{e(im['alt'])}" fetchpriority="high" decoding="async">
      </figure>"""


def hero_aside(s):
    a = s.get("hero_aside")
    if not a:
        return ""
    points = "".join(f"<li>{e(p)}</li>" for p in a["points"])
    href, label = a["link"]
    return f"""      <aside class="wm-svcAside" aria-label="{e(a['name'])} at a glance">
        <p class="wm-eyebrow">{e(a['label'])}</p>
        <p class="wm-asideName">{e(a['name'])}</p>
        <p class="wm-asidePrice"><span>{e(a['price'])}</span> {e(a['price_note'])}</p>
        <p class="wm-asideCare">{e(a['care'])}</p>
        <ul class="wm-serviceBullets">{points}</ul>
        <a class="wm-serviceMore" href="{e(href)}">{e(label)} →</a>
      </aside>"""


def table(rows, head, caption=None):
    th = "".join(f'<th scope="col">{e(h)}</th>' for h in head)
    body = "\n".join(
        "          <tr" + (' class="wm-tableFeatured"' if r[0].startswith("*") else "") + ">"
        + f'<th scope="row">{e(r[0].lstrip("*"))}</th>' + "".join(f"<td>{e(c)}</td>" for c in r[1:]) + "</tr>"
        for r in rows
    )
    cap = f"\n        <p class=\"wm-tableNote\">{caption}</p>" if caption else ""
    return f"""        <div class="wm-tableWrap">
        <table class="wm-table">
          <thead><tr>{th}</tr></thead>
          <tbody>
{body}
          </tbody>
        </table>
        </div>{cap}"""


def extra_section(s):
    kind = s.get("extra")
    if kind == "church_compare":
        rows = [
            ("*Woolph Storefront & Giving + Care", "$1,250 once, then $99/mo", "Custom for your church", "Woolph, included in Care", "Built in; your provider's card fees apply"),
            ("Woolph Business + Care", "$750 once, then $59/mo", "Custom for your church", "Woolph, included in Care", "Links to your current giving provider"),
            ("Tithely Sites", "$19/mo", "Template you customize", "Your staff or volunteers", "Tithely Giving, 2.9% + 30¢ per card gift"),
            ("Nucleus", "$49/mo", "Template you customize", "Your staff or volunteers", "Separate giving tool"),
            ("Clover Sites", "$500 setup, then $29/mo", "Template you customize", "Your staff or volunteers", "Separate giving tool"),
        ]
        note = ('Platform prices as published in December 2026: '
                '<a href="https://www.b12.io/resource-center/website-design/best-church-website-builders/" target="_blank" rel="noopener">Tithely Sites</a>, '
                '<a href="https://nucleus.church/web" target="_blank" rel="noopener">Nucleus</a>, '
                '<a href="https://www.capterra.co.uk/software/186916/clover-sites" target="_blank" rel="noopener">Clover Sites</a>. '
                'Check each platform for current pricing.')
        return f"""
    <section class="wm-svcSection" aria-labelledby="compare-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">How it compares</p>
        <h2 id="compare-title">A custom site and a real person, for about the price of a builder.</h2>
      </div>
      <div>
{table(rows, ("Option", "Cost", "Design", "Weekly updates made by", "Online giving"), note)}
        <p><a class="wm-serviceMore" href="/demo/church/">See a demo church site →</a> &nbsp; <a class="wm-serviceMore" href="/guides/church-website-checklist/">The 27-point church website checklist →</a></p>
      </div>
    </section>
"""
    if kind == "care_plans":
        rows = [
            ("Launch Care", "$39", "$390", "One-page sites and lead magnets"),
            ("*Business Care", "$59", "$590", "Websites up to five pages"),
            ("Storefront & Giving Care", "$99", "$990", "Online stores and giving sites, including checkout and gift notifications"),
            ("Hosting only", "$20", "—", "Kept online and secure; edits at $75/hr in 30-minute blocks"),
        ]
        return f"""
    <section class="wm-svcSection" id="plans" aria-labelledby="plans-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">Plans</p>
        <h2 id="plans-title">One Care plan for each size of site.</h2>
      </div>
      <div>
{table(rows, ("Plan", "Monthly", "Paid yearly (2 months free)", "Looks after"), 'No long-term contract on any plan. Build prices are on the <a href="/pricing/">pricing page</a>.')}
      </div>
    </section>
"""
    return ""


def jsonld(s):
    url = f"{BASE}/services/{s['slug']}/"
    graph = [
        {
            "@type": "Service",
            "@id": url + "#service",
            "name": f"{s['name']} in Philadelphia",
            "serviceType": s["name"],
            "description": s["desc"],
            "url": url,
            **({"image": f"https://images.unsplash.com/{s['image']['id']}?w=1200&h=630&fit=crop&auto=format&q=70"} if s.get("image") else {}),
            "provider": {"@id": f"{BASE}/#business"},
            "areaServed": [
                {"@type": "City", "name": "Philadelphia"},
                {"@type": "State", "name": "Pennsylvania"},
                {"@type": "State", "name": "New Jersey"},
            ],
            "audience": {"@type": "Audience", "audienceType": "Small businesses, churches, and ministries"},
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": s["name"],
                "itemListElement": s.get("offers") or [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": h}} for h, _ in s["included"]
                ],
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                {"@type": "ListItem", "position": 2, "name": "Services", "item": f"{BASE}/#services"},
                {"@type": "ListItem", "position": 3, "name": s["name"], "item": url},
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faqs"]
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def page(s):
    url = f"{BASE}/services/{s['slug']}/"
    included = "\n".join(
        f'          <article class="wm-serviceRow"><span class="wm-serviceNumber">{i:02d}</span>'
        f"<div><h3>{e(h)}</h3><p>{e(p)}</p></div></article>"
        for i, (h, p) in enumerate(s["included"], 1)
    )
    audience = "\n".join(
        f'        <article><p class="wm-optionLabel">{e(label)}</p><p>{e(text)}</p></article>'
        for label, text in zip(s.get("audience_labels", AUDIENCE_LABELS), s["audience"])
    )
    process = "\n".join(
        f'        <li><span class="wm-serviceNumber">{i:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></li>'
        for i, (h, p) in enumerate(s["process"], 1)
    )
    faqs = "\n".join(
        f"        <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in s["faqs"]
    )
    related = "\n".join(
        f'        <a class="wm-svcRelated" href="/services/{r}/"><span class="wm-serviceNumber">{BY_SLUG[r]["num"]}</span>'
        f'<span>{e(BY_SLUG[r]["name"])}</span><span aria-hidden="true">→</span></a>'
        for r in s["related"]
    )
    proof = ""
    if s.get("proof"):
        cards = "\n".join(
            f'        <article class="wm-svcProof"><p class="wm-projectContextLabel">{e(tag)}</p><h3>{e(name)}</h3>'
            f'<p>{e(text)}</p><a class="wm-serviceMore" href="{e(href)}"'
            + (' target="_blank" rel="noopener"' if href.startswith("http") else "")
            + f">{e(label)}</a></article>"
            for name, tag, text, href, label in s["proof"]
        )
        proof = f"""
    <section class="wm-svcSection" aria-labelledby="proof-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">Recent work</p>
        <h2 id="proof-title">Recent Philadelphia work</h2>
      </div>
      <div class="wm-svcProofGrid">
{cards}
      </div>
    </section>
"""
    footer_links = "\n".join(
        f'      <a href="/services/{x["slug"]}/">{e(x["name"])}</a>' for x in SERVICES
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(s['title'])}</title>
  <meta name="description" content="{e(s['desc'])}" />
  <link rel="canonical" href="{url}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#f6f4ee" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />

  <meta property="og:site_name" content="Woolph Marketing" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{e(s['title'])}" />
  <meta property="og:description" content="{e(s['desc'])}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{BASE}/images/og-image-2026.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(s['title'])}" />
  <meta name="twitter:description" content="{e(s['desc'])}" />
  <meta name="twitter:image" content="{BASE}/images/og-image-2026.png" />

  <script type="application/ld+json">
{jsonld(s)}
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
        <a href="/pricing/">Pricing</a>
        <a href="/work/">Work</a>
        <a href="/about/" class="wm-navSecondary">About</a>
        <a href="tel:+12159893221" class="wm-navPhone">(215) 989-3221</a>
        <a href="https://cal.com/aaron-williams-woolph-marketing/20min" class="wm-navCta" target="_blank" rel="noopener">Book a call</a>
      </nav>
    </header>

    <nav class="wm-breadcrumb" aria-label="Breadcrumb">
      <a href="/">Home</a><span aria-hidden="true">/</span><a href="/#services">Services</a><span aria-hidden="true">/</span><span aria-current="page">{e(s['name'])}</span>
    </nav>

    <section class="wm-svcHero" aria-labelledby="svc-title">
      <div class="wm-svcHeroCopy">
        <p class="wm-eyebrow">{s['num']} · {e(s['name'])} · Philadelphia</p>
        <h1 id="svc-title">{e(s['h1'])}</h1>
        <p class="wm-heroDescription">{e(s['lead'])}</p>
        <div class="wm-svcActions">
          <a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">{e(s.get('cta') or 'Talk about ' + s['short'].lower())}</a>
          <a class="wm-svcSecondary" href="/#work">See the work</a>
        </div>
      </div>
{hero_figure(s) or hero_aside(s)}
    </section>

    <section class="wm-services wm-svcIncluded" aria-labelledby="included-title">
      <div class="wm-sectionIntro">
        <p class="wm-eyebrow">What's included</p>
        <h2 id="included-title">{e(s.get('included_title') or 'What ' + s['short'].lower() + ' covers')}</h2>
        <p>{e(s.get('included_note', 'Available on its own or as part of a bundled monthly retainer, scoped to what your organization needs.'))}</p>
      </div>
      <div class="wm-serviceList">
{included}
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="audience-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">Who it's for</p>
        <h2 id="audience-title">{e(s.get('audience_title', 'Built for small businesses, churches & ministries'))}</h2>
      </div>
      <div class="wm-svcAudience">
{audience}
      </div>
    </section>
{extra_section(s)}{proof}
    <section class="wm-svcSection" aria-labelledby="process-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">How it works</p>
        <h2 id="process-title">How it runs</h2>
      </div>
      <ol class="wm-svcProcess">
{process}
      </ol>
    </section>

    <section class="wm-svcSection wm-svcFaqWrap" aria-labelledby="faq-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">FAQ</p>
        <h2 id="faq-title">Questions, answered</h2>
      </div>
      <div class="wm-svcFaq">
{faqs}
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="related-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">Related services</p>
        <h2 id="related-title">Works well with</h2>
      </div>
      <div class="wm-svcRelatedList">
{related}
      </div>
    </section>

    <section class="wm-engagement wm-svcContact" id="engagement" aria-labelledby="contact-title">
      <div class="wm-engagementHeading">
        <p class="wm-eyebrow">Start a conversation</p>
        <h2 id="contact-title">Book a 20-minute call.</h2>
        <p class="wm-svcContactNote">You'll work with Aaron Williams directly: the person who plans the strategy also builds it, with no handoffs. Expect a reply within two business days.</p>
        <p class="wm-calRow"><a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Pick a time on my calendar</a><span>or send the form below and I'll reply by email.</span></p>
      </div>
{enquiry_form(s['name'])}
    </section>

    <footer class="wm-footer">
      <span>Woolph Marketing</span>
      <span>Philadelphia websites for small businesses, churches &amp; ministries</span>
      <a href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book a 20-minute call</a>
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
    for s in SERVICES:
        assert len(s["title"]) <= 60, (s["slug"], len(s["title"]))
        assert len(s["desc"]) <= 165, (s["slug"], len(s["desc"]))
        out = f"services/{s['slug']}/index.html"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(s))
        print("wrote", out)
