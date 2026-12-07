#!/usr/bin/env python3
"""Builds Divengine Studio's pages on divengine.org (projects/studio/) from _examples/studio/pages.

The pages are the ones divengine.com served for Studio, kept as they were: each fragment's first line is
a JSON comment with its metadata (path, title, description, nav, Open Graph image, FAQ). This script puts
them in divengine.org's frame (header, footer, fonts, palette, Analytics with consent) and:

- moves every path under /projects/studio/ (/product/ becomes /projects/studio/product/);
- prefixes the pages' own classes with st- (styled in projects/studio/studio.css), so they cannot clash
  with the classes of styles.css and project.css; .reveal becomes data-reveal (script.js);
- expands {{shot:name|alt text}} (a framed screenshot from projects/studio/img/screens/), {{icon:name}},
  {{repo}}, {{docs}} and {{faq}}, as divengine.com's build did.

The Connections block of the overview page is written by _examples/ecosystem/build.py, between its
markers, in pages/index.html and in the built page: run this script first, then that one.
Run:  python3 _examples/studio/build.py   (Python 3, no dependencies)
"""
import html
import json
import pathlib
import re
import struct

here = pathlib.Path(__file__).resolve().parent
site = here.parent.parent
PAGES = here / "pages"
OUT = site / "projects" / "studio"
BASE = "/projects/studio"
SITE = "https://divengine.org"
REPO = "https://github.com/divengine/studio"
DOCS = "https://github.com/divengine/studio/wiki"

# The pages of Studio's own menu, in order: (nav key, path under BASE, label).
SUBNAV = [
    ("home", "/", "Overview"),
    ("product", "/product/", "Product"),
    ("knowledge", "/knowledge/", "Knowledge"),
    ("process", "/process/", "Process"),
    ("quality", "/quality/", "Quality"),
    ("code-and-data", "/code-and-data/", "Code &amp; data"),
    ("work", "/work/", "Work"),
    ("about", "/about/", "About"),
    ("get-studio", "/get-studio/", "Get Studio"),
]

ICONS = {
    "layers": '<path d="M12 3 2 8l10 5 10-5-10-5Z"/><path d="m2 16 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "flow": '<circle cx="5" cy="6" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M7.5 6h9M6.5 8l4.3 7.6M17.5 8l-4.3 7.6"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
    "check": '<path d="M9 11l3 3 8-8"/><path d="M20 12v6a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9"/>',
    "board": '<rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="11" rx="1"/><rect x="17" y="4" width="4" height="7" rx="1"/>',
    "code": '<path d="m8 7-5 5 5 5"/><path d="m16 7 5 5-5 5"/><path d="M13.5 4l-3 16"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 17h6"/>',
    "book": '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v17H6.5A2.5 2.5 0 0 0 4 21.5v-17Z"/><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>',
    "diagram": '<rect x="3" y="3" width="7" height="6" rx="1"/><rect x="14" y="15" width="7" height="6" rx="1"/><path d="M6.5 9v4.5a1.5 1.5 0 0 0 1.5 1.5h6"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.4 8.4 8 9 4.6-.6 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
    "open": '<circle cx="12" cy="12" r="9"/><path d="M12 7a5 5 0 1 0 5 5"/>',
    "drupal": '<path d="M12 2c1 3 6 5 6 11a6 6 0 0 1-12 0c0-6 5-8 6-11Z"/><path d="M9 15c1.5 1.5 4.5 1.5 6 0"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/>',
    "milestone": '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
    "git": '<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="9" r="2.5"/><path d="M6 8.5v7M18 11.5c0 3-3 4-7 4.5"/>',
}


def icon(name):
    return ('<span class="st-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg></span>' % ICONS[name])


def jpeg_size(path):
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    raise SystemExit(f"{path}: no JPEG size found")


def shot(spec, eager=False):
    name, _, alt = spec.partition("|")
    dark = name.startswith("dark:")
    name = name.removeprefix("dark:")
    path = OUT / "img" / "screens" / (name + ".jpg")
    if not path.exists():
        raise SystemExit(f"missing screenshot {path.relative_to(site)}")
    w, h = jpeg_size(path)
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return ('<figure class="st-frame%s" data-reveal><img src="%s/img/screens/%s.jpg" width="%d" height="%d" alt="%s" %s></figure>'
            % (" st-dark" if dark else "", BASE, name, w, h, html.escape(alt.strip(), quote=True), loading))


def classes(match):
    """class="btn btn-primary reveal" -> class="button button-primary" data-reveal; others get st-."""
    tokens = match.group(1).split()
    reveal = "reveal" in tokens
    tokens = [t for t in tokens if t != "reveal"]
    if "btn" in tokens:
        kind = "button-primary" if "btn-primary" in tokens else "button-outline"
        tokens = ["button", kind] + ["st-" + t for t in tokens if t not in ("btn", "btn-primary", "btn-light")]
    else:
        tokens = ["st-" + t for t in tokens]
    out = ' class="%s"' % " ".join(tokens) if tokens else ""
    return out + (" data-reveal" if reveal else "")


def paths(body):
    """Site paths of divengine.com become paths under /projects/studio/."""
    body = re.sub(r'href="/(?=[a-z#"])', 'href="%s/' % BASE, body)
    return body


# The Connections block, written by _examples/ecosystem/build.py, is already in divengine.org's markup:
# it is set aside while the page's own markup is expanded, then put back as it is.
CONNECT = re.compile(r"<!-- connect: .*?<!-- /connect -->", re.S)


def expand(body, meta):
    blocks = CONNECT.findall(body)
    body = CONNECT.sub("{{connect}}", body)
    body = re.sub(r' class="([^"]*)"', classes, body)
    body = paths(body)
    # The breadcrumb started at divengine.com's home; here it starts at the project list.
    body = re.sub(r'<nav class="st-breadcrumb" aria-label="Breadcrumb"><a href="%s/">Home</a> › ' % re.escape(BASE),
                  '<nav class="st-breadcrumb" aria-label="Breadcrumb"><a href="/projects/">Projects</a> › '
                  '<a href="%s/">Divengine Studio</a> › ' % BASE, body)
    body = re.sub(r"\{\{shot!:([^}]+)\}\}", lambda m: shot(m.group(1), eager=True), body)
    body = re.sub(r"\{\{shot:([^}]+)\}\}", lambda m: shot(m.group(1)), body)
    body = re.sub(r"\{\{icon:([a-z-]+)\}\}", lambda m: icon(m.group(1)), body)
    if meta.get("faq"):
        body = body.replace("{{faq}}", "\n".join(
            '<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), paths(a)) for q, a in meta["faq"]))
    body = body.replace("{{repo}}", REPO).replace("{{docs}}", DOCS)
    # Wide tables scroll inside their own box on small screens, never the page.
    body = re.sub(r'(<table class="st-specs".*?</table>)', r'<div class="st-table">\1</div>', body, flags=re.S)
    for block in blocks:
        body = body.replace("{{connect}}", block, 1)
    left = re.findall(r"\{\{[^}]*\}\}", body)
    if left:
        raise SystemExit(f"{meta['path']}: unexpanded {left}")
    return body


SOFTWARE = {
    "@type": "SoftwareApplication",
    "name": "Divengine Studio",
    "applicationCategory": "DeveloperApplication",
    "applicationSubCategory": "Engineering context and traceability platform",
    "operatingSystem": "Linux (self-hosted, PHP 8.4 and PostgreSQL)",
    "softwareRequirements": "Drupal core 11.4 (installed with Composer), PHP 8.4, PostgreSQL 16+, Composer 2",
    "license": "https://www.gnu.org/licenses/gpl-3.0.html",
    "isAccessibleForFree": True,
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    "url": SITE + BASE + "/",
    "downloadUrl": REPO,
    "codeRepository": REPO,
    "image": SITE + BASE + "/og/home.png",
    "description": "Open source, self-hosted platform for engineering context, built on Drupal: requirements, "
                   "decisions, models, process, tests, evidence, code and database schemas kept as connected, "
                   "versioned and traceable records.",
    "publisher": {"@id": SITE + BASE + "/#org"},
}


def jsonld(meta, url):
    graph = [{"@type": "Organization", "@id": SITE + BASE + "/#org", "name": "Divengine Software Solutions",
              "email": "contact@divengine.com", "logo": SITE + BASE + "/img/logo.svg",
              "sameAs": ["https://github.com/divengine"]}]
    if meta.get("software"):
        graph.append(SOFTWARE)
    crumbs = [("Projects", SITE + "/projects/"), ("Divengine Studio", SITE + BASE + "/")]
    if meta["path"] != "/":
        crumbs.append((meta["crumb"], url))
    graph.append({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    if meta.get("faq"):
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
            for q, a in meta["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


LAYOUT = """<!doctype html>
<!-- Built by _examples/studio/build.py from _examples/studio/pages/{source}: edit that file, not this one. -->
<html lang="en">
  <head>
    <!-- Google Analytics: no cookies until the visitor accepts them (consent.js asks) -->
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag() {{ dataLayer.push(arguments); }}
      (function () {{
        var granted = false;
        try {{ granted = localStorage.getItem("cookie-consent") === "granted"; }} catch (e) {{}}
        gtag("consent", "default", {{ ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: granted ? "granted" : "denied" }});
      }})();
      gtag("js", new Date());
      gtag("config", "G-7EDBCRWMKM");
    </script>
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-7EDBCRWMKM"></script>
    <script defer src="/consent.js"></script>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title}</title>
    <meta name="description" content="{description}" />
    <link rel="canonical" href="{url}" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="Divengine" />
    <meta property="og:title" content="{og_title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:url" content="{url}" />
    <meta property="og:image" content="{og_image}" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{og_title}" />
    <meta name="twitter:description" content="{description}" />
    <meta name="twitter:image" content="{og_image}" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Sora:wght@300;400;500;600&display=swap"
      rel="stylesheet"
    />
    <link rel="stylesheet" href="/styles.css" />
    <link rel="stylesheet" href="/projects/project.css" />
    <link rel="stylesheet" href="{base}/studio.css" />
    <script>document.documentElement.classList.add("js");</script>
    <script type="application/ld+json">
{jsonld}
    </script>
  </head>
  <body>
    <a class="skip-link" href="#main">Skip to content</a>
    <div class="page">
      <header class="site-header">
        <a class="brand" href="/">
          <img
            class="brand-mark"
            src="https://avatars.githubusercontent.com/u/16949635?s=200&v=4"
            alt=""
            width="42"
            height="42"
          />
          <div>
            <p class="brand-title">Divengine</p>
            <p class="brand-subtitle">Open Source Ecosystem</p>
          </div>
        </a>
        <nav class="site-nav" aria-label="Primary">
          <a href="/projects/ecosystem/?project=studio#map">Map</a>
          <a href="/projects/">All projects</a>
        </nav>
        <a class="button button-ghost" href="{repo}" target="_blank" rel="noopener">GitHub</a>
      </header>

      <nav class="st-subnav" aria-label="Divengine Studio">
        <a class="st-subnav-brand" href="{base}/"><img src="{base}/img/logo.svg" alt="" width="28" height="26" />Divengine Studio</a>
        <ul>
{subnav}
        </ul>
      </nav>

      <main id="main" class="st">
{body}
      </main>

      <footer class="site-footer st-footer">
        <div class="st-footer-grid">
          <div>
            <p><strong>Divengine Studio</strong> is part of the <a href="/">Divengine open source ecosystem</a>. Open source platform for explicit, connected engineering knowledge, built on Drupal. Install it on your own server and make it yours.</p>
          </div>
          <div>
            <h2>Product</h2>
            <ul>
              <li><a href="{base}/product/">Records &amp; traceability</a></li>
              <li><a href="{base}/knowledge/">Requirements, decisions &amp; models</a></li>
              <li><a href="{base}/process/">Unified Process</a></li>
              <li><a href="{base}/quality/">Validation &amp; evidence</a></li>
              <li><a href="{base}/code-and-data/">Code, databases &amp; AI</a></li>
              <li><a href="{base}/work/">Projects &amp; time</a></li>
            </ul>
          </div>
          <div>
            <h2>Get started</h2>
            <ul>
              <li><a href="{base}/get-studio/">Download &amp; install</a></li>
              <li><a href="{docs}">Documentation</a></li>
              <li><a href="{repo}">Source code</a></li>
              <li><a href="{repo}/blob/main/LICENSE">License (GPL-3.0)</a></li>
            </ul>
          </div>
          <div>
            <h2>Divengine</h2>
            <ul>
              <li><a href="{base}/about/">Vision</a></li>
              <li><a href="{base}/about/#roadmap">Roadmap</a></li>
              <li><a href="https://github.com/rafageist/explicit-software-engineering-method">ESEM (independent method)</a></li>
              <li><a href="{base}/about/#contribute">Contribute</a></li>
              <li><a href="mailto:contact@divengine.com">contact@divengine.com</a></li>
            </ul>
          </div>
        </div>
        <div class="footer-bottom st-footer-bottom">
          <span>&copy; 2026 Divengine Software Solutions. Divengine Studio is free software under the GNU GPL v3.</span>
          <span>Drupal is a registered trademark of Dries Buytaert.</span>
        </div>
        <div class="footer-links">
          <a href="#main">Back to top</a>
          <a href="/projects/">All projects</a>
          <a href="{repo}" target="_blank" rel="noopener">GitHub</a>
        </div>
      </footer>
    </div>

    <script src="/script.js"></script>
  </body>
</html>
"""


def build():
    count = 0
    for source in sorted(PAGES.glob("*.html")):
        text = source.read_text(encoding="utf-8")
        head, _, body = text.partition("\n")
        meta = json.loads(head.strip()[4:-3])
        path = meta["path"]
        url = SITE + BASE + path
        current = meta.get("nav") or ("home" if path == "/" else "")
        subnav = "\n".join(
            '          <li><a href="%s%s"%s>%s</a></li>' % (BASE, href, ' aria-current="page"' if key == current else "", label)
            for key, href, label in SUBNAV)
        page = LAYOUT.format(
            source=source.name,
            title=html.escape(meta["title"]),
            description=html.escape(meta["description"], quote=True),
            url=url,
            og_title=html.escape(meta.get("og_title", meta["title"]), quote=True),
            og_image=SITE + BASE + "/og/%s.png" % meta.get("og", "home"),
            jsonld=jsonld(meta, url),
            subnav=subnav,
            body=expand(body, meta).strip(),
            base=BASE,
            repo=REPO,
            docs=DOCS,
        )
        target = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8")
        count += 1
    print("built %d pages in %s" % (count, OUT.relative_to(site)))


if __name__ == "__main__":
    build()
