# SERP Command

Multi-website Google SEO agent dashboard. 10 agents per site, focused
**only on Google organic ranking** (no ChatGPT/Perplexity/AI-answer-engine
agents).

## 10 Agents

| # | Agent | Kaam |
|---|-------|------|
| 1 | Keyword Research | 30 Google keyword ideas + intent + difficulty |
| 2 | Content Strategy | 4-week SEO content calendar |
| 3 | On-Page Audit | Title/meta/headings check, live page fetch |
| 4 | Meta Optimizer | Title tag & meta description variants |
| 5 | Content Writer | Full SEO blog article |
| 6 | Technical SEO | robots.txt, sitemap, HTTPS, speed check |
| 7 | Competitor Analysis | Real Google top-10 comparison |
| 8 | Backlink Prospector | Real backlink opportunities via Google |
| 9 | Outreach Email | Backlink outreach email draft |
| 10 | Rank Tracker | Live Google position per keyword |

Agents 7, 8, 10 use **real live Google data** via SerpAPI. Without a
SerpAPI key they still run using Claude's general knowledge, just not
live-verified.

---

## 1. Local mein chalana (test karne ke liye)

```bash
cd seo-dashboard
pip install -r requirements.txt

# API key set karein
export ANTHROPIC_API_KEY=sk-ant-...
export SERPAPI_KEY=...   # optional

python app.py
```

Browser mein kholein: `http://localhost:5000`

---

## 2. Online deploy karna (Render — free, sabse aasan)

1. Is `seo-dashboard` folder ko GitHub pe ek naye repo mein push karein
2. [render.com](https://render.com) pe account banayein (free)
3. **New → Web Service** → apna GitHub repo select karein
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. **Environment** tab mein jaake ye variables add karein:
   - `ANTHROPIC_API_KEY` = apni key
   - `SERPAPI_KEY` = apni key (optional)
6. **Deploy** dabayein. 2-3 minute mein aapko ek live URL milega
   (jaise `https://serp-command.onrender.com`)

### Railway pe deploy (alternative)
1. [railway.app](https://railway.app) pe **New Project → Deploy from GitHub**
2. Variables tab mein `ANTHROPIC_API_KEY` aur `SERPAPI_KEY` add karein
3. Railway khud `Procfile` detect kar ke deploy kar dega

> **Note:** Free plan pe SQLite database service restart hone par reset ho
> sakti hai. Agar sites permanently save rakhni hain, Render/Railway ka
> free **PostgreSQL add-on** attach karke `app.py` mein DB connection
> swap kar lein — bata dein to woh bhi bana deta hoon.

---

## 3. API keys kahan se milein

- **Anthropic (zaroori):** [console.anthropic.com](https://console.anthropic.com) → API Keys
- **SerpAPI (optional, real Google data ke liye):** [serpapi.com](https://serpapi.com) → free 100 searches/month

---

## Kaise use karein

1. Dashboard khol kar **"+ Add Website"** dabayein
2. Site ka naam, URL, niche, aur target keywords daalein
3. Site card pe click karein → 10 agent tiles dikhengi
4. Jis agent ko chalana hai us pe click karein — result neeche panel mein aayega
5. Jitni websites chahें utni add kar sakte hain, har ek independently track hoti hai
