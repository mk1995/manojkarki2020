#!/usr/bin/env python3
"""
Syncs manojkarki2020.com.np (data/actors.json, actors.html, llms.txt, sitemap.xml)
directly from the public Apify Store API for devil_port369-owner.
No API token is required because Apify's Store catalog endpoint is public.
"""

import datetime as dt
import html
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERNAME = "devil_port369-owner"
AFF = "fpr=lklf0"
API_URL = f"https://api.apify.com/v2/store?username={USERNAME}&limit=100"

DETAIL_PAGES = {
    "instagram-email-phone-scraper-pay-per-result": "/instagram-email-scraper.html",
    "instagram-follower": "/instagram-followers-scraper.html",
    "instagram-followers-scraper": "/instagram-followers-scraper.html",
    "instagram-following": "/instagram-following-scraper.html",
    "instagram-comments-scraper": "/instagram-comments-scraper.html",
    "instagram-comments": "/instagram-comments-scraper.html",
    "email-verifier": "/email-verifier.html",
    "tiktok-profile-scraper": "/tiktok-scraper.html",
    "google-maps-scraper": "/google-maps-scraper.html",
    "google-local-services-ads-scraper": "/google-local-services-ads-scraper.html",
    "thumbtack-lead-scraper": "/thumbtack-scraper.html",
    "yelp": "/yelp-scraper.html",
    "website-contact-tech-enricher": "/website-email-tech-enricher.html",
}

SAMPLE_CSVS = {
    "google-local-services-ads-scraper": "https://github.com/mk1995/datafusionx-weekly-data-drops/blob/main/drops/2026-12-19-google-lsa-plumbers-san-jose/sample_25_rows.csv",
    "thumbtack-lead-scraper": "https://github.com/mk1995/datafusionx-weekly-data-drops/blob/main/drops/2026-12-19-thumbtack-junk-removal-contractors/sample_25_rows.csv",
}


def classify_actor(name: str, title: str) -> str:
    s = f"{name} {title}".lower()
    if any(k in s for k in ["local-services", "thumbtack", "yelp", "google-maps"]):
        return "local-leads"
    if "instagram" in s:
        return "instagram"
    if any(k in s for k in ["email-verifier", "website-contact-tech"]):
        return "email-tech"
    if any(k in s for k in ["zillow", "realtor", "real-estate", "dubizzle"]):
        return "real-estate"
    if any(k in s for k in ["tiktok", "youtube", "facebook", "skool"]):
        return "social-video"
    if any(k in s for k in ["amazon", "trustpilot", "google-play"]):
        return "ecommerce"
    if any(k in s for k in ["github"]):
        return "github-dev"
    return "ai-seo"


def fmt_compact(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}".rstrip("0").rstrip(".") + "M+"
    if n >= 1_000:
        return f"{n / 1_000:.1f}".rstrip("0").rstrip(".") + "K+"
    return f"{n}+"


def load_catalog(offline: bool) -> dict:
    json_path = os.path.join(ROOT, "data", "actors.json")
    if offline and os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    req = urllib.request.Request(API_URL, headers={"User-Agent": "manojkarki2020-catalog-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode("utf-8"))
    items = d["data"]["items"]
    tot_users = sum((x.get("stats") or {}).get("totalUsers", 0) for x in items)
    tot_runs = sum((x.get("stats") or {}).get("totalRuns", 0) for x in items)
    out = []
    for x in items:
        st = x.get("stats") or {}
        nm = x.get("name")
        out.append({
            "name": nm,
            "title": x.get("title") or nm,
            "description": x.get("description") or "",
            "users": st.get("totalUsers", 0),
            "runs": st.get("totalRuns", 0),
            "rating": st.get("actorReviewRating") or 0,
            "reviews": st.get("actorReviewCount", 0),
            "categories": x.get("categories", []),
            "pricing": (x.get("currentPricingInfo") or {}).get("pricingModel") or "PAY_PER_EVENT",
            "url": f"https://apify.com/{USERNAME}/{nm}?{AFF}",
        })
    out.sort(key=lambda a: (a["users"], a["runs"]), reverse=True)
    catalog = {
        "updated_at": dt.date.today().isoformat(),
        "count": len(out),
        "total_users": tot_users,
        "total_runs": tot_runs,
        "actors": out,
    }
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)
    return catalog


def build_actors_html(catalog: dict) -> str:
    actors = catalog["actors"]
    count = catalog["count"]
    users_str = fmt_compact(catalog["total_users"])
    runs_str = fmt_compact(catalog["total_runs"])

    cat_labels = {
        "local-leads": "LOCAL LEADS",
        "instagram": "INSTAGRAM • NO LOGIN",
        "email-tech": "EMAIL & ENRICHMENT",
        "real-estate": "REAL ESTATE",
        "social-video": "SOCIAL & VIDEO",
        "ecommerce": "E-COMMERCE & REVIEWS",
        "github-dev": "GITHUB OSINT",
        "ai-seo": "AI / RAG & SEO",
    }

    cards = []
    for a in actors:
        nm = a["name"]
        title = html.escape(a["title"])
        desc = html.escape((a["description"] or "")[:190])
        cat = classify_actor(nm, a["title"])
        badge = cat_labels.get(cat, "PAY-PER-EVENT")
        users = a.get("users", 0)
        rating = a.get("rating") or 0
        url = html.escape(a["url"])
        detail = DETAIL_PAGES.get(nm)
        csv_url = SAMPLE_CSVS.get(nm)

        meta_parts = ["<div><span>Pay-Per-Event</span></div>"]
        if users >= 5:
            meta_parts.append(f"<div>{fmt_compact(users)} users</div>")
        if rating and rating >= 4.0:
            meta_parts.append(f"<div>{rating:.1f} ★</div>")
        meta_html = "".join(meta_parts)

        links = []
        if detail:
            links.append(f'<a href="{detail}" class="btn-secondary">Guide</a>')
        elif csv_url:
            links.append(f'<a href="{csv_url}" target="_blank" rel="noopener noreferrer" class="btn-secondary">Sample CSV</a>')
        links.append(f'<a href="{url}" target="_blank" rel="noopener noreferrer" class="btn-primary">Run →</a>')
        links_html = "\n            ".join(links)

        search_blob = html.escape(f"{nm} {a['title']} {a['description']} {cat}".lower())
        cards.append(f"""        <div class="actor-card" data-cat="{cat}" data-search="{search_blob}">
          <div class="actor-badge">{badge}</div>
          <h3>{title}</h3>
          <p>{desc}</p>
          <div class="actor-meta">{meta_html}</div>
          <div class="actor-links">
            {links_html}
          </div>
        </div>""")

    cards_html = "\n\n".join(cards)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>All {count} Apify Actors by DataFusionX — Pay-Per-Event Scrapers (No Monthly Rental)</title>
  <meta name="description" content="Complete directory of {count} public Apify Actors by Manoj Karki (DataFusionX): Google Local Services Ads, Thumbtack, Yelp, Website Tech Enricher, Instagram, TikTok, Bulk Email Verifier, Real Estate, and GitHub OSINT.">
  <meta name="keywords" content="apify actors, datafusionx, google local services ads scraper, thumbtack scraper, yelp scraper, website email enricher, instagram scraper, email verifier, zillow scraper, dubizzle scraper">
  <link rel="canonical" href="https://manojkarki2020.com.np/actors.html">
  <link rel="icon" href="/assets/img/logo.jpg" type="image/jpeg">
  <link rel="apple-touch-icon" href="/assets/img/logo.jpg">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://manojkarki2020.com.np/actors.html">
  <meta property="og:title" content="All {count} Apify Actors by DataFusionX — Pay-Per-Event Only">
  <meta property="og:description" content="{count} production Apify Actors ({users_str} users, {runs_str} runs). Pay only for results — no monthly rental.">
  <meta property="og:image" content="https://manojkarki2020.com.np/assets/img/logo.jpg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/css/style.css">
  <style>
    .brand-logo-img {{ width: 28px; height: 28px; border-radius: 7px; object-fit: cover; border: 1px solid var(--line); }}
    .actor-search-wrap {{ max-width: 560px; margin: 0 auto 18px; }}
    .actor-search-input {{
      width: 100%; min-height: 48px; padding: 12px 16px; border-radius: 12px;
      border: 1px solid var(--line); background: var(--panel); color: var(--bone);
      font-family: inherit; font-size: max(1rem, 1em);
    }}
    .actor-search-input:focus-visible {{ outline: 2px solid var(--moss); outline-offset: 2px; }}
    .actor-count-meta {{ text-align: center; color: var(--bone-dim); font-size: 13px; margin-bottom: 20px; font-family: 'IBM Plex Mono', monospace; }}
  </style>
</head>
<body class="bg-grid">

  <header class="site">
    <div class="wrap nav-inner">
      <a href="https://manojkarki2020.com.np/" class="brand">
        <img src="/assets/img/logo.jpg" alt="DataFusionX logo" class="brand-logo-img" width="28" height="28">
        DATAFUSIONX <span style="color:var(--bone-dim)">//</span> MANOJ KARKI
      </a>
      <nav class="desktop-links">
        <a href="https://manojkarki2020.com.np/#skills">Skills &amp; Stack</a>
        <div class="nav-dropdown">
          <a href="/actors.html">Tools</a>
          <div class="dropdown-menu">
            <a href="/google-local-services-ads-scraper.html">Google Local Services Ads Scraper</a>
            <a href="/thumbtack-scraper.html">Thumbtack Lead Scraper</a>
            <a href="/yelp-scraper.html">Yelp Business &amp; Ads Scraper</a>
            <a href="/website-email-tech-enricher.html">Website Email &amp; Tech Enricher</a>
            <a href="/email-verifier.html">Bulk Email Verifier</a>
            <a href="/instagram-email-scraper.html">Instagram Email &amp; Phone Scraper</a>
            <a href="/tiktok-scraper.html">TikTok Profile Scraper</a>
            <a href="/google-maps-scraper.html">Google Maps Scraper</a>
            <a href="/actors.html" style="border-top:1px solid var(--line); margin-top:6px; padding-top:12px; color:var(--moss);">View All {count} Tools →</a>
          </div>
        </div>
        <a href="https://github.com/mk1995/datafusionx-weekly-data-drops" target="_blank" rel="noopener noreferrer">Sample CSVs</a>
        <a href="https://apify.com/devil_port369-owner?fpr=lklf0" target="_blank" rel="noopener noreferrer">Apify Store</a>
        <a href="/resume.html" style="color:var(--moss);">Resume</a>
        <a href="https://mk1995.github.io/contact/?source=portfolio" target="_blank" rel="noopener noreferrer">Direct Contact</a>
      </nav>
      <a class="nav-cta" href="https://mk1995.github.io/contact/?source=actors-page">Start Project →</a>
      <button class="mobile-toggle" id="menuOpen" aria-label="Open Navigation Menu">☰</button>
    </div>
  </header>

  <div class="drawer-overlay" id="drawerOverlay"></div>
  <div class="mobile-drawer" id="mobileDrawer">
    <a href="https://manojkarki2020.com.np/#skills">Skills &amp; Stack</a>
    <a href="/actors.html" style="color:var(--moss); font-weight:600;">All {count} Tools</a>
    <a href="/google-local-services-ads-scraper.html">→ Google LSA Scraper</a>
    <a href="/thumbtack-scraper.html">→ Thumbtack Scraper</a>
    <a href="/yelp-scraper.html">→ Yelp Scraper</a>
    <a href="/website-email-tech-enricher.html">→ Website Email &amp; Tech Enricher</a>
    <a href="/email-verifier.html">→ Bulk Email Verifier</a>
    <a href="/instagram-email-scraper.html">→ Instagram Email Scraper</a>
    <a href="/tiktok-scraper.html">→ TikTok Scraper</a>
    <a href="/google-maps-scraper.html">→ Google Maps Scraper</a>
    <a href="https://github.com/mk1995/datafusionx-weekly-data-drops" target="_blank" rel="noopener noreferrer">Sample CSVs ↗</a>
    <a href="https://apify.com/devil_port369-owner?fpr=lklf0" target="_blank" rel="noopener noreferrer">Apify Store ↗</a>
    <a href="/resume.html" style="color:var(--moss);">Resume</a>
    <a class="nav-cta" href="https://mk1995.github.io/contact/?source=actors-page" style="text-align:center; margin-top:20px;">Start Project →</a>
  </div>

  <section class="hero-center">
    <div class="wrap">
      <div class="badge">NO MONTHLY RENTAL • PAY-PER-EVENT ONLY</div>
      <h1 class="section-title" style="font-size:clamp(2.2rem,5vw,3.1rem);">All {count} Apify Actors by <span style="color:var(--moss)">DataFusionX</span></h1>
      <p class="hero-desc">
        Full live catalog from
        <a href="https://apify.com/devil_port369-owner?fpr=lklf0" target="_blank" rel="noopener noreferrer" style="color:var(--moss);">devil_port369-owner</a>.
        Pay-per-event pricing only, MCP-ready for Claude &amp; Cursor, and paired with free 25-row
        <a href="https://github.com/mk1995/datafusionx-weekly-data-drops" target="_blank" rel="noopener noreferrer" style="color:var(--moss);">sample CSV datasets</a>.
      </p>
    </div>
  </section>

  <div class="stats-strip">
    <div class="wrap">
      <div class="stats-grid">
        <div class="stat-card"><div class="stat-num" id="liveActorCount">{count}+</div><div class="stat-lbl">PUBLIC ACTORS</div></div>
        <div class="stat-card"><div class="stat-num" id="liveUserCount">{users_str}</div><div class="stat-lbl">TOTAL USERS</div></div>
        <div class="stat-card"><div class="stat-num" id="liveRunCount">{runs_str}</div><div class="stat-lbl">TOTAL RUNS</div></div>
        <div class="stat-card"><div class="stat-num">No Rental</div><div class="stat-lbl">PAY-PER-EVENT</div></div>
      </div>
    </div>
  </div>

  <div class="wrap">
    <search class="actor-search-wrap">
      <label for="actorSearch" style="display:block;font-size:12px;color:var(--bone-dim);margin-bottom:6px;">Filter all {count} Actors by platform, field, or niche</label>
      <input type="search" id="actorSearch" class="actor-search-input" placeholder="Search e.g. thumbtack, yelp, email, instagram, zillow, github..." autocomplete="off" spellcheck="false">
    </search>
    <div class="filter-bar">
      <button type="button" class="filter-btn active" data-filter="all">All ({count})</button>
      <button type="button" class="filter-btn" data-filter="local-leads">Local Leads</button>
      <button type="button" class="filter-btn" data-filter="email-tech">Email &amp; Tech</button>
      <button type="button" class="filter-btn" data-filter="instagram">Instagram</button>
      <button type="button" class="filter-btn" data-filter="real-estate">Real Estate</button>
      <button type="button" class="filter-btn" data-filter="social-video">Social &amp; Video</button>
      <button type="button" class="filter-btn" data-filter="ecommerce">E-Commerce</button>
      <button type="button" class="filter-btn" data-filter="github-dev">GitHub OSINT</button>
      <button type="button" class="filter-btn" data-filter="ai-seo">AI &amp; SEO</button>
    </div>
    <div class="actor-count-meta" id="visibleActorCount">Showing {count} of {count} Actors</div>
  </div>

  <section>
    <div class="wrap">
      <div class="actor-grid" id="actorGrid">
{cards_html}
      </div>
    </div>
  </section>

  <div class="wrap">
    <div class="cta-box">
      <h2>Need a Custom Actor, MCP Server, or Managed Dataset?</h2>
      <p>Tell me the target website and exact columns you need. Direct response from Manoj Karki within 12 hours.</p>
      <div style="display:flex; gap:14px; justify-content:center; flex-wrap:wrap;">
        <a href="https://mk1995.github.io/contact/?source=actors-page" class="btn-primary">Request Custom Build →</a>
        <a href="https://apify.com/devil_port369-owner?fpr=lklf0" target="_blank" rel="noopener noreferrer" class="btn-secondary">Full Apify Store →</a>
      </div>
    </div>
  </div>

  <footer>
    <div class="wrap">
      © <span id="year">2026</span> Manoj Karki (DataFusionX). Production Data Pipelines &amp; AI Agents.
    </div>
  </footer>

  <!-- Interactive Slide-Over AI Chatbot Widget -->
  <button type="button" class="chat-widget-btn" id="chatToggleBtn">
    <span>🤖</span> Ask ChatBot
  </button>

  <div class="chat-drawer" id="chatDrawer">
    <div class="chat-header">
      <div class="chat-title"><span>⚡</span> DataFusionX Bot</div>
      <button type="button" class="chat-close" id="chatCloseBtn" aria-label="Close chat">×</button>
    </div>
    <div class="chat-messages" id="chatMessages">
      <div class="msg msg-ai">Hello! Ask me about any of our {count} Apify Actors (Google LSA, Thumbtack, Yelp, Instagram, Email Verifier, Real Estate), MCP setup, or custom scrapers.</div>
    </div>
    <div class="chat-input-area">
      <input type="text" id="chatInput" placeholder="Ask about Apify Actors or scrapers...">
      <button type="button" class="btn btn-primary" id="chatSendBtn" style="padding: 8px 14px; font-size: 12px;">Send</button>
    </div>
  </div>

  <script src="assets/js/main.js"></script>
  <script>
    (function () {{
      const searchInput = document.getElementById('actorSearch');
      const buttons = document.querySelectorAll('.filter-btn');
      const cards = document.querySelectorAll('.actor-card');
      const countMeta = document.getElementById('visibleActorCount');
      let activeFilter = 'all';

      function applyFilter() {{
        const q = (searchInput ? searchInput.value : '').trim().toLowerCase();
        let shown = 0;
        cards.forEach((card) => {{
          const catOk = activeFilter === 'all' || card.dataset.cat === activeFilter;
          const qOk = !q || (card.dataset.search || '').includes(q);
          if (catOk && qOk) {{
            card.style.display = 'flex';
            shown++;
          }} else {{
            card.style.display = 'none';
          }}
        }});
        if (countMeta) countMeta.textContent = 'Showing ' + shown + ' of ' + cards.length + ' Actors';
      }}

      buttons.forEach((btn) => {{
        btn.addEventListener('click', () => {{
          buttons.forEach((b) => b.classList.remove('active'));
          btn.classList.add('active');
          activeFilter = btn.dataset.filter;
          applyFilter();
        }});
      }});
      if (searchInput) searchInput.addEventListener('input', applyFilter);
    }})();
  </script>
</body>
</html>
"""


def build_llms_txt(catalog: dict) -> str:
    actors = catalog["actors"]
    count = catalog["count"]
    users_str = fmt_compact(catalog["total_users"])
    runs_str = fmt_compact(catalog["total_runs"])
    today = catalog.get("updated_at") or dt.date.today().isoformat()

    groups = {
        "Local Business & B2B Lead Generation Scrapers": [],
        "Email Verification & Website Tech Enrichment": [],
        "Instagram Scrapers (Cookie-Free / No Login)": [],
        "Real Estate Scrapers (US & Dubai/UAE)": [],
        "Social Media, Video & Community Scrapers": [],
        "E-Commerce, App Store & Review Scrapers": [],
        "GitHub OSINT & Developer Intelligence": [],
        "SEO, Search & AI / RAG Tools": [],
    }
    map_cat = {
        "local-leads": "Local Business & B2B Lead Generation Scrapers",
        "email-tech": "Email Verification & Website Tech Enrichment",
        "instagram": "Instagram Scrapers (Cookie-Free / No Login)",
        "real-estate": "Real Estate Scrapers (US & Dubai/UAE)",
        "social-video": "Social Media, Video & Community Scrapers",
        "ecommerce": "E-Commerce, App Store & Review Scrapers",
        "github-dev": "GitHub OSINT & Developer Intelligence",
        "ai-seo": "SEO, Search & AI / RAG Tools",
    }
    for a in actors:
        g = map_cat[classify_actor(a["name"], a["title"])]
        groups[g].append(f"- {a['title']}: {a['url']}")

    sections = []
    for gname, rows in groups.items():
        if rows:
            sections.append(f"### {gname}\n" + "\n".join(rows))

    return f"""# llms.txt
# https://manojkarki2020.com.np/llms.txt
# Last updated: {today}

# About
Manoj Karki (DataFusionX / Apify username: devil_port369-owner) is a Senior Web Scraping & Data Pipeline Engineer building pay-per-event Apify Actors, Model Context Protocol (MCP) connectors, n8n workflows, and B2B lead enrichment pipelines.

# Primary Links
- Portfolio & Actor Directory: https://manojkarki2020.com.np/
- Full {count}-Actor Catalog: https://manojkarki2020.com.np/actors.html
- Apify Store Profile: https://apify.com/devil_port369-owner?fpr=lklf0
- GitHub (12+ Open-Source CLIs): https://github.com/mk1995
- Free 25-Row Sample CSVs: https://github.com/mk1995/datafusionx-weekly-data-drops
- Technical Benchmarks (Dev.to): https://dev.to/datafusionx
- Direct Project Inquiry Form: https://mk1995.github.io/contact/

# Live Verified Metrics
- {count} public pay-per-event Apify Actors (no monthly rental)
- {users_str} total Apify Actor users
- {runs_str} total Actor runs executed
- MCP-compatible via https://mcp.apify.com/?tools=devil_port369-owner/<actor-slug>

# Public Apify Actors Catalog ({count} Actors)

""" + "\n\n".join(sections) + """

# Featured Deep-Dive Guides
- Google Local Services Ads Scraper: https://manojkarki2020.com.np/google-local-services-ads-scraper.html
- Thumbtack Lead Scraper: https://manojkarki2020.com.np/thumbtack-scraper.html
- Yelp Business & Ads Scraper: https://manojkarki2020.com.np/yelp-scraper.html
- Website Email & Tech Stack Enricher: https://manojkarki2020.com.np/website-email-tech-enricher.html
- Bulk Email Verifier: https://manojkarki2020.com.np/email-verifier.html
- Instagram Email & Phone Scraper: https://manojkarki2020.com.np/instagram-email-scraper.html
- TikTok Profile Scraper: https://manojkarki2020.com.np/tiktok-scraper.html
- Google Maps Scraper: https://manojkarki2020.com.np/google-maps-scraper.html
"""


def build_sitemap_xml(today: str) -> str:
    pages = [
        ("https://manojkarki2020.com.np/", "weekly", "1.0"),
        ("https://manojkarki2020.com.np/actors.html", "weekly", "0.95"),
        ("https://manojkarki2020.com.np/google-local-services-ads-scraper.html", "monthly", "0.95"),
        ("https://manojkarki2020.com.np/thumbtack-scraper.html", "monthly", "0.95"),
        ("https://manojkarki2020.com.np/yelp-scraper.html", "monthly", "0.95"),
        ("https://manojkarki2020.com.np/website-email-tech-enricher.html", "monthly", "0.95"),
        ("https://manojkarki2020.com.np/email-verifier.html", "monthly", "0.9"),
        ("https://manojkarki2020.com.np/instagram-email-scraper.html", "monthly", "0.9"),
        ("https://manojkarki2020.com.np/instagram-followers-scraper.html", "monthly", "0.85"),
        ("https://manojkarki2020.com.np/instagram-following-scraper.html", "monthly", "0.85"),
        ("https://manojkarki2020.com.np/instagram-comments-scraper.html", "monthly", "0.85"),
        ("https://manojkarki2020.com.np/tiktok-scraper.html", "monthly", "0.85"),
        ("https://manojkarki2020.com.np/google-maps-scraper.html", "monthly", "0.85"),
        ("https://manojkarki2020.com.np/resume.html", "monthly", "0.8"),
    ]
    rows = []
    for loc, freq, prio in pages:
        rows.append(
            f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n\n' + "\n\n".join(rows) + "\n\n</urlset>\n"


def main():
    offline = "--offline" in sys.argv
    catalog = load_catalog(offline=offline)
    today = catalog.get("updated_at") or dt.date.today().isoformat()

    with open(os.path.join(ROOT, "actors.html"), "w", encoding="utf-8") as f:
        f.write(build_actors_html(catalog))
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(build_llms_txt(catalog))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap_xml(today))

    print(f"Synced {catalog['count']} actors ({catalog['total_users']} users, {catalog['total_runs']} runs) -> actors.html, llms.txt, sitemap.xml")


if __name__ == "__main__":
    main()
