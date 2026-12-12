"""Build case studies (/work/), /about/, /contact/ and /guides/website-cost-philadelphia/.

Run from the repo root, after build_services.py:  python3 tools/build_pages.py
Content for case studies lives in tools/pages_content.py; About, Contact and the
guide are written below.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_services import BASE, CSS_V, JS_V, enquiry_form  # noqa: E402
from services_content import SERVICES  # noqa: E402
from pages_content import CHURCH_GUIDE_SOURCES, CASE_STUDIES as ALL_CASE_STUDIES, GUIDE_SOURCES  # noqa: E402

CASE_STUDIES = [c for c in ALL_CASE_STUDIES if c.get("live")]

e = lambda t: html.escape(t, quote=True)
FONTS = """  <link rel="preconnect" href="https://api.fontshare.com" crossorigin />
  <link rel="preconnect" href="https://cdn.fontshare.com" crossorigin />
  <link href="https://api.fontshare.com/v2/css?f[]=zodiak@400,401,500,700&display=swap" rel="stylesheet" />"""
UPDATED = "2026-12-11"


def head(title, desc, path, graph, og_type="website", image=None):
    url = BASE + path
    img = image or f"{BASE}/images/og-image-2026.png"
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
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
  <meta property="og:type" content="{og_type}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{img}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(desc)}" />
  <meta name="twitter:image" content="{img}" />

  <script type="application/ld+json">
{ld}
  </script>

{FONTS}
  <link rel="stylesheet" href="/assets/site.css?v={CSS_V}" />
</head>
<body>
<main class="wm-site">
  <div class="wm-frame">
"""


def header(current=None):
    def a(href, label, key, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'        <a href="{href}"{c}{cur}>{label}</a>'
    links = "\n".join([
        a("/#services", "Websites", "websites"),
        a("/#growth", "Add-ons", "addons", "wm-navSecondary"),
        a("/pricing/", "Pricing", "pricing"),
        a("/work/", "Work", "work"),
        a("/about/", "About", "about", "wm-navSecondary"),
        '        <a href="tel:+12159893221" class="wm-navPhone">(215) 989-3221</a>',
        '        <a href="https://cal.com/aaron-williams-woolph-marketing/20min" class="wm-navCta" target="_blank" rel="noopener">Book a call</a>',
    ])
    return f"""
    <header class="wm-header">
      <a class="wm-wordmark" href="/" aria-label="Woolph Marketing home">
        <svg class="wm-wordmarkMark" viewBox="73.1 134.2 46.8 30.6" aria-hidden="true" focusable="false" fill="currentColor" stroke="currentColor" stroke-linejoin="miter"><path d="M88.162 134.827l8.377 19.315 8.357-19.268z" stroke-width=".833"/><path d="M73.554 134.664h12.171l9.525 21.97-4.513 7.816z" stroke-width=".511"/><path d="M119.435 134.664h-12.171l-9.525 21.97 4.513 7.816z" stroke-width=".511"/></svg>
        <span class="wm-wordmarkName">woolph</span>
        <span class="wm-wordmarkRule" aria-hidden="true"></span>
        <span class="wm-wordmarkLabel">marketing</span>
      </a>
      <nav class="wm-navigation" aria-label="Main navigation">
{links}
      </nav>
    </header>
"""


def breadcrumb(items):
    parts = []
    for i, (label, href) in enumerate(items):
        if i:
            parts.append('<span aria-hidden="true">/</span>')
        parts.append(f'<a href="{href}">{e(label)}</a>' if href else f'<span aria-current="page">{e(label)}</span>')
    return f"""
    <nav class="wm-breadcrumb" aria-label="Breadcrumb">
      {''.join(parts)}
    </nav>
"""


def breadcrumb_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, **({"item": BASE + href} if href else {})}
        for i, (label, href) in enumerate(items, 1)]}


def contact_section(service, heading="Book a 20-minute call.", eyebrow="Start a conversation", section_id="engagement"):
    return f"""
    <section class="wm-engagement wm-svcContact" id="{section_id}" aria-labelledby="contact-title">
      <div class="wm-engagementHeading">
        <p class="wm-eyebrow">{e(eyebrow)}</p>
        <h2 id="contact-title">{e(heading)}</h2>
        <p class="wm-svcContactNote">You'll talk with Aaron Williams directly: the person who plans your site also builds it and looks after it. Expect a reply within one business day.</p>
        <p class="wm-calRow"><a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Pick a time on my calendar</a><span>or send the form below and I'll reply by email.</span></p>
      </div>
{enquiry_form(service)}
    </section>
"""


def footer():
    svc = "\n".join(f'      <a href="/services/{x["slug"]}/">{e(x["name"])}</a>' for x in SERVICES)
    return f"""
    <footer class="wm-footer">
      <span>Woolph Marketing</span>
      <span>Philadelphia websites for small businesses, churches &amp; ministries</span>
      <a href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book a 20-minute call</a>
    </footer>
    <nav class="wm-footerNav" aria-label="Services">
{svc}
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


def write(path, content):
    out = path.strip("/") + "/index.html"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", out)


# ---------------------------------------------------------------- case studies
def case_page(c, idx):
    path = f"/work/{c['slug']}/"
    crumbs = [("Home", "/"), ("Work", "/work/"), (c["short"], None)]
    src, w, h, alt = c["image"]
    graph = [
        {
            "@type": "Article",
            "@id": BASE + path + "#article",
            "headline": c["h1"],
            "description": c["desc"],
            "image": BASE + src,
            "datePublished": c["published"],
            "dateModified": UPDATED,
            "mainEntityOfPage": BASE + path,
            "author": {"@id": f"{BASE}/#aaron-williams"},
            "publisher": {"@id": f"{BASE}/#business"},
            "about": {"@type": "Organization", "name": c["name"], "url": c["url"]},
        },
        breadcrumb_ld(crumbs),
    ]
    facts = [("Client", c["name"]), ("Type", c["kind"]), ("Location", c["place"]), ("Scope", " · ".join(c["scope"]))]
    facts_html = "\n".join(f"        <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
    result = ""
    if c["result"]:
        big, label = c["result"]
        result = f"""
    <section class="wm-proof wm-caseResult" aria-label="Result">
      <dl class="wm-proofList">
        <div class="wm-proofItem wm-proofLead"><dt>{e(label)}</dt><dd>{e(big)}</dd></div>
      </dl>
    </section>
"""
    brief = "\n".join(f"        <p>{e(p)}</p>" for p in c["brief"])
    built = "\n".join(
        f'          <article class="wm-serviceRow"><span class="wm-serviceNumber">{i:02d}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></article>'
        for i, (t, d) in enumerate(c["built"], 1)
    )
    others = [x for x in CASE_STUDIES if x["slug"] != c["slug"]][:3]
    more = "\n".join(
        f'        <a class="wm-svcRelated" href="/work/{o["slug"]}/"><span class="wm-serviceNumber">{CASE_STUDIES.index(o) + 1:02d}</span>'
        f'<span>{e(o["short"])} <small class="wm-relatedKind">{e(o["kind"])}</small></span><span aria-hidden="true">→</span></a>'
        for o in others
    )
    svc_href, svc_label = c["service"]
    return (head(c["title"], c["desc"], path, graph, "article", BASE + src) + header("work") + breadcrumb(crumbs) + f"""
    <section class="wm-svcHero" aria-labelledby="case-title">
      <div class="wm-svcHeroCopy">
        <p class="wm-eyebrow">Case study · {e(c['kind'])}</p>
        <h1 id="case-title">{e(c['h1'])}</h1>
        <p class="wm-heroDescription">{e(c['lead'])}</p>
        <div class="wm-svcActions">
          <a class="wm-primaryAction" href="{e(c['url'])}" target="_blank" rel="noopener">Visit the website ↗</a>
          <a class="wm-svcSecondary" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book a call about yours</a>
        </div>
      </div>
      <figure class="wm-heroArtwork wm-svcArtwork wm-caseShot">
        <img class="wm-heroImage" src="{src}" width="{w}" height="{h}" alt="{e(alt)}" fetchpriority="high" decoding="async">
      </figure>
    </section>

    <section class="wm-caseFacts" aria-label="Project facts">
      <dl>
{facts_html}
      </dl>
    </section>
{result}
    <section class="wm-svcSection" aria-labelledby="brief-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">The brief</p>
        <h2 id="brief-title">What the site had to do</h2>
      </div>
      <div class="wm-prose">
{brief}
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="built-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">What was built</p>
        <h2 id="built-title">How the site does it</h2>
      </div>
      <div class="wm-serviceList">
{built}
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="takeaway-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">The takeaway</p>
        <h2 id="takeaway-title">What it means for your site</h2>
      </div>
      <div class="wm-prose">
        <p class="wm-prosePull">{e(c['takeaway'])}</p>
        <p><a class="wm-serviceMore" href="{svc_href}">{e(svc_label)} at Woolph →</a></p>
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="more-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">More work</p>
        <h2 id="more-title">Other projects</h2>
      </div>
      <div class="wm-svcRelatedList">
{more}
        <a class="wm-svcRelated" href="/work/"><span class="wm-serviceNumber">→</span><span>All case studies</span><span aria-hidden="true">→</span></a>
      </div>
    </section>
""" + contact_section(f"Case study: {c['short']}") + footer())


def work_hub():
    path = "/work/"
    crumbs = [("Home", "/"), ("Work", None)]
    graph = [
        {"@type": "CollectionPage", "@id": BASE + path + "#page", "url": BASE + path,
         "name": "Woolph Marketing case studies", "isPartOf": {"@id": f"{BASE}/#website"},
         "hasPart": [{"@type": "Article", "headline": c["h1"], "url": f"{BASE}/work/{c['slug']}/"} for c in CASE_STUDIES]},
        breadcrumb_ld(crumbs),
    ]
    cards = "\n".join(f"""        <article class="wm-projectRow">
          <a class="wm-projectCard" href="/work/{c['slug']}/">
            <div class="wm-projectMedia"><img class="wm-projectImage" src="{c['image'][0]}" width="{c['image'][1]}" height="{c['image'][2]}" loading="lazy" decoding="async" alt="{e(c['image'][3])}"></div>
            <div class="wm-projectMeta"><div><span class="wm-projectNumber">{e(c['kind'])}</span><h2 class="wm-projectName">{e(c['name'])}</h2></div><span class="wm-projectVisit">Read the case study <span aria-hidden="true">→</span></span></div>
          </a>
          <div class="wm-projectContext"><p class="wm-projectContextLabel">{e(c['result'][0] + ' ' + c['result'][1]) if c['result'] else e(c['place'])}</p><p>{e(c['h1'])}</p></div>
        </article>""" for c in CASE_STUDIES)
    return (head("Case Studies: Philadelphia Website Projects | Woolph", "Website case studies from Woolph Marketing: live client sites designed, built and looked after by Aaron Williams in Philadelphia.", path, graph)
            + header("work") + breadcrumb(crumbs) + f"""
    <section class="wm-work wm-workHub" aria-labelledby="work-title">
      <header class="wm-workIntro">
        <div>
          <p class="wm-eyebrow">Case studies</p>
          <h1 id="work-title">Selected work, live and in use.</h1>
        </div>
        <p>Every project here was planned, designed and built by Aaron Williams. Each case study covers the brief, what was built, and what it means for a site like yours.</p>
      </header>
      <div class="wm-workList">
{cards}
      </div>
    </section>
""" + contact_section("Work page") + footer())


# ---------------------------------------------------------------- about
def about_page():
    path = "/about/"
    crumbs = [("Home", "/"), ("About", None)]
    graph = [
        {"@type": "AboutPage", "@id": BASE + path + "#page", "url": BASE + path, "name": "About Woolph Marketing and Aaron Williams",
         "isPartOf": {"@id": f"{BASE}/#website"}, "about": {"@id": f"{BASE}/#business"}, "mainEntity": {"@id": f"{BASE}/#aaron-williams"}},
        {"@type": "Person", "@id": f"{BASE}/#aaron-williams", "name": "Aaron Williams", "jobTitle": "Founder, web designer and developer",
         "worksFor": {"@id": f"{BASE}/#business"}, "image": f"{BASE}/images/aaron-portrait.webp",
         "homeLocation": {"@type": "City", "name": "Philadelphia"},
         "knowsAbout": ["Web design", "Web development", "Local SEO", "Marketing automation", "Shopify", "Email marketing"],
         "sameAs": ["https://www.linkedin.com/in/aaron-williams-388862427"]},
        breadcrumb_ld(crumbs),
    ]
    work = "\n".join(
        f'        <a class="wm-svcRelated" href="/work/{c["slug"]}/"><span class="wm-serviceNumber">{i:02d}</span>'
        f'<span>{e(c["short"])} <small class="wm-relatedKind">{e(c["kind"])}</small></span><span aria-hidden="true">→</span></a>'
        for i, c in enumerate(CASE_STUDIES, 1)
    )
    principles = [
        ("One person, start to finish", "The person on your first call writes the plan, designs the site, writes the code and makes your monthly updates. Nothing gets lost in a handoff."),
        ("Fixed prices, in writing", "Every build has a published price, and every Care plan has a flat monthly fee. Anything outside the plan is quoted before work starts."),
        ("Sites you own", "Your domain, content and code belong to you. Sites are custom-coded, not locked inside a website-builder subscription."),
        ("Built to be found", "Fast pages, clean structure, structured data and local-search basics come standard, because a site nobody finds can't do its job."),
    ]
    p_html = "\n".join(
        f'          <article class="wm-serviceRow"><span class="wm-serviceNumber">{i:02d}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></article>'
        for i, (t, d) in enumerate(principles, 1)
    )
    return (head("About Aaron Williams & Woolph Marketing | Philadelphia", "Woolph Marketing is Aaron Williams, a Philadelphia web designer and developer building fixed-price websites for small businesses, churches and ministries since 2020.", path, graph)
            + header("about") + breadcrumb(crumbs) + """
    <section class="wm-about wm-aboutPage" aria-labelledby="about-title">
      <div class="wm-aboutCopy">
        <p class="wm-eyebrow">About · Woolph Marketing</p>
        <h1 id="about-title">The person who builds your site is the person who looks after it.</h1>
        <div class="wm-aboutBody">
          <p>Woolph Marketing is Aaron Williams, a Philadelphia-based web designer, developer and marketing operator. Woolph launched in 2020 with a simple premise: do the work that actually gets somewhere, and don't add layers that slow it down.</p>
          <p>Every project in the portfolio was planned, built, launched and marketed by one person, including a donor experience for Children of Paradise Inc. that lifted total donations 33%, and a brand site and merch shop for Philadelphia comedian Ms. Darkchild.</p>
          <p>Today Woolph builds fixed-price websites for small businesses, churches and ministries in Philadelphia and South Jersey, and works with clients anywhere in the US, keeping every site current on a monthly Care plan.</p>
        </div>
        <div class="wm-svcActions">
          <a class="wm-primaryAction" href="https://cal.com/aaron-williams-woolph-marketing/20min" target="_blank" rel="noopener">Book a 20-minute call</a>
          <a class="wm-svcSecondary" href="/pricing/">See pricing</a>
        </div>
      </div>
      <div class="wm-aboutAside">
        <figure class="wm-portrait"><img src="/images/aaron-portrait.webp" width="450" height="440" decoding="async" alt="Aaron Williams, founder of Woolph Marketing"></figure>
        <p class="wm-quote">“The strategist and the person who writes the code are the same person. That changes the pace of everything.”</p>
        <p class="wm-eyebrow">Tools &amp; stack</p>
        <ul class="wm-stack">
          <li>HTML · CSS · JS</li><li>GitHub</li><li>Shopify / Liquid</li><li>Formspree</li><li>Make (Integromat)</li><li>Klaviyo</li><li>SEO &amp; content</li><li>AI-assisted development</li>
        </ul>
      </div>
    </section>

    <section class="wm-proof" aria-label="Track record">
      <dl class="wm-proofList">
        <div class="wm-proofItem wm-proofLead"><dt>Total donations for Children of Paradise after their website rebuild</dt><dd>+33%</dd><a class="wm-proofLink" href="/work/children-of-paradise/">Read the case study <span aria-hidden="true">→</span></a></div>
        <div class="wm-proofItem"><dt>Building websites in Philadelphia since</dt><dd>2020</dd></div>
        <div class="wm-proofItem"><dt>Fixed price for a five-page website, published up front</dt><dd>$750</dd></div>
        <div class="wm-proofItem"><dt>Point of contact, from first call to every monthly update</dt><dd>1</dd></div>
      </dl>
    </section>

    <section class="wm-svcSection" aria-labelledby="how-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">How Woolph works</p>
        <h2 id="how-title">Four promises behind every site</h2>
      </div>
      <div class="wm-serviceList">
""" + p_html + """
      </div>
    </section>

    <section class="wm-svcSection" aria-labelledby="work-title">
      <div class="wm-svcSectionHead">
        <p class="wm-eyebrow">The work</p>
        <h2 id="work-title">Case studies</h2>
      </div>
      <div class="wm-svcRelatedList">
""" + work + """
      </div>
    </section>
""" + contact_section("About page") + footer())


# ---------------------------------------------------------------- contact
def contact_page():
    path = "/contact/"
    crumbs = [("Home", "/"), ("Contact", None)]
    graph = [
        {"@type": "ContactPage", "@id": BASE + path + "#page", "url": BASE + path, "name": "Contact Woolph Marketing",
         "isPartOf": {"@id": f"{BASE}/#website"}, "about": {"@id": f"{BASE}/#business"}},
        {"@type": "ProfessionalService", "@id": f"{BASE}/#business", "name": "Woolph Marketing", "url": f"{BASE}/",
         "telephone": "+1-215-989-3221", "email": "woolphllc@gmail.com",
         "address": {"@type": "PostalAddress", "addressLocality": "Philadelphia", "addressRegion": "PA", "addressCountry": "US"},
         "areaServed": [{"@type": "City", "name": "Philadelphia"}, {"@type": "State", "name": "Pennsylvania"}, {"@type": "State", "name": "New Jersey"}],
         "contactPoint": {"@type": "ContactPoint", "telephone": "+1-215-989-3221", "email": "woolphllc@gmail.com", "contactType": "sales", "areaServed": "US", "availableLanguage": "English"}},
        breadcrumb_ld(crumbs),
    ]
    return (head("Contact Woolph Marketing | Philadelphia Web Design", "Book a 20-minute call with Woolph Marketing, a Philadelphia web design studio. Call (215) 989-3221, email, or send the form. Replies within one business day.", path, graph)
            + header("contact") + breadcrumb(crumbs) + """
    <section class="wm-svcHero wm-contactHero" aria-labelledby="contact-page-title">
      <div class="wm-svcHeroCopy">
        <p class="wm-eyebrow">Contact · Philadelphia, PA</p>
        <h1 id="contact-page-title">Book a 20-minute call.</h1>
        <p class="wm-heroDescription">Tell Aaron what your business, church or ministry is working toward. You'll hear which plan fits and what it costs, in plain numbers, usually with a written proposal the same day.</p>
      </div>
      <aside class="wm-svcAside wm-contactCard" aria-label="Contact details">
        <p class="wm-eyebrow">Reach Aaron directly</p>
        <dl class="wm-contactList">
          <div><dt>Phone</dt><dd><a href="tel:+12159893221">(215) 989-3221</a></dd></div>
          <div><dt>Email</dt><dd><a href="mailto:woolphllc@gmail.com">woolphllc@gmail.com</a></dd></div>
          <div><dt>Based in</dt><dd>Philadelphia, PA</dd></div>
          <div><dt>Serving</dt><dd>Philadelphia, South Jersey and clients remotely beyond the region</dd></div>
          <div><dt>Replies</dt><dd>Within one business day</dd></div>
        </dl>
      </aside>
    </section>
""" + contact_section("Contact page", heading="Send a request.", eyebrow="The form", section_id="engagement") + footer())


# ---------------------------------------------------------------- cost guide
GUIDE_FAQ = [
    ("How much does a small business website cost in Philadelphia?", "Most small businesses pay $500 to $5,000 for a freelance-built site or $3,000 to $15,000 for a small agency, plus $50 to $500 a month to host and maintain it, according to 2026 pricing guides. Woolph's fixed prices are $350, $750 and $1,250, with Care plans from $39 a month."),
    ("Is a website builder like Wix or Squarespace cheaper?", "Up front, yes: builder plans start around $16 to $17 a month. The cost moves to your time, because you design, write and update the site yourself, and the site stays tied to that subscription."),
    ("What are the ongoing costs of a website?", "Hosting typically runs $10 to $50 a month, a domain $10 to $20 a year, and updates and edits either a monthly maintenance plan or an hourly rate. A Care plan bundles these into one monthly fee."),
    ("How much does a church website cost?", "Do-it-yourself church platforms run about $19 to $49 a month, plus card fees on online gifts. A custom church site from Woolph with online giving is $1,250 to build and $99 a month, with weekly updates made for you."),
    ("Why do agency quotes vary so much?", "Agencies price by scope and hours. Custom design, the number of pages, copywriting, booking or payments, integrations and ongoing support all move the price, which is why a fixed-price tier with a written scope is easier to compare."),
]


def guide_page():
    path = "/guides/website-cost-philadelphia/"
    crumbs = [("Home", "/"), ("Guides", None), ("Website cost in Philadelphia", None)]
    crumbs_ld = [("Home", "/"), ("Website cost in Philadelphia", None)]
    title = "How Much Does a Website Cost in Philadelphia? (2026)"
    desc = "Small business website costs in Philadelphia for 2026: builders, freelancers, agencies and Woolph's fixed prices, plus ongoing costs and what changes the price."
    graph = [
        {"@type": "Article", "@id": BASE + path + "#article", "headline": title, "description": desc,
         "datePublished": UPDATED, "dateModified": UPDATED, "mainEntityOfPage": BASE + path,
         "author": {"@id": f"{BASE}/#aaron-williams"}, "publisher": {"@id": f"{BASE}/#business"},
         "image": f"{BASE}/images/og-image-2026.png", "about": "Small business website pricing in Philadelphia",
         "citation": [u for _, u in GUIDE_SOURCES]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GUIDE_FAQ]},
        breadcrumb_ld(crumbs_ld),
    ]
    faqs = "\n".join(f"        <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in GUIDE_FAQ)
    sources = "\n".join(f'          <li><a href="{u}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in GUIDE_SOURCES)
    return (head(title + " | Woolph", desc, path, graph, "article")
            + header() + breadcrumb([("Home", "/"), ("Website cost in Philadelphia", None)]) + """
    <article class="wm-guide" aria-labelledby="guide-title">
      <header class="wm-guideHead">
        <p class="wm-eyebrow">Guide · Updated December 2026</p>
        <h1 id="guide-title">How much does a small business website cost in Philadelphia?</h1>
        <p class="wm-heroDescription"><strong>Short answer:</strong> in 2026, most small businesses pay <strong>$500 to $5,000</strong> for a site from a freelancer or <strong>$3,000 to $15,000</strong> from a small agency, then <strong>$50 to $500 a month</strong> to host and maintain it. Website builders cost less up front but take your time. Woolph's fixed prices are <strong>$350, $750 and $1,250</strong>, with a Care plan from <strong>$39 a month</strong>.</p>
        <p class="wm-guideByline">By <a href="/about/">Aaron Williams</a>, Woolph Marketing · Philadelphia web designer since 2020</p>
      </header>

      <section class="wm-guideSection" aria-labelledby="g-options">
        <h2 id="g-options">What each option costs</h2>
        <p>National 2026 pricing guides put small business websites in four rough bands. Philadelphia prices sit inside the same ranges.</p>
        <div class="wm-tableWrap">
        <table class="wm-table">
          <thead><tr><th scope="col">Option</th><th scope="col">Up front</th><th scope="col">Monthly</th><th scope="col">Best for</th></tr></thead>
          <tbody>
          <tr><th scope="row">Website builder (Wix, Squarespace)</th><td>$0</td><td>About $16 to $50</td><td>Owners with time to design, write and update the site themselves</td></tr>
          <tr><th scope="row">Freelance designer</th><td>$500 to $5,000</td><td>Varies; often hourly</td><td>A one-off site with a clear scope</td></tr>
          <tr><th scope="row">Small agency</th><td>$3,000 to $15,000</td><td>$50 to $500 maintenance</td><td>Larger sites, custom features and ongoing campaigns</td></tr>
          <tr class="wm-tableFeatured"><th scope="row">Woolph (fixed price)</th><td>$350, $750 or $1,250</td><td>$39 to $99 Care plan</td><td>Small businesses, churches and ministries that want a custom site kept current for them</td></tr>
          </tbody>
        </table>
        </div>
        <p class="wm-tableNote">Builder, freelance and agency ranges from <a href="https://dev.to/allenarduino/how-much-does-a-small-business-website-cost-in-2026-2i0k" target="_blank" rel="noopener">Formgrid's 2026 guide</a>; maintenance range from <a href="https://www.apexure.com/blog/website-maintenance-cost" target="_blank" rel="noopener">Apexure</a>.</p>
      </section>

      <section class="wm-guideSection" aria-labelledby="g-factors">
        <h2 id="g-factors">What changes the price</h2>
        <ul class="wm-guideList">
          <li><strong>Number of pages.</strong> A one-page site with a single offer costs far less than a five-page site with services, about and contact pages.</li>
          <li><strong>Taking payments.</strong> Online stores, booking with deposits and church giving add setup, testing and payment-provider work.</li>
          <li><strong>Custom design or a template.</strong> A template is faster; a custom design fits your brand and is built around your visitors.</li>
          <li><strong>Who writes the words.</strong> Copywriting is often quoted separately. Ask whether it's included.</li>
          <li><strong>Integrations.</strong> Booking calendars, CRMs, email platforms and text messaging each add setup time.</li>
          <li><strong>Search setup.</strong> Structured data, a sitemap, Google Business Profile alignment and fast pages should be standard, but are sometimes sold as extras.</li>
        </ul>
      </section>

      <section class="wm-guideSection" aria-labelledby="g-ongoing">
        <h2 id="g-ongoing">The ongoing costs most quotes leave out</h2>
        <p>The build is a one-time cost. Keeping the site online, secure and current is not. Typical 2026 figures:</p>
        <div class="wm-tableWrap">
        <table class="wm-table">
          <thead><tr><th scope="col">Cost</th><th scope="col">Typical range</th><th scope="col">At Woolph</th></tr></thead>
          <tbody>
          <tr><th scope="row">Hosting</th><td>$10 to $50 a month</td><td>Included in Care, or $20 a month hosting only</td></tr>
          <tr><th scope="row">Domain name</th><td>$10 to $20 a year</td><td>Yours, registered in your name</td></tr>
          <tr><th scope="row">SSL certificate</th><td>Often included with hosting</td><td>Included</td></tr>
          <tr><th scope="row">Updates and edits</th><td>$50 to $150 an hour from a designer</td><td>Small monthly edits included in Care; otherwise $75 an hour</td></tr>
          <tr><th scope="row">Maintenance plan</th><td>$50 to $500 a month</td><td>$39, $59 or $99 a month</td></tr>
          </tbody>
        </table>
        </div>
        <p><a class="wm-serviceMore" href="/services/website-care-plans-philadelphia/">What a Woolph Care plan covers →</a></p>
      </section>

      <section class="wm-guideSection" aria-labelledby="g-church">
        <h2 id="g-church">What a church website costs</h2>
        <p>Churches usually compare a custom site with do-it-yourself church platforms. Tithely Sites starts at $19 a month, with card fees of 2.9% + 30¢ on each online gift; Nucleus is $49 a month; Clover Sites charges $500 to set up and $29 a month. On those platforms, staff or volunteers make the weekly updates.</p>
        <p>A custom church site from Woolph with online giving is $1,250 to build and $99 a month, with sermons, events and service-time updates made for you.</p>
        <p><a class="wm-serviceMore" href="/services/church-websites-philadelphia/">Church websites at Woolph →</a> &nbsp; <a class="wm-serviceMore" href="/guides/church-website-checklist/">Church website checklist →</a></p>
      </section>

      <section class="wm-guideSection" aria-labelledby="g-ask">
        <h2 id="g-ask">Five questions to ask before you hire anyone</h2>
        <ol class="wm-guideList">
          <li>Is the price fixed, and what exactly is in the scope?</li>
          <li>Who owns the domain, the content and the code when we're done?</li>
          <li>What does it cost each month after launch, and what does that include?</li>
          <li>Who makes changes after launch, and how fast?</li>
          <li>Can I see live sites you've built, and talk to the people who own them?</li>
        </ol>
      </section>

      <section class="wm-guideSection wm-svcFaq" aria-labelledby="g-faq">
        <h2 id="g-faq">Questions, answered</h2>
""" + faqs + """
      </section>

      <section class="wm-guideSection" aria-labelledby="g-sources">
        <h2 id="g-sources">Sources</h2>
        <ul class="wm-guideSources">
""" + sources + """
        </ul>
        <p class="wm-tableNote">Market ranges are national 2026 figures. Platform prices are as published in December 2026; check each provider for current pricing.</p>
      </section>
    </article>
""" + contact_section("Website cost guide", heading="Get a fixed price for your site.") + footer())


# ---------------------------------------------------------------- church checklist guide
CHURCH_PATH = "/guides/church-website-checklist/"

CHURCH_CHECKLIST = [
    ("g-visit", "First-time visitors", "A guest decides whether to come on Sunday from your homepage, usually on a phone. They need the basics in seconds.", [
        ("Service times and address on the homepage", "In plain text near the top, not only in an image or a PDF, so phones, Google and AI assistants can all read them."),
        ("A plan-your-visit page", "Where to park, which door to use, how long the service lasts, what people wear and what happens with children."),
        ("Tap-to-call and tap-for-directions", "The phone number and address are links that open the dialer and the map app."),
        ("Real photos of your people and building", "Guests want to see who they'll meet. Stock photos make every church look the same."),
        ("What you believe, in a few sentences", "A short beliefs or about page, with your denomination or affiliation if you have one."),
        ("Who leads the church", "Your pastor and leaders with photos and a line about each. People visit people."),
    ]),
    ("g-giving", "Online giving", "Giving should take less than a minute from any page. These are the checks that matter most.", [
        ("A Give button in the header of every page", "Not buried in a menu or the footer."),
        ("Three taps or fewer to finish a gift", "Amount, fund, pay. Test it on your own phone before Sunday."),
        ("Apple Pay and Google Pay", "Wallet payments skip typing a card number, which is where many phone gifts are abandoned."),
        ("Recurring giving", "Weekly or monthly gifts, set up once, steady giving through summer and bad-weather Sundays."),
        ("Funds to choose from", "Tithes and offerings, missions, building fund and special appeals, so every gift lands in the right place."),
        ("An option to cover the processing fee", "Many givers will add the card fee so the church receives the full amount."),
        ("Automatic receipts and year-end statements", "Givers need them for taxes; your treasurer shouldn't have to make them by hand."),
        ("Your church's processing rate checked", "Some payment providers offer discounted rates to registered nonprofits that mainly receive tax-deductible donations. Ask yours."),
        ("Giving on your own website address", "A giving page on your domain looks trustworthy and keeps people on your site, rather than sending them to an unfamiliar platform."),
    ]),
    ("g-current", "Keeping it current", "An out-of-date site tells visitors the church isn't active, even when it is.", [
        ("This week's sermon posted", "A sermon library by series and speaker, linked to YouTube, Facebook Live or your podcast."),
        ("Events that haven't already happened", "Remove past events every week, and keep holiday service times up a few weeks ahead."),
        ("One named person responsible for updates", "A staff member, a volunteer or your web provider, with a weekly routine, not \"whoever has time\"."),
        ("Forms that reach a real inbox", "Prayer requests, connection cards, volunteer sign-ups and membership classes, each sent to the person who responds."),
    ]),
    ("g-found", "Getting found in search and AI answers", "People search for \"church near me\" and ask AI assistants for recommendations. Both read the same signals.", [
        ("A complete Google Business Profile", "Category set to church, service times as hours, photos, and the same name, address and phone as your website."),
        ("Structured data for your church", "Markup that tells search engines your name, address, service times and events in a format they read directly."),
        ("A page for each ministry", "Youth, children, recovery, food pantry, small groups. Each one is something a person might search for."),
        ("Fast pages and a sitemap", "A site that loads in a couple of seconds on a phone, with a sitemap submitted to Google Search Console and Bing."),
    ]),
    ("g-access", "Accessibility and trust", "Everyone in your community should be able to use the site, and feel safe doing it.", [
        ("Readable text and strong contrast", "Large enough to read without zooming, dark text on a light background, following the W3C's WCAG guidelines."),
        ("Descriptions on images and captions on videos", "For visitors who use screen readers or watch with the sound off."),
        ("A secure site (https) and a privacy policy", "Especially on giving and prayer request pages."),
        ("A child safety statement", "If you run children's or youth ministry, say how children are kept safe."),
    ]),
]

CHURCH_FAQ = [
    ("What should a church website include?", "At minimum: service times and address on the homepage, a plan-your-visit page, what you believe, who leads the church, sermons, upcoming events, online giving and a way to contact you. Each ministry that people might search for deserves its own page."),
    ("Do church websites still matter if we're on Facebook?", "Yes. Lifeway Research found that 37% of Protestant churchgoers who switched churches relied on church websites while looking for a new one. A website is also what Google and AI assistants read when someone searches for a church nearby."),
    ("How should a church set up online giving?", "Put a Give button on every page, keep a gift to three taps or fewer, offer Apple Pay, Google Pay and recurring gifts, let givers choose a fund, and send receipts and year-end statements automatically."),
    ("How much does online giving cost a church?", "Card processing fees typically run around 2.9% plus 30 cents per gift on church platforms such as Tithely. Some payment providers offer lower rates to registered nonprofits that mainly receive tax-deductible donations, and many churches let givers choose to cover the fee."),
    ("How often should a church website be updated?", "Every week: this week's sermon, upcoming events and any change to service times. Past events and old announcements should come down as soon as they've happened."),
]


def church_guide_page():
    path = CHURCH_PATH
    title = "Church Website & Online Giving Checklist (2026)"
    desc = "A 27-point checklist for church websites in 2026: first-time visitors, online giving, weekly updates, search and AI visibility, and accessibility."
    crumbs_ld = [("Home", "/"), ("Church website checklist", None)]
    count = sum(len(items) for *_, items in CHURCH_CHECKLIST)
    assert count == 27, count
    graph = [
        {"@type": "Article", "@id": BASE + path + "#article", "headline": title, "description": desc,
         "datePublished": UPDATED, "dateModified": UPDATED, "mainEntityOfPage": BASE + path,
         "author": {"@id": f"{BASE}/#aaron-williams"}, "publisher": {"@id": f"{BASE}/#business"},
         "image": f"{BASE}/images/og-image-2026.png", "about": "Church websites and online giving",
         "citation": [u for _, u in CHURCH_GUIDE_SOURCES]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in CHURCH_FAQ]},
        breadcrumb_ld(crumbs_ld),
    ]
    toc = "\n".join(f'          <li><a href="#{sid}">{e(h)}</a> <span>{len(items)}</span></li>' for sid, h, _, items in CHURCH_CHECKLIST)
    sections = []
    for sid, h, intro, items in CHURCH_CHECKLIST:
        lis = "\n".join(f"          <li><strong>{e(t)}.</strong> {e(d)}</li>" for t, d in items)
        sections.append(f"""
      <section class="wm-guideSection" aria-labelledby="{sid}">
        <h2 id="{sid}">{e(h)}</h2>
        <p>{e(intro)}</p>
        <ul class="wm-checkList">
{lis}
        </ul>
      </section>""")
    faqs = "\n".join(f"        <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in CHURCH_FAQ)
    sources = "\n".join(f'          <li><a href="{u}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in CHURCH_GUIDE_SOURCES)
    return (head(title + " | Woolph", desc, path, graph, "article")
            + header() + breadcrumb([("Home", "/"), ("Church website checklist", None)]) + f"""
    <article class="wm-guide" aria-labelledby="guide-title">
      <header class="wm-guideHead">
        <p class="wm-eyebrow">Guide · Updated December 2026</p>
        <h1 id="guide-title">The church website and online giving checklist.</h1>
        <p class="wm-heroDescription"><strong>Short answer:</strong> a good church website gets a first-time guest to Sunday, makes giving take less than a minute from any phone, and stays current every week. Here are the {count} checks we use on every church site, in five groups. Tick them off against your own site.</p>
        <p class="wm-guideByline">By <a href="/about/">Aaron Williams</a>, Woolph Marketing · Philadelphia web designer since 2020</p>
      </header>

      <section class="wm-guideSection" aria-labelledby="g-why">
        <h2 id="g-why">Why it matters</h2>
        <p>Lifeway Research found that <strong>37%</strong> of Protestant churchgoers who switched churches relied on church websites while looking for a new one. On the giving side, Ministry Brands' 2026 church giving report found that churches offering digital wallets, recurring giving and livestream giving were <strong>nearly twice as likely</strong> to report increased giving, yet only <strong>44%</strong> of churches offer recurring giving.</p>
        <nav class="wm-guideToc" aria-label="Checklist sections">
        <ol>
{toc}
        </ol>
        </nav>
      </section>
{"".join(sections)}

      <section class="wm-guideSection" aria-labelledby="g-next">
        <h2 id="g-next">If your site misses more than a few</h2>
        <p>Most churches can fix the first two groups in a week: put service times and a Give button where people can see them, and test giving on a phone. The harder part is the third group, keeping the site current, because it depends on someone having time every week.</p>
        <p>That is what Woolph's church websites are built around: a custom site with giving built in for $1,250, then a $99 monthly Care plan where you send updates by email or text and they're made for you.</p>
        <p><a class="wm-serviceMore" href="/services/church-websites-philadelphia/">Church websites at Woolph →</a> &nbsp; <a class="wm-serviceMore" href="/guides/website-cost-philadelphia/">What a church website costs →</a></p>
      </section>

      <section class="wm-guideSection wm-svcFaq" aria-labelledby="g-faq">
        <h2 id="g-faq">Questions, answered</h2>
{faqs}
      </section>

      <section class="wm-guideSection" aria-labelledby="g-sources">
        <h2 id="g-sources">Sources</h2>
        <ul class="wm-guideSources">
{sources}
        </ul>
        <p class="wm-tableNote">Statistics as published by each source. Processing fees and nonprofit rates vary by provider; check yours for current pricing.</p>
      </section>
    </article>
""" + contact_section("Church website checklist", heading="Want us to check your church's site?") + footer())


if __name__ == "__main__":
    for i, c in enumerate(CASE_STUDIES):
        assert len(c["title"]) <= 62, (c["slug"], len(c["title"]))
        assert len(c["desc"]) <= 170, (c["slug"], len(c["desc"]))
        write(f"/work/{c['slug']}/", case_page(c, i))
    write("/work/", work_hub())
    write("/about/", about_page())
    write("/contact/", contact_page())
    write("/guides/website-cost-philadelphia/", guide_page())
    write(CHURCH_PATH, church_guide_page())
