/* =====================================================
   DataFusionX Portfolio - Shared JS
   ===================================================== */

document.addEventListener('DOMContentLoaded', function () {
  // Live Apify public Store stats refresh (totals + per-actor cards, zero token required)
  function fmtCompact(n) {
    if (n >= 1000000) return (n / 1000000).toFixed(2).replace(/\.00$/, '') + 'M';
    if (n >= 1000) return (n / 1000).toFixed(1).replace(/\.0$/, '') + 'K';
    return String(n);
  }
  const elA = document.getElementById('liveActorCount');
  const elU = document.getElementById('liveUserCount');
  const elR = document.getElementById('liveRunCount');
  const statEls = document.querySelectorAll('[data-actor-stat]');
  const ratingEls = document.querySelectorAll('[data-actor-rating]');
  if (elA || elU || elR || statEls.length || ratingEls.length) {
    fetch('https://api.apify.com/v2/store?username=devil_port369-owner&limit=100')
      .then((r) => (r.ok ? r.json() : null))
      .then((payload) => {
        const items = payload && payload.data && payload.data.items;
        if (!Array.isArray(items) || !items.length) return;
        const byName = new Map(items.map((x) => [x.name, x]));
        const users = items.reduce((s, a) => s + ((a.stats && a.stats.totalUsers) || 0), 0);
        const runs = items.reduce((s, a) => s + ((a.stats && a.stats.totalRuns) || 0), 0);
        if (elA) elA.textContent = items.length + '+';
        if (elU && users > 0) elU.textContent = fmtCompact(users) + '+';
        if (elR && runs > 0) elR.textContent = fmtCompact(runs) + '+';
        statEls.forEach((el) => {
          const item = byName.get(el.dataset.actorStat);
          if (!item || !item.stats) return;
          const u = item.stats.totalUsers || 0;
          const r = item.stats.totalRuns || 0;
          if (u > 0 && r > 0) el.textContent = `${fmtCompact(u)} users · ${fmtCompact(r)} runs`;
          else if (u > 0) el.textContent = `${fmtCompact(u)} users`;
        });
        ratingEls.forEach((el) => {
          const item = byName.get(el.dataset.actorRating);
          const rating = item && item.stats && item.stats.actorReviewRating;
          if (rating && rating > 0) el.textContent = `★ ${Number(rating).toFixed(1)}`;
        });
      })
      .catch(() => {});
  }

  // Chatbot widget
  const chatToggleBtn = document.getElementById('chatToggleBtn');
  const chatDrawer = document.getElementById('chatDrawer');
  const chatCloseBtn = document.getElementById('chatCloseBtn');
  const chatInput = document.getElementById('chatInput');
  const chatSendBtn = document.getElementById('chatSendBtn');
  const chatMessages = document.getElementById('chatMessages');

  if (chatToggleBtn && chatDrawer) {
    chatToggleBtn.addEventListener('click', () => chatDrawer.classList.toggle('open'));
    chatCloseBtn.addEventListener('click', () => chatDrawer.classList.remove('open'));

    const knowledgeBase = [
      { keywords: ['hello', 'hi ', 'hii', 'hey', 'yo', 'namaste'], match: (l) => /^(hi|hii|hey|yo|hello|namaste)\b/.test(l),
        reply: "Hey! Ask me about Manoj's 50+ Apify Actors (Google LSA, Thumbtack, Yelp, Website Tech Enricher, Instagram, TikTok, Bulk Email Verifier, Real Estate), MCP servers, n8n workflows, or starting a custom project." },
      { keywords: ['who is manoj', 'about manoj', 'who are you', 'who built this', 'who made this', 'your creator', 'about you', 'what is datafusionx'],
        reply: "Manoj Karki (DataFusionX / devil_port369-owner) is a Senior Web Scraping & Data Pipeline Engineer with 50+ public pay-per-event Apify Actors, 14.1K+ users, and 1.16M+ runs." },
      { keywords: ['lsa', 'local services', 'google guaranteed', 'plumber', 'hvac'],
        reply: "Google Local Services Ads Scraper pulls active Google Guaranteed advertisers with phones, enriched website emails, quote response times in minutes, ad pixels, CRM stacks, and live-chat checks. Check /google-local-services-ads-scraper.html or inspect the 25-row sample CSV on GitHub." },
      { keywords: ['thumbtack', 'contractor', 'junk removal', 'top pro'],
        reply: "Thumbtack Lead Scraper ($2.50/1K) extracts contractors with phones, enriched emails, Top Pro badges, verified hire counts, and quote response times. See /thumbtack-scraper.html." },
      { keywords: ['yelp'],
        reply: "Yelp Business & Ads Scraper (5.0★) extracts local leads with phones, websites, enriched emails, active Yelp Ads detection, and quote response times. See /yelp-scraper.html." },
      { keywords: ['enrich', 'pixel', 'tech stack', 'live chat', 'mx'],
        reply: "Website Email & Tech Stack Enricher crawls website lists or Google Maps URLs to find emails, phones, DNS MX providers, Meta/Google ad pixels, CRM tools, and missing live-chat widgets. See /website-email-tech-enricher.html." },
      { keywords: ['dubizzle', 'zillow', 'realtor', 'real estate', 'property', 'dubai'],
        reply: "Real estate scrapers include Dubizzle UAE Property Scraper (5.0★), Zillow Scraper ($2/1K), and Realtor Agent Leads Scraper — all pay-per-event on /actors.html." },
      { keywords: ['actor', 'actors', 'tool', 'tools', 'what do you offer', 'services', 'products'],
        reply: "50+ pay-per-event Actors across:\n• Local Leads: Google LSA, Thumbtack, Yelp, Google Maps\n• Email & Tech: Bulk Email Verifier ($0.95/1K), Website Contact & Tech Enricher\n• Social: Instagram Email/Followers/Following/Comments (no login), TikTok, YouTube, Skool\n• Real Estate & E-Commerce: Dubizzle UAE, Zillow, Realtor, Amazon, Trustpilot\n• Developer & AI: GitHub OSINT, Web Crawler, MarkItDown\nOpen /actors.html to search all 50." },
      { keywords: ['instagram', 'insta', 'ig scraper', 'ig follower'],
        reply: "All Instagram Actors run cookie-free with no login/ban risk: Email & Phone Scraper (4.7K+ users), Followers, Following, Posts, and Comments. See /actors.html." },
      { keywords: ['tiktok', 'tik tok'],
        reply: "TikTok Profile Scraper (750+ users, 5.0★, $2/1K) pulls creator emails, phones, bios, and engagement stats. See /tiktok-scraper.html." },
      { keywords: ['email verif', 'verify email', 'email list', 'smtp', 'catch-all', 'catch all'],
        reply: "Bulk Email Verifier (950+ users, 4.97★, from $0.95/1K) runs 7-layer SMTP probing, MX lookup, disposable and catch-all checks. See /email-verifier.html." },
      { keywords: ['google maps', 'gmaps', 'maps scraper', 'places scraper'],
        reply: "Google Maps Scraper pulls business names, phones, websites, ratings, reviews, and optional email enrichment. See /google-maps-scraper.html." },
      { keywords: ['csv', 'sample', 'demo', 'example'],
        reply: "Free 25-row sample CSV datasets are hosted on GitHub at github.com/mk1995/datafusionx-weekly-data-drops." },
      { keywords: ['mcp', 'claude', 'cursor', 'ai agent', 'n8n', 'clay', 'vector db'],
        reply: "Every Actor works with n8n, Make, Clay, and Claude/Cursor via Apify MCP: https://mcp.apify.com/?tools=devil_port369-owner/<actor-slug>." },
      { keywords: ['price', 'pricing', 'cost', 'quote', 'how much', 'budget', 'rate'],
        reply: "All 50 public Actors are pay-per-event with no monthly rental. Custom builds typically start around $250–$500 for simple scrapers up to $2,000–$5,000+ for multi-actor pipelines." },
      { keywords: ['contact', 'reach you', 'whatsapp', 'linkedin', 'talk to manoj', 'get in touch', 'hire'],
        reply: "Use the intake form on this page or open https://mk1995.github.io/contact/ for a direct reply from Manoj Karki." },
      { keywords: ['thank', 'thanks', 'thx'], reply: "Anytime! Scroll down to the intake form or browse /actors.html." },
      { keywords: ['bye', 'goodbye', 'see you'], reply: "Take care! Come back anytime." }
    ];

    function findReply(rawText) {
      const lower = ' ' + rawText.toLowerCase().trim() + ' ';
      for (const entry of knowledgeBase) {
        if (entry.match && entry.match(lower.trim())) return entry.reply;
        if (entry.keywords.some((kw) => lower.includes(kw))) return entry.reply;
      }
      return "Good question — ask about a specific scraper (Google LSA, Thumbtack, Yelp, Instagram, Email Verifier, Real Estate), MCP setup, or drop your specs in the intake form for a direct reply from Manoj.";
    }

    function handleUserMessage() {
      const text = chatInput.value.trim();
      if (!text) return;
      const userMsg = document.createElement('div');
      userMsg.className = 'msg msg-user';
      userMsg.textContent = text;
      chatMessages.appendChild(userMsg);
      chatInput.value = '';
      chatMessages.scrollTop = chatMessages.scrollHeight;

      setTimeout(() => {
        const aiMsg = document.createElement('div');
        aiMsg.className = 'msg msg-ai';
        aiMsg.style.whiteSpace = 'pre-line';
        aiMsg.textContent = findReply(text);
        chatMessages.appendChild(aiMsg);
        chatMessages.scrollTop = chatMessages.scrollHeight;
      }, 350);
    }

    chatSendBtn.addEventListener('click', handleUserMessage);
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.isComposing) {
        e.preventDefault();
        handleUserMessage();
      }
    });
  }

  // Auto year
  const yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  // Mobile drawer
  const menuOpen = document.getElementById('menuOpen');
  const mobileDrawer = document.getElementById('mobileDrawer');
  const drawerOverlay = document.getElementById('drawerOverlay');

  function openMenu() {
    if (mobileDrawer) mobileDrawer.classList.add('open');
    if (drawerOverlay) drawerOverlay.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
  function closeMenu() {
    if (mobileDrawer) mobileDrawer.classList.remove('open');
    if (drawerOverlay) drawerOverlay.classList.remove('open');
    document.body.style.overflow = '';
  }
  if (menuOpen) {
    menuOpen.addEventListener('click', () => {
      if (mobileDrawer && mobileDrawer.classList.contains('open')) closeMenu();
      else openMenu();
    });
  }
  if (drawerOverlay) drawerOverlay.addEventListener('click', closeMenu);
  document.querySelectorAll('.mobile-drawer a').forEach((link) => link.addEventListener('click', closeMenu));
});
