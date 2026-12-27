# QA gate for the static andyaltahawigrant.com build.
# Checks link integrity, SEO carry-over, the no-dash policy, issuer-directed
# language, content preservation, accessibility basics.
#   python tools/qa.py      (exit 1 on any failure)
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
CONTENT = os.path.join(ROOT, "content")
META = json.load(io.open(os.path.join(ROOT, "tools", "meta.json"), encoding="utf-8"))

# every URL the WordPress site served; all must still resolve
LIVE_URLS = ["", "about", "giving", "founder", "legal-practice", "banking-history",
             "practice-today", "credentials", "gallery", "sec-comments", "sitemap",
             "terms", "contact"]
# cross-domain canonicals set on the WordPress site, deliberately, to kill
# duplicate content across the nine Altahawi sites. They must carry over.
MOVED = {"legal-practice": "https://andyaltahawi.com/about/",
         "banking-history": "https://andyaltahawi.com/about/",
         "practice-today": "https://andyaltahawi.com/about/",
         "credentials": "https://andyaltahawi.com/about/",
         "sec-comments": "https://andyaltahawi.com/sec-comments/"}

errors, warnings = [], []
pages = sorted(glob.glob(os.path.join(SITE, "**", "index.html"), recursive=True)) + \
        [os.path.join(SITE, "404.html")]


def text_of(html):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", t)


def norm(s):
    """Collapse whitespace and close up the gaps that stripping inline tags
    leaves in front of punctuation, so source and built text compare equal."""
    return re.sub(r"\s+([,.;:!?)])", r"\1", re.sub(r"\s+", " ", s)).strip()


# ---- every live URL still resolves
for slug in LIVE_URLS:
    p = os.path.join(SITE, "index.html") if slug == "" else os.path.join(SITE, slug, "index.html")
    if not os.path.isfile(p):
        errors.append("MISSING URL: /%s/ was live on WordPress and is not in the build" % slug)

for p in pages:
    html = io.open(p, encoding="utf-8").read()
    rel = os.path.relpath(p, SITE).replace("\\", "/")
    body = text_of(html)

    # ---- internal links and assets resolve on disk
    for ref in re.findall(r'(?:href|src)="(/[^"]*)"', html):
        path = ref.split("#")[0].split("?")[0]
        if not path or path == "/":
            continue
        fs = os.path.join(SITE, *path.strip("/").split("/"))
        if not (os.path.isfile(fs) or os.path.isfile(os.path.join(fs, "index.html"))):
            errors.append("%s: broken internal ref %s" % (rel, ref))
    if re.search(r'href="#"', html):
        errors.append("%s: dead href=#" % rel)

    # ---- no-dash policy, on visible text
    for bad in ["\u2014", "\u2013", "&mdash;", "&ndash;", "&#8212;", "&#8211;"]:
        if bad in body:
            i = body.find(bad)
            errors.append("%s: dash policy, near %r" % (rel, re.sub(r"\s+", " ", body[max(0, i - 50):i + 50])))
            break
    m = re.search(r"\w - \w", body)
    if m:
        errors.append("%s: spaced hyphen used as a dash: %r" % (rel, m.group(0)))

    # ---- SEO basics, exactly one canonical
    if "<title>" not in html:
        errors.append("%s: no title" % rel)
    if 'name="description"' not in html:
        errors.append("%s: no meta description" % rel)
    n_canon = len(re.findall(r'rel="canonical"', html))
    if n_canon != 1:
        errors.append("%s: expected 1 canonical, found %d" % (rel, n_canon))
    if 'property="og:image"' not in html:
        errors.append("%s: no og:image" % rel)
    if "application/ld+json" not in html:
        errors.append("%s: no JSON-LD" % rel)

    # ---- accessibility basics
    for img in re.findall(r"<img [^>]*>", html):
        if "alt=" not in img:
            errors.append("%s: img without alt: %s" % (rel, img[:70]))
    if html.count("<h1") != 1:
        errors.append("%s: expected exactly 1 h1, found %d" % (rel, html.count("<h1")))
    if 'class="skip"' not in html:
        errors.append("%s: no skip link" % rel)

    # ---- contact routes are on every page
    if "wa.me/19495292500" not in html:
        errors.append("%s: no WhatsApp link" % rel)
    if "info@directlylisted.com" not in html:
        errors.append("%s: no contact email" % rel)

# ---- cross-domain canonicals carried over
for slug, want in MOVED.items():
    html = io.open(os.path.join(SITE, slug, "index.html"), encoding="utf-8").read()
    if 'rel="canonical" href="%s"' % want not in html:
        errors.append("%s: canonical must stay %s (duplicate-content guard)" % (slug, want))

# ---- content preservation: every source paragraph survives into the build
for src in sorted(glob.glob(os.path.join(CONTENT, "*.html"))):
    slug = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(SITE, slug, "index.html")
    if not os.path.isfile(out):
        errors.append("%s: content file has no built page" % slug)
        continue
    built_text = norm(text_of(io.open(out, encoding="utf-8").read()))
    for para in re.findall(r"<p[^>]*>(.*?)</p>", io.open(src, encoding="utf-8").read(), re.S):
        probe = norm(re.sub(r"<[^>]+>", "", para))[:60]
        if len(probe) > 25 and probe not in built_text:
            errors.append("%s: source paragraph dropped: %r" % (slug, probe))

# ---- issuer-directed language where capital/offering language appears
for p in pages:
    html = io.open(p, encoding="utf-8").read()
    rel = os.path.relpath(p, SITE).replace("\\", "/")
    body = text_of(html).lower()
    if re.search(r"\braise capital\b|\braising capital\b|\bfundrais", body):
        if "issuer-driven" not in body and "issuer-directed" not in body:
            errors.append("%s: capital-raising language without issuer-driven framing" % rel)
home = io.open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
if "issuer-driven" not in home and "issuer-directed" not in home:
    errors.append("index.html: home page states no issuer-driven framing")
if "issuer-directed offerings" not in io.open(os.path.join(SITE, "terms", "index.html"), encoding="utf-8").read():
    warnings.append("terms: no explicit 'issuer-directed offerings' sentence")

# ---- gallery keeps all 15 photographs
g = io.open(os.path.join(SITE, "gallery", "index.html"), encoding="utf-8").read()
n = len(re.findall(r'<img src="/img/gallery/', g))
if n != 15:
    errors.append("gallery: expected 15 photos, found %d" % n)

# ---- sitemaps
for name in ("sitemap.xml", "wp-sitemap.xml"):
    sm = io.open(os.path.join(SITE, name), encoding="utf-8").read()
    if sm.count("<loc>") != len(LIVE_URLS):
        errors.append("%s: expected %d urls, found %d" % (name, len(LIVE_URLS), sm.count("<loc>")))

# ---- search plumbing
for f in ("robots.txt", "llms.txt", "google22e8f855b2546f59.html", "favicon.svg", "img/og.png"):
    if not os.path.isfile(os.path.join(SITE, *f.split("/"))):
        errors.append("missing %s" % f)
if "Sitemap: https://andyaltahawigrant.com/sitemap.xml" not in io.open(
        os.path.join(SITE, "robots.txt"), encoding="utf-8").read():
    errors.append("robots.txt: no sitemap directive")

# ---- titles and descriptions present for every page
for slug, m in META.items():
    if not m.get("description"):
        errors.append("meta.json: %s has no description" % slug)
    if len(m.get("description") or "") > 320:
        warnings.append("meta.json: %s description is %d chars" % (slug, len(m["description"])))

for w in warnings:
    print("warn -", w)
if errors:
    print("\nFAIL (%d)" % len(errors))
    for e in errors:
        print("  -", e)
    raise SystemExit(1)
print("\nQA OK: %d pages, %d live URLs preserved" % (len(pages), len(LIVE_URLS)))
