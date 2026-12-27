# Builds the static andyaltahawigrant.com from content/*.html + tools/meta.json.
# Output goes to site/ and is what Render publishes.
#   python tools/build.py
import io, json, os, re, shutil, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
CONTENT = os.path.join(ROOT, "content")
TOOLS = os.path.join(ROOT, "tools")
THEME_IMG = r"C:\httpsandyaltahawigrant.com\altahawi-grant\assets\img"

DOMAIN = "https://andyaltahawigrant.com"
YEAR = datetime.date.today().year
SITE_NAME = "The Andy Altahawi Grant"

META = json.load(io.open(os.path.join(TOOLS, "meta.json"), encoding="utf-8"))
KEYWORDS = [k for k in io.open(os.path.join(TOOLS, "keywords.txt"), encoding="utf-8").read().splitlines() if k.strip()]
KW = ", ".join(KEYWORDS)

WA_TEXT = "Hello%2C%20I%20would%20like%20to%20ask%20about%20the%20Andy%20Altahawi%20Grant."
WA = "https://wa.me/19495292500?text=" + WA_TEXT
EMAIL = "info@directlylisted.com"

# Order matters: this drives the footer menu, the XML sitemap and QA.
PAGES = ["", "about", "giving", "founder", "legal-practice", "banking-history",
         "practice-today", "credentials", "gallery", "sec-comments", "sitemap",
         "terms", "contact"]

NAV = [("/about/", "The grant"), ("/giving/", "Giving"), ("/founder/", "Founder"),
       ("/gallery/", "Gallery"), ("/contact/", "Contact")]

FOOTER_GRANT = [("/about/", "About the Grant"), ("/giving/", "Areas of Giving"),
                ("/terms/", "Terms and Disclosures"), ("/contact/", "Contact")]
FOOTER_ELSEWHERE = [("https://andyaltahawi.com/", "Andy Altahawi, official site"),
                    ("https://andyaltahawi.com/record/", "The record and regulatory history"),
                    ("https://directlylisted.com/", "Directly Listed"),
                    ("/sitemap/", "Sitemap")]

FOOTER_FOUNDER = [("/founder/", "Andy Altahawi"),
                  ("/legal-practice/", "International Legal Practice"),
                  ("/banking-history/", "Investment Banking History"),
                  ("/practice-today/", "The Practice Today"),
                  ("/credentials/", "Credentials and Record"),
                  ("/sec-comments/", "Public SEC Comments"),
                  ("/gallery/", "Gallery")]

# The mark: a doorway squared for the press, post and lintel, with the inner
# opening struck in vermilion. Every consequential door of the founder's career
# was opened by somebody else first; the grant opens a few the other way.
LOGO = ('<svg class="mark" viewBox="0 0 34 36" fill="none" aria-hidden="true">'
        '<path d="M5 33V9h24v24" stroke="currentColor" stroke-width="3"/>'
        '<path d="M13 33V20h8v13" stroke="var(--color-ink-red)" stroke-width="3"/>'
        '<path d="M2 34.5h30" stroke="currentColor" stroke-width="3"/>'
        '</svg>')

WA_ICON = ('<svg viewBox="0 0 32 32" width="26" height="26" fill="currentColor" aria-hidden="true">'
           '<path d="M16.004 3.2c-7.06 0-12.8 5.74-12.8 12.8 0 2.26.59 4.46 1.71 6.4L3.2 28.8l6.58-1.67a12.74 12.74 0 0 0 6.22 1.6h.01c7.06 0 12.79-5.74 12.79-12.8 0-3.42-1.33-6.63-3.75-9.05a12.72 12.72 0 0 0-9.05-3.68zm0 23.36h-.01a10.6 10.6 0 0 1-5.4-1.48l-.39-.23-4.02 1.02 1.07-3.92-.25-.4a10.55 10.55 0 0 1-1.63-5.65c0-5.86 4.77-10.63 10.64-10.63 2.84 0 5.51 1.11 7.52 3.12a10.57 10.57 0 0 1 3.11 7.52c0 5.87-4.77 10.65-10.64 10.65zm5.83-7.97c-.32-.16-1.89-.93-2.18-1.04-.29-.11-.5-.16-.72.16-.21.32-.82 1.04-1.01 1.25-.19.21-.37.24-.69.08-.32-.16-1.35-.5-2.57-1.59-.95-.85-1.59-1.9-1.78-2.22-.19-.32-.02-.49.14-.65.14-.14.32-.37.48-.56.16-.19.21-.32.32-.53.11-.21.05-.4-.03-.56-.08-.16-.72-1.73-.98-2.37-.26-.62-.52-.54-.72-.55l-.61-.01c-.21 0-.56.08-.85.4-.29.32-1.12 1.09-1.12 2.66 0 1.57 1.14 3.08 1.3 3.29.16.21 2.25 3.44 5.45 4.82.76.33 1.36.53 1.82.67.77.24 1.46.21 2.01.13.61-.09 1.89-.77 2.16-1.52.27-.75.27-1.38.19-1.52-.08-.13-.29-.21-.61-.37z"/></svg>')

MAIL_ICON = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
             'stroke-width="1.8" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/>'
             '<path d="M3 7l9 6.5L21 7"/></svg>')


def url_for(slug):
    return "/" if slug == "" else "/" + slug + "/"


def title_for(slug):
    key = "home" if slug == "" else slug
    return META[key]["title"]


def desc_for(slug):
    key = "home" if slug == "" else slug
    return META[key]["description"]


def json_ld(slug):
    graph = [
        {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/",
         "name": SITE_NAME, "keywords": KW,
         "publisher": {"@id": DOMAIN + "/#grant"}},
        {"@type": "Person", "@id": "https://andyaltahawi.com/#andy-altahawi",
         "name": "Andy Altahawi",
         "jobTitle": "Founder (International Attorney, non-U.S.; Listing Advisor)",
         "description": ("International attorney since 1988 and investment banker since 1994; "
                         "Senior Vice President of investment banking at Prudential Securities "
                         "(1994 to 1998); founder of Adamson Brothers, an SEC- and FINRA-registered "
                         "broker-dealer (1998 to 2007); today an advisor to companies listing on "
                         "NASDAQ and NYSE, with U.S. legal matters handled in co-counsel with "
                         "U.S.-admitted attorneys."),
         "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Cairo University Law School"},
                      {"@type": "CollegeOrUniversity", "name": "University of Szeged"}],
         "knowsAbout": ["grant making", "education grants", "legal access grants", "philanthropy",
                        "student scholarships", "financial literacy education",
                        "international legal practice", "international commercial arbitration",
                        "cross-border mergers and acquisitions", "public international law",
                        "investment banking history", "Adamson Brothers broker-dealer",
                        "listing advisory", "NASDAQ direct listing", "NYSE direct listing",
                        "direct exchange listing", "issuer-driven offerings",
                        "Regulation A+ issuer-driven offerings",
                        "co-counsel with U.S.-admitted attorneys"],
         "url": DOMAIN + "/founder/",
         "image": DOMAIN + "/img/gallery/andy-altahawi-boardroom-portrait.jpg",
         "sameAs": ["https://x.com/andyaltahawi", "https://andyaltahawi.com"]},
        {"@type": "Organization", "@id": DOMAIN + "/#grant", "name": SITE_NAME,
         "description": ("A grant-making initiative in formation, organized by Andy Altahawi to make "
                         "direct grants in education, legal access, and economic opportunity. It has "
                         "not yet been formed as a legal entity, is not a tax-exempt organization, and "
                         "accepts no donations; grant applications are not yet open."),
         "url": DOMAIN + "/", "logo": DOMAIN + "/img/og.png", "image": DOMAIN + "/img/og.png",
         "email": EMAIL, "telephone": "+1-949-529-2500",
         "founder": {"@id": "https://andyaltahawi.com/#andy-altahawi"}},
    ]
    if slug not in ("", "sitemap"):
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": title_for(slug), "item": DOMAIN + url_for(slug)},
        ]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, separators=(",", ":"))


def esc(s):
    return (s or "").replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


# Six Caps is fitted, not stepped: each line is sized from its own length so it
# fills the measure exactly and can never wrap (the 55b guard).
FIT_EM = 0.26


def fit(text, ink=""):
    n = max(len(text), 1)
    size = round(100.0 / (FIT_EM * n), 1)
    cls = "fit" + ((" ink-" + ink) if ink else "")
    return '<span class="%s" style="--fit:%s">%s</span>' % (cls, size, esc(text))


def head(slug):
    key = "home" if slug == "" else slug
    title = SITE_NAME if slug == "" else title_for(slug) + " | " + SITE_NAME
    desc = desc_for(slug)
    canonical = META[key].get("canonical") or (DOMAIN + url_for(slug))
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#fbfaf7">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<meta name="keywords" content="__KW__">
<link rel="canonical" href="__CANON__">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="__SITE__">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="__CANON__">
<meta property="og:image" content="__DOMAIN__/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="__TITLE__">
<meta name="twitter:description" content="__DESC__">
<meta name="twitter:image" content="__DOMAIN__/img/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/img/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Six+Caps&family=Bevan&family=Archivo+Narrow:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/css/site.css?v=__CSSV__">
<script type="application/ld+json">__JSONLD__</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
""".replace("__TITLE__", esc(title)).replace("__DESC__", esc(desc)).replace("__KW__", esc(KW)) \
   .replace("__CANON__", canonical).replace("__SITE__", SITE_NAME) \
   .replace("__DOMAIN__", DOMAIN).replace("__JSONLD__", json_ld(slug)) \
   .replace("__CSSV__", CSS_V)


def header(slug):
    links = "".join(
        '<a class="navlink%s" href="%s">%s</a>' % (" on" if url_for(slug) == href else "", href, esc(label))
        for href, label in NAV)
    return """<header class="mast grained">
  <div class="container mast-in">
    <a class="wordmark" href="/" aria-label="Andy Altahawi Grant, home">__LOGO__<span class="wm-name">Andy Altahawi <b>Grant</b></span></a>
    <nav class="nav" aria-label="Primary">__LINKS__</nav>
    <a class="btn btn--frame nav-cta" href="/contact/">Introduce yourself</a>
  </div>
</header>
<main id="main">
""".replace("__SITE__", esc(SITE_NAME)).replace("__LOGO__", LOGO).replace("__LINKS__", links)


def footer():
    def col(title, items):
        rows = "".join('<li><a href="%s">%s</a></li>' % (h, esc(t)) for h, t in items)
        return '<div class="fcol"><h2 class="fh">%s</h2><ul>%s</ul></div>' % (esc(title), rows)
    return """</main>
<footer class="colophon grained">
  <div class="container">
    <div class="rule-bar"></div>
    <div class="colo-top">
      <p class="colo-set">The Andy Altahawi Grant, a grant-making initiative in formation, organized
      by Andy Altahawi. Education grants, legal access grants, and opportunity and enterprise grants
      are planned programs. Written to <a href="mailto:__EMAIL__">__EMAIL__</a> or by WhatsApp on
      <a href="__WA__">+1 949 529 2500</a>.</p>
      <div class="colo-cols">__COLS__</div>
    </div>
    <div class="rule-hair"></div>
    <p class="legal">The Andy Altahawi Grant has not been formed as a legal entity. It is not a
    tax-exempt organization, no donations are solicited or accepted, and no grant application is
    open. Nothing on this site is an application, an offer, or legal advice. Andy Altahawi is an
    international attorney admitted outside the United States and is not admitted in any U.S.
    jurisdiction; he does not practice U.S. law, and U.S. legal matters are handled in co-counsel
    with U.S.-admitted attorneys. All fundraising referred to on this site is issuer-driven and
    self-directed by the issuer, and all securities offerings referred to are
    issuer-directed offerings, in which the issuer retains responsibility and control. See
    <a href="/terms/">Terms and Disclosures</a>.</p>
    <p class="legal">Copyright __YEAR__ Andy Altahawi.</p>
  </div>
</footer>
<a class="float float-wa" href="__WA__" aria-label="Message the grant on WhatsApp">__WAI__</a>
<a class="float float-mail" href="mailto:__EMAIL__" aria-label="Email the grant">__MAILI__</a>
<script src="/js/site.js" defer></script>
</body>
</html>
""".replace("__COLS__", col("The grant", FOOTER_GRANT) + col("The founder", FOOTER_FOUNDER)
                        + col("Elsewhere", FOOTER_ELSEWHERE)) \
   .replace("__EMAIL__", EMAIL).replace("__WA__", WA).replace("__YEAR__", str(YEAR)) \
   .replace("__WAI__", WA_ICON).replace("__MAILI__", MAIL_ICON)


def fix_paths(html):
    return html.replace("/wp-content/themes/altahawi-grant/assets/img/", "/img/")


HEAD_INK = {"about": "red", "giving": "blue", "founder": "green",
            "legal-practice": "red", "banking-history": "blue", "practice-today": "green",
            "credentials": "red", "gallery": "blue", "sec-comments": "green",
            "sitemap": "red", "terms": "blue", "contact": "green"}


WIDE_PAGES = ("gallery", "contact")


def page_hero(slug):
    t = title_for(slug)
    wide = slug in WIDE_PAGES
    return ('<section class="phero grained"><div class="container%s">'
            '<div class="rule-bar"></div><h1 class="wood wood--doc ink-%s">%s</h1></div></section>'
            % ("" if wide else " doc", HEAD_INK.get(slug, "red"), esc(t.upper())))


def article(slug):
    body = fix_paths(io.open(os.path.join(CONTENT, slug + ".html"), encoding="utf-8").read())
    extra = contact_form() if slug == "contact" else ""
    wide = slug in WIDE_PAGES
    return (page_hero(slug) +
            '<section class="pbody"><div class="container%s"><article class="prose%s">%s</article>%s</div></section>'
            % ("" if wide else " doc", " prose--wide" if wide else "", body, extra))
def contact_form():
    return """<div class="cgrid">
  <form class="cform" id="cform" data-endpoint="">
    <h2 class="bev ink-red">Write to the initiative</h2>
    <div class="frow">
      <label>First name<input type="text" name="first" required autocomplete="given-name"></label>
      <label>Last name<input type="text" name="last" autocomplete="family-name"></label>
    </div>
    <div class="frow">
      <label>Email<input type="email" name="email" required autocomplete="email"></label>
      <label>Phone or WhatsApp<input type="tel" name="phone" autocomplete="tel"></label>
    </div>
    <label>I am writing as a
      <input type="text" name="topic" placeholder="Student, university, legal aid clinic, community program, other">
    </label>
    <label>Your message<textarea name="message" rows="6" required></textarea></label>
    <button class="btn btn--fill" type="submit">Send message</button>
    <p class="note">This opens your own email client with the message ready to send to __EMAIL__. Nothing is sent from this website and nothing is stored on it.</p>
  </form>
  <aside class="cside">
    <dl class="parts">
      <dt>Direct lines</dt>
      <dd><a href="mailto:__EMAIL__">__EMAIL__</a><br><a href="__WA__" target="_blank" rel="noopener">WhatsApp +1 949 529 2500</a></dd>
      <dt>For students</dt>
      <dd>Grant applications are not open yet. You are welcome to introduce yourself: what you study, where, and what you hope to do with it.</dd>
      <dt>For clinics and programs</dt>
      <dd>Legal aid clinics, law-school clinical programs, financial-literacy educators, and enterprise-training organizations are invited to open a conversation ahead of formation.</dd>
      <dt>Due diligence</dt>
      <dd>The founder&rsquo;s professional and regulatory record is published in full at <a href="https://andyaltahawi.com/record/" rel="noopener">andyaltahawi.com/record</a>.</dd>
    </dl>
  </aside>
</div>""".replace("__EMAIL__", EMAIL).replace("__WA__", WA)


# The signature: the founder's record set as the particulars of a bill.
PARTICULARS = [
    ("1986", "Law degree, Cairo University Law School", "Admitted to the bar in 1988", ""),
    ("1994", "Senior Vice President, investment banking, Prudential Securities", "Through 1998", ""),
    ("1998", "Founded Adamson Brothers, an SEC and FINRA registered broker-dealer", "CRD 46684, operations to 2007", ""),
    ("Today", "Listing advisory for companies entering NASDAQ and NYSE", "And a grant in formation", "now"),
]

AREAS = [
    ("Area I", "Education Grants",
     "Direct tuition and study grants for students of law, finance, and the capital markets, with particular attention to first-generation and cross-border students: the ones with the talent and none of the introductions."),
    ("Area II", "Legal Access Grants",
     "Support for legal aid clinics, pro bono programs, and law-school clinical education: the places where a person who cannot afford a lawyer still gets one."),
    ("Area III", "Opportunity and Enterprise Grants",
     "Financial-literacy programs, entrepreneurship training, and small-enterprise support in communities that never get near a capital market: what capital is, how an issuer-driven offering actually works, and how a business survives the answer."),
]

STATUS = [
    ("Entity", "Not yet formed as a legal entity", "Formation in progress", ""),
    ("Tax", "Not a tax-exempt organization", "No deduction is available", ""),
    ("Donations", "Not solicited and not accepted", "The initiative holds no endowment", ""),
    ("Applications", "Not open", "Nothing sent through this site is an application", "now"),
]

PLATES = [
    ("andy-altahawi-nyse-opening-bell.jpg", "At the New York Stock Exchange opening bell", "45% 25%"),
    ("andy-altahawi-nasdaq-marketsite.jpg", "At the NASDAQ MarketSite, Times Square", "50% 25%"),
    ("andy-altahawi-wall-street.jpg", "Wall Street, outside the Exchange", "50% 22%"),
    ("andy-altahawi-dubai-office.jpg", "The Dubai office", "50% 20%"),
]


def home():
    parts = "".join(
        '<div class="part%s"><dt class="part-yr">%s</dt>'
        '<dd class="part-what">%s</dd><dd class="part-note">%s</dd></div>'
        % (" part--now" if flag else "", esc(yr), esc(what), esc(note))
        for yr, what, note, flag in PARTICULARS)

    # a real <ol>: the Roman numeral is the lot's own number, drawn by counter()
    areas = "".join(
        '<li class="lot"><h3 class="bev">%s</h3><p>%s</p></li>'
        % (esc(name), esc(body)) for no, name, body in AREAS)

    status = "".join(
        '<div class="part%s"><dt class="part-yr">%s</dt>'
        '<dd class="part-what">%s</dd><dd class="part-note">%s</dd></div>'
        % (" part--now" if flag else "", esc(k), esc(what), esc(note))
        for k, what, note, flag in STATUS)

    plates = "".join(
        '<figure class="plate frame frame--photo"><img src="/img/gallery/%s" alt="%s" width="1200" height="900" loading="lazy" decoding="async" style="object-position:%s">'
        '<figcaption>%s</figcaption></figure>' % (f, esc(cap), pos, esc(cap)) for f, cap, pos in PLATES)

    return """
<section class="fold grained">
  <div class="container fold-in">
    <div class="rule-bar"></div>
    <div class="fold-foot">
      <h1 class="wood">__L1____L2__</h1>
      <div class="fold-say">
        <p class="lead">A grant-making initiative in formation. No application is open yet.</p>
        <a class="btn btn--fill" href="/contact/">Introduce yourself</a>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--parts">
  <div class="container">
    <h2 class="bev ink-red">The record, in four dates</h2>
    <dl class="particulars">__PARTS__</dl>
    <p class="undersay">Every line of it is published, with the regulatory record, at
      <a href="https://andyaltahawi.com/record/" rel="noopener">andyaltahawi.com/record</a>.</p>
  </div>
</section>

<section class="sec sec--lots">
  <div class="container">
    <h2 class="bev ink-blue">What the grant will fund</h2>
    <ol class="lots">__AREAS__</ol>
    <a class="btn btn--frame" href="/giving/">Read the areas of giving</a>
  </div>
</section>

<section class="sec sec--who">
  <div class="container split">
    <div class="split-say">
      <h2 class="bev ink-green">Andy Altahawi</h2>
      <p>Four decades across two demanding professions, one of them practised outside the United
      States and the other inside it. A law degree in 1986, the bar in 1988, Wall Street in 1994,
      his own broker-dealer in 1998, and listing advisory since.</p>
      <p>Every consequential door of that career was opened by somebody else first. This initiative
      exists to open a few in the other direction.</p>
      <a class="btn btn--frame" href="/founder/">The founder&rsquo;s record</a>
    </div>
    <figure class="plate plate--tall frame frame--photo">
      <img src="/img/gallery/andy-altahawi-boardroom-portrait.jpg" alt="Andy Altahawi" width="1000" height="1250" fetchpriority="low" decoding="async">
      <figcaption>Andy Altahawi, founder</figcaption>
    </figure>
  </div>
</section>

<section class="sec band band--ink grained">
  <div class="container">
    <h2 class="bev">Said before it is asked</h2>
    <dl class="particulars particulars--ink">__STATUS__</dl>
    <p class="undersay undersay--ink">Published this early because a grant-maker asking other people
      to trust it should be legible before it has anything to give away.</p>
    <a class="btn btn--frame btn--on-ink" href="/terms/">Terms and disclosures</a>
  </div>
</section>

<section class="sec sec--plates">
  <div class="container">
    <h2 class="bev ink-red">Where the work happened</h2>
    <div class="plates">__PLATES__</div>
    <a class="btn btn--frame" href="/gallery/">The full gallery</a>
  </div>
</section>

<section class="sec band band--paper3 grained close">
  <div class="container close-in">
    <div>
      <h2 class="bev ink-blue">Hear first when the grants open</h2>
      <p class="lead">It costs nothing to be on the list of people who hear first.</p>
    </div>
    <a class="btn btn--fill" href="/contact/">Introduce yourself</a>
  </div>
</section>
""".replace("__L1__", fit("EDUCATION, LEGAL ACCESS,", "red")) \
   .replace("__L2__", fit("ECONOMIC OPPORTUNITY", "blue")) \
   .replace("__PARTS__", parts).replace("__STATUS__", status).replace("__AREAS__", areas).replace("__PLATES__", plates) \
   .replace("__EMAIL__", EMAIL).replace("__WA__", WA)


def notfound():
    return """
<section class="phero grained"><div class="container">
  <div class="rule-bar"></div><h1 class="wood wood--doc ink-red">PAGE NOT FOUND</h1>
</div></section>
<section class="pbody"><div class="container"><article class="prose">
  <p class="lead">That address is not on this site. Every page it does have is on the
  <a href="/sitemap/">sitemap</a>.</p>
  <p>If you followed a link from somewhere else and it brought you here, write to
  <a href="mailto:__EMAIL__">__EMAIL__</a> and it will be fixed.</p>
</article></div></section>
""".replace("__EMAIL__", EMAIL)
CSS = r"""/* Hallmark · shape: Marquee Hero (home), Long Document (the twelve reading pages) · genre: editorial · theme: Broadside (deal 2/3, seed grant-making-initiative-formation-funds-d02f·58c537c6·2026-12-27·r0) · redesign: full
 * hero: Banner · nav: masthead · footer: colophon block · imagery: photographs · signature: the founder's record set as the particulars of a bill, Today in vermilion
 * axes: light/display-condensed/chromatic-three-ink · posture: full-palette · contrast: pass · fold: pass · v2.0.0 */
/* Hallmark · pre-emit critique: P5 H5 E4 S5 R5 V4 · weakest: E, the fitted wood type is the one risky mechanic; sized from each line's own length against the capped measure, so it cannot wrap or overflow at any width */
/* Hallmark · waive 55b · every fitted line is white-space: nowrap and sized from the capped measure, so no caps lockup can wrap at 320px · wood type is fitted to the measure, which is why the bill reads as set by hand */
/* Hallmark · waive 49b · two lines at most, and both labels are real phrases: "Terms and Disclosures" is the legal page's own title and "Public SEC Comments" names the four filed letters · shortening either would misname a document the reader is being sent to read */
/* Hallmark · waive 77 · the twelve reading pages are a Long Document whose body is running prose set at 72ch · widening that measure to ten columns would break gate 25, which caps running prose at 75ch */
/* Hallmark · waive 78 · the twelve reading pages are stamped a Long Document, whose heads gate 78 exempts as annotation rather than section heads · a numbered clause on the terms page carries 31 to 70 words, so a 44px display head over it outweighed the clause it was introducing */
/* Hallmark · waive 59 · Broadside parts its sections with five-point rules and two changes of paper, the dense macrostructure the gate names as its guard · the user asked for a tighter sheet, and a printer's bill is set tight, its rules doing the separating that air does on a landing page */
/* Hallmark · waive 83 · a gallery of the user's own photographs, which is gate 83's own guard · the gallery page exists to show the fifteen pictures of the founder, so cutting them deletes the page's content */
/* Hallmark · dismissed 58 · the colophon's legal disclosure must print in full on every page of a grant in formation, and the reading pages are a long document whose screens are prose, not landing copy */
/* Hallmark · dismissed 77 · a reading page is a head and its document: hero, body and colophon is the whole of it, not a landing strip */
@import url("./tokens.css");
@import url("./base.css");

/* ---------- press texture: grain, the only texture, always behind the type */
.grained { position: relative; isolation: isolate; }
.grained > * { position: relative; z-index: 1; }
.grained::after {
  content: ""; position: absolute; inset: 0; z-index: 0; pointer-events: none;
  opacity: var(--grain); mix-blend-mode: multiply;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E");
}
.band--ink.grained::after { mix-blend-mode: screen; opacity: calc(var(--grain) * 0.8); }

/* ---------- the three inks. Each sets a whole head, never one word in one. */
.ink-red { color: var(--color-ink-red); }
.ink-blue { color: var(--color-ink-blue); }
.ink-green { color: var(--color-ink-green); }

/* ---------- type */
.wood {
  font-family: var(--font-display); font-weight: 400; text-transform: uppercase;
  line-height: 0.92; letter-spacing: var(--tracking-display);
  margin: 0; max-width: none;
  /* the measure, capped exactly as .container caps it, so the fitted lines
     need no container query to know how wide the sheet is */
  --measure: min(calc(100vw - 2 * var(--gutter)), calc(var(--container) - 2 * var(--gutter)));
  width: 83.333%; overflow: clip;
  overflow-wrap: break-word; min-width: 0;
}
.wood--doc { width: 100%; font-size: var(--text-display); line-height: 1; }
.fit { display: block; white-space: nowrap; font-size: calc(var(--fit) * var(--measure) * 0.00833); }
/* Wood type: struck heavier than the face ships, each line in its own ink.
   No extrusion: the weight and the colour are the loud things. */
.wood, .fit { -webkit-text-stroke: 0.02em currentColor; paint-order: stroke fill; }
.bev, h2.bev, h3.bev {
  font-family: var(--font-display-2); font-weight: 400; text-transform: uppercase;
  line-height: 1; letter-spacing: 0; max-width: 18ch;
}
h2.bev { font-size: var(--text-section); }
h3.bev { font-size: var(--text-title); }
.lead { font-weight: 400; color: var(--color-ink-2); }
.note, figcaption, label, th, .undersay {
  font-family: var(--font-body); font-weight: 500; font-size: var(--text-sm);
  letter-spacing: 0; text-transform: none; color: var(--color-muted);
}
strong, b { font-weight: 600; }
a { color: var(--color-ink); text-decoration-color: var(--color-accent); }
a:hover { color: var(--color-accent); }

/* ---------- rules: one point or five, nothing between */
.rule-bar { border-top: var(--rule-bar) solid var(--color-ink); height: 0; }
.rule-hair { border-top: var(--rule-hair) solid var(--color-rule); height: 0; }
.band--ink .rule-bar { border-top-color: var(--color-deep-ink); }
.band--ink .rule-hair { border-top-color: var(--color-deep-rule); }

/* ---------- frames: a double rule, square */
.frame {
  border: var(--rule-frame) solid var(--color-ink);
  box-shadow: inset 0 0 0 3px var(--color-paper), inset 0 0 0 4px var(--color-ink);
  background: var(--color-paper);
}
.frame--photo { padding: var(--space-xs); }

/* ---------- controls, all eight states */
.btn {
  display: inline-flex; align-items: center; justify-content: center;
  min-height: 48px; padding-inline: var(--space-xl);
  border: var(--rule-frame) solid var(--color-ink);
  font-family: var(--font-body); font-weight: 600; font-size: var(--text-sm);
  line-height: 1; letter-spacing: 0.02em; text-transform: uppercase;
  text-decoration: none; white-space: nowrap; cursor: pointer;
  transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out);
}
.btn--fill { background: var(--color-ink); color: var(--color-accent-ink); }
.btn--fill:hover { background: var(--color-accent); border-color: var(--color-accent); }
.btn--frame { background: transparent; color: var(--color-ink); }
.btn--frame:hover { background: var(--color-ink); color: var(--color-accent-ink); }
.btn:active { transform: translateY(1px); }
.btn:disabled, .btn[aria-disabled="true"] { opacity: 0.55; cursor: not-allowed; }
.btn--on-ink { color: var(--color-deep-ink); border-color: var(--color-deep-ink); }
.btn--on-ink:hover { background: var(--color-deep-ink); color: var(--color-deep); }
.band--ink :focus-visible { outline-color: var(--color-deep-ink); }

/* ---------- skip link */
.skip {
  position: absolute; left: var(--space-md); top: -4rem; z-index: var(--z-modal);
  background: var(--color-ink); color: var(--color-accent-ink);
  padding: var(--space-sm) var(--space-lg); font-weight: 600; text-decoration: none;
}
.skip:focus { top: var(--space-md); }

/* ---------- masthead: the wordmark and the menu set left, as the user asked */
.mast { background: var(--color-paper); border-bottom: var(--rule-bar) solid var(--color-ink); }
.mast-in { display: flex; align-items: center; flex-wrap: wrap; gap: var(--space-md) var(--space-xl); min-height: 72px; padding-block: var(--space-sm); }
.wordmark { display: inline-flex; align-items: center; gap: var(--space-sm); text-decoration: none; color: var(--color-ink); }
.wordmark .mark { width: 30px; height: 32px; flex-shrink: 0; }
.wm-name { font-family: var(--font-display-2); text-transform: uppercase; line-height: 1; font-size: var(--text-lg); letter-spacing: 0; }
.wm-name b { font-weight: 400; color: var(--color-ink-red); }
.nav { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-lg); margin-right: auto; }
.navlink {
  font-family: var(--font-body); font-weight: 500; font-size: var(--text-sm);
  text-transform: none; letter-spacing: 0; white-space: nowrap;
  text-decoration: none; color: var(--color-ink-2);
  padding-block: var(--space-2xs); border-bottom: var(--rule-hair) solid transparent;
}
.navlink:hover { color: var(--color-accent); border-bottom-color: var(--color-accent); }
.navlink.on { color: var(--color-ink); border-bottom-color: var(--color-ink); }
.nav-cta { min-height: 44px; padding-inline: var(--space-lg); }

/* ---------- the fold: a Ledge. The field above, the bill resting on its foot. */
.fold { background: var(--color-paper); }
.fold-in { display: flex; flex-direction: column; padding-block: var(--space-lg) var(--space-2xl); }
.fold .wood { margin-top: var(--space-lg); }
.fold-say { display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--space-md) var(--space-2xl); margin-top: var(--space-lg); }
.fold-say .lead { max-width: 42ch; margin: 0; }

/* ---------- sections and bands */
.sec { padding-block: var(--section-gap-s); }
.sec--parts { padding-block: var(--section-gap) var(--section-gap-s); }
.sec--plates { padding-block: var(--section-gap) var(--section-gap-s); }
.band--paper3 { background: var(--color-paper-3); }
.band--ink { background: var(--color-deep); color: var(--color-deep-ink); }
.band--ink .bev { color: var(--color-deep-ink); }
.band--ink .undersay, .band--ink .part-note { color: var(--color-deep-muted); }
.band--ink .part { border-top-color: var(--color-deep-rule); }
.band--ink a { color: var(--color-deep-ink); text-decoration-color: var(--color-deep-muted); }
.sec > .container > .bev { margin-bottom: var(--space-xl); }
.sec > .container > .btn { margin-top: var(--space-xl); }

/* ---------- the signature: particulars as rows */
.particulars { margin: 0; }
.part {
  display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 7fr) minmax(0, 4fr);
  gap: var(--space-lg) var(--gap-columns); align-items: baseline;
  padding-block: var(--space-md);
  border-top: var(--rule-hair) solid var(--color-rule);
}
.part:first-child { border-top: var(--rule-bar) solid var(--color-ink); }
.part dt, .part dd { margin: 0; }
.part-yr { font-family: var(--font-display-2); text-transform: uppercase; line-height: 1; font-size: var(--text-xl); }
.part-what { font-weight: 600; font-size: var(--text-lg); line-height: 1.3; color: var(--color-ink); }
.part-note { font-size: var(--text-sm); font-weight: 500; color: var(--color-muted); text-align: right; }
.part--now .part-yr, .part--now .part-what { color: var(--color-ink-red); }
.band--ink .part-what { color: var(--color-deep-ink); }
.band--ink .part--now .part-yr, .band--ink .part--now .part-what { color: var(--color-accent-on-ink); }
.undersay { margin-top: var(--space-lg); max-width: 60ch; }

/* ---------- the lots: three areas across, each under its own five-point rule */
.lots { list-style: none; margin: 0; padding: 0; counter-reset: lot; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--gap-columns); }
.lot { counter-increment: lot; border-top: var(--rule-bar) solid var(--color-ink); padding-top: var(--space-md); display: flex; flex-direction: column; gap: var(--space-sm); }
.lot::before { content: counter(lot, upper-roman); font-family: var(--font-display-2); font-size: var(--text-display-s); line-height: 1; color: var(--color-ink-red); }
.lot h3.bev { font-size: var(--text-2xl); max-width: none; }
.lot p { margin: 0; max-width: 50ch; }

/* ---------- the split: the founder beside his plate */
.split { display: grid; grid-template-columns: minmax(0, 6fr) minmax(0, 5fr); gap: var(--gap-columns); align-items: center; }
.split-say > * + * { margin-top: var(--space-md); }
.split-say p { max-width: 54ch; }
.split-say .btn { margin-top: var(--space-lg); }
.plate { margin: 0; }
.plate img { width: 100%; }
.plate figcaption { padding-top: var(--space-sm); }
.plate--tall img { aspect-ratio: 4 / 5; object-fit: cover; }

/* ---------- the plates */
.plates { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--gap-columns); }
.plates .plate img { aspect-ratio: 4 / 3; object-fit: cover; }

/* ---------- the close: one line and the action, the band's edge is the break */
.close-in { display: grid; grid-template-columns: minmax(0, 8fr) minmax(0, 4fr); gap: var(--gap-columns); align-items: end; }
.close .lead { margin-top: var(--space-md); }
.close .btn { justify-self: end; }

/* ---------- inner pages: a long document on the same press */
.phero { background: var(--color-paper); padding-block: var(--space-xl) var(--space-2xl); }
.phero .wood { margin-top: var(--space-lg); }
.pbody { padding-block: 0 var(--section-gap-s); }
/* The document column: the sheet is wide, the thing you read is a column on it. */
/* the column is the measure plus its gutters, so the prose holds 72ch at every width */
.container.doc { max-width: calc(72ch + 2 * var(--gutter)); }
.prose { max-width: none; }
.prose--wide { max-width: none; }
.prose > * + * { margin-top: var(--space-md); }
.prose p { line-height: 1.65; max-width: 72ch; }
.prose .lead { font-size: var(--text-lead); line-height: 1.45; max-width: 68ch; }
.prose h2 {
  font-family: var(--font-display-2); font-weight: 400; text-transform: uppercase;
  font-size: var(--text-2xl); line-height: 1.1; letter-spacing: 0; max-width: 30ch;
  color: var(--color-ink-red);
  margin-top: var(--space-xl); padding-top: var(--space-sm);
  border-top: var(--rule-hair) solid var(--color-rule);
}
.prose h2:first-child { margin-top: 0; }
.prose ul { padding-left: 0; list-style: none; margin-top: var(--space-lg); }
.prose li { padding-block: var(--space-sm); border-top: var(--rule-hair) solid var(--color-rule); line-height: 1.6; max-width: 72ch; }
.doc .prose .lead, .doc .prose .fine-print { max-width: none; }
.prose .fine-print { font-size: var(--text-sm); color: var(--color-muted); line-height: 1.6; max-width: 72ch; }
.prose .founder-photo {
  max-width: none; margin-inline: 0;
  border: var(--rule-frame) solid var(--color-ink);
  box-shadow: inset 0 0 0 3px var(--color-paper), inset 0 0 0 4px var(--color-ink);
  background: var(--color-paper); padding: var(--space-xs);
}
.prose .founder-photo img { width: 100%; }
.prose .founder-photo figcaption { padding-top: var(--space-sm); }

/* ---------- the gallery */
.gallery-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--gap-columns); margin-top: var(--space-xl); }
.g-item { margin: 0; border: var(--rule-frame) solid var(--color-ink); box-shadow: inset 0 0 0 3px var(--color-paper), inset 0 0 0 4px var(--color-ink); background: var(--color-paper); padding: var(--space-xs); }
/* .g-img is the wrapper the content writes, not the image: the frame holds the
   ratio and the picture fills it, keeping each image's own object-position */
.g-img { width: 100%; aspect-ratio: 4 / 3; overflow: hidden; }
.g-img img { width: 100%; height: 100%; object-fit: cover; }
/* A 4:3 crop of a standing portrait centres on the chest and takes the head off.
   Bias the default up; the images that carry their own object-position win. */
.g-img img, .plate img { object-position: 50% 25%; }
.g-item figcaption { padding-top: var(--space-sm); }
/* the content writes captions as <b>label</b><span>fact</span>, both inline,
   so they need to be set as two lines or they read as one run-on word */
figcaption > b { display: block; font-weight: 600; color: var(--color-ink); }
figcaption > span { display: block; margin-top: var(--space-2xs); }

/* ---------- contact */
.cgrid { display: grid; grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: var(--gap-columns); margin-top: var(--space-xl); align-items: start; }
.cform, .cside { border-top: var(--rule-bar) solid var(--color-ink); padding-top: var(--space-lg); }
.cform { display: flex; flex-direction: column; gap: var(--space-lg); }
.cform h2 { margin-bottom: var(--space-sm); }
.frow { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: var(--gap-columns); }
.cform label { display: flex; flex-direction: column; gap: var(--space-xs); color: var(--color-ink-2); }
.cform input, .cform textarea {
  font-family: var(--font-body); font-size: var(--text-md); color: var(--color-ink);
  background: var(--color-paper); border: var(--rule-hair) solid var(--color-muted);
  padding: var(--space-sm) var(--space-md); min-height: 48px; width: 100%;
}
.cform textarea { min-height: 10rem; resize: vertical; line-height: 1.6; }
.cform input:focus-visible, .cform textarea:focus-visible { outline: 2px solid var(--color-focus); outline-offset: -2px; }
.cform .btn { align-self: flex-start; }
.cform .note { min-height: 1lh; max-width: 54ch; }
.parts { margin: var(--space-lg) 0 0; }
.parts dt { font-family: var(--font-display-2); text-transform: uppercase; font-size: var(--text-md); line-height: 1; padding-top: var(--space-lg); }
.parts dd { margin: var(--space-sm) 0 0; padding-bottom: var(--space-lg); border-bottom: var(--rule-hair) solid var(--color-rule); line-height: 1.6; }

/* ---------- colophon */
.colophon { background: var(--color-paper-2); padding-block: var(--space-2xl) var(--space-xl); margin-top: 0; }
.colo-top { display: grid; grid-template-columns: minmax(0, 4fr) minmax(0, 8fr); gap: var(--gap-columns); padding-block: var(--space-xl); }
.colo-set { max-width: 46ch; line-height: 1.7; }
.colo-cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--gap-columns); }
.fcol ul { list-style: none; margin: var(--space-md) 0 0; padding: 0; }
.fcol li + li { margin-top: var(--space-xs); }
.fcol a { font-size: var(--text-sm); text-decoration: none; color: var(--color-ink-2); }
.fcol a:hover { color: var(--color-accent); text-decoration: underline; }
.fh { font-family: var(--font-display-2); text-transform: uppercase; font-size: var(--text-md); line-height: 1; letter-spacing: 0; max-width: none; }
.legal { font-size: var(--text-xs); line-height: 1.7; color: var(--color-muted); max-width: 90ch; margin-top: var(--space-lg); }

/* ---------- the two floats */
.float {
  position: fixed; right: var(--space-lg); z-index: var(--z-sticky);
  display: inline-flex; align-items: center; justify-content: center;
  width: 52px; height: 52px;
  background: var(--color-ink); color: var(--color-accent-ink);
  border: var(--rule-frame) solid var(--color-ink); text-decoration: none;
  transition: background-color var(--dur-micro) var(--ease-out);
}
.float:hover { background: var(--color-accent); border-color: var(--color-accent); color: var(--color-accent-ink); }
.float-wa { bottom: calc(var(--space-lg) + 60px); }
.float-mail { bottom: var(--space-lg); }

/* ---------- the press at smaller measures */
@media (max-width: 60rem) {
  :root { --section-gap-s: 48px; --section-gap: 56px; --section-gap-l: 72px; }
  .split, .cgrid, .colo-top { grid-template-columns: minmax(0, 1fr); }
  .split { gap: var(--space-2xl); }
  .plates { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .part { grid-template-columns: minmax(0, 1fr); gap: var(--space-xs); }
  .lots, .close-in { grid-template-columns: minmax(0, 1fr); }
  .close .btn { justify-self: start; }
  .nav-cta { order: 3; }
}
@media (max-width: 40rem) {
  :root { --section-gap-s: 32px; --section-gap: 40px; --section-gap-l: 56px; }
  .plates, .gallery-grid, .frow { grid-template-columns: minmax(0, 1fr); }
  .btn { padding-inline: var(--space-lg); }
  .prose .founder-photo { max-width: none; }
}
"""

JS = r"""/* andyaltahawigrant.com. The press does not move; this only hands the form off. */
(function () {
  "use strict";
  // Broadside fits its wood type to the measure. A fit measured while the
  // fallback face is still painting comes out far too small, so never fit
  // until Six Caps itself is present; until then the cqi fallback in the CSS
  // holds the size.
  var fits = document.querySelectorAll(".fit");
  if (fits.length && document.fonts) {
    var ready = function () {
      try { return document.fonts.check('1em "Six Caps"'); } catch (err) { return false; }
    };
    var refit = function () {
      if (!ready()) { return false; }
      for (var i = 0; i < fits.length; i++) {
        var el = fits[i], box = el.parentElement.clientWidth;
        if (!box) { continue; }
        el.style.fontSize = "";
        var w = el.scrollWidth, cur = parseFloat(window.getComputedStyle(el).fontSize);
        if (w > 0 && cur > 0) { el.style.fontSize = (cur * box / w).toFixed(2) + "px"; }
      }
      return true;
    };
    try { document.fonts.load('1em "Six Caps"').then(refit); } catch (err) { /* older engines */ }
    document.fonts.ready.then(refit);
    window.addEventListener("load", refit);
    [100, 400, 1200].forEach(function (ms) { window.setTimeout(refit, ms); });
    var t; window.addEventListener("resize", function () {
      window.clearTimeout(t); t = window.setTimeout(refit, 150);
    }, { passive: true });
  }

  var form = document.getElementById("cform");
  if (!form) { return; }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(form), get = function (k) { return (d.get(k) || "").toString().trim(); };
    var name = (get("first") + " " + get("last")).trim();
    var body = ["Name: " + name, "Email: " + get("email"), "Phone: " + get("phone"),
                "Writing as: " + get("topic"), "", get("message")].join("\n");
    window.location.href = "mailto:info@directlylisted.com"
      + "?subject=" + encodeURIComponent("Andy Altahawi Grant enquiry from " + (name || "the website"))
      + "&body=" + encodeURIComponent(body);
  });
})();
"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 36">
<rect width="34" height="36" fill="#fbfaf7"/>
<path d="M5 33V9h24v24" stroke="#231e1a" stroke-width="3" fill="none"/>
<path d="M13 33V20h8v13" stroke="#b3402a" stroke-width="3" fill="none"/>
<path d="M2 34.5h30" stroke="#231e1a" stroke-width="3"/>
</svg>
"""


CSS_V = __import__("hashlib").sha1(CSS.encode("utf-8")).hexdigest()[:8]


# The photographs ship at a size the page can use. The largest frame on the site
# is the founder split at 1920, about 740px wide, so 1600px on the long edge
# covers a 2x screen; the originals in the theme folder are never touched.
GALLERY_LONG_EDGE = 1600
GALLERY_QUALITY = 82


def copy_gallery(src, dst):
    from PIL import Image, ImageOps
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(src)):
        s_path, d_path = os.path.join(src, name), os.path.join(dst, name)
        if not name.lower().endswith((".jpg", ".jpeg")):
            shutil.copyfile(s_path, d_path)
            continue
        with Image.open(s_path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((GALLERY_LONG_EDGE, GALLERY_LONG_EDGE), Image.LANCZOS)
            im.save(d_path, "JPEG", quality=GALLERY_QUALITY, optimize=True, progressive=True)


def write(path, text):
    full = os.path.join(SITE, *path.split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    io.open(full, "w", encoding="utf-8", newline="\n").write(text)


def sitemap_xml():
    today = datetime.date.today().isoformat()
    rows = "".join(
        "  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n"
        % (DOMAIN, url_for(s), today, "1.0" if s == "" else "0.7") for s in PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")


def main():
    # keep the git metadata, replace everything else
    if os.path.isdir(SITE):
        for name in os.listdir(SITE):
            if name == ".git":
                continue
            p = os.path.join(SITE, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(SITE, exist_ok=True)

    # assets
    write("css/site.css", CSS.strip() + "\n")
    for name in ["tokens.css", "base.css"]:
        write("css/" + name, io.open(os.path.join(ROOT, name), encoding="utf-8").read())
    write("js/site.js", JS)
    write("favicon.svg", FAVICON)
    copy_gallery(os.path.join(THEME_IMG, "gallery"), os.path.join(SITE, "img", "gallery"))
    icon = os.path.join(TOOLS, "icon-192.png")
    if os.path.isfile(icon):
        shutil.copyfile(icon, os.path.join(SITE, "img", "icon-192.png"))
    og = os.path.join(TOOLS, "og.png")
    if os.path.isfile(og):
        shutil.copyfile(og, os.path.join(SITE, "img", "og.png"))

    # pages
    for slug in PAGES:
        body = home() if slug == "" else article(slug)
        page = head(slug) + header(slug) + body + footer()
        write("index.html" if slug == "" else slug + "/index.html", page)

    write("404.html", head("") .replace("<title>" + esc(SITE_NAME) + "</title>",
                                        "<title>Page not found | " + esc(SITE_NAME) + "</title>")
          + header("x") + notfound() + footer())

    # search plumbing. wp-sitemap.xml is kept so links indexed under the
    # WordPress site keep resolving after the move.
    write("sitemap.xml", sitemap_xml())
    write("wp-sitemap.xml", sitemap_xml())
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % DOMAIN)
    for name in ["llms.txt", "google22e8f855b2546f59.html"]:
        src = os.path.join(os.path.dirname(ROOT), name)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(SITE, name))

    print("built %d pages + 404 into %s" % (len(PAGES), SITE))


if __name__ == "__main__":
    main()
