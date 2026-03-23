# 💰 Passive Income Automation Bot

An AI-powered affiliate content engine that generates SEO-optimized blog posts while you sleep. Built with Claude (Anthropic) and Python.

## How It Makes Money

1. **Claude writes high-quality affiliate content** — product reviews, comparisons, "best of" listicles
2. **You publish the articles** on your blog/site (WordPress, Ghost, etc.)
3. **Google ranks the content** — targeting long-tail keywords with commercial intent
4. **Readers click affiliate links** → you earn commissions 24/7

## Features

- **Automated content generation** on a configurable schedule (default: every 6 hours)
- **3 pre-configured niches**: Home Office, Personal Finance, AI Tools (fully customizable)
- **SEO-optimized structure**: H1/H2/H3, FAQ sections, featured snippet optimization
- **Revenue tracking dashboard** at `localhost:5000`
- **Affiliate link placeholders** ready to replace with your real links
- **Duplicate prevention** — tracks used keywords to avoid repetition
- **Cost-optimized** — uses Claude Haiku for bulk generation (10× cheaper, still high quality)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up your API key
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 3. Generate your first batch of articles
python main.py --once

# 4. Start full automation (scheduler + dashboard)
python main.py
```

## Commands

| Command | Description |
|---|---|
| `python main.py` | Full mode: scheduler + dashboard |
| `python main.py --once` | Generate one batch and exit |
| `python main.py --dashboard` | Dashboard only (view stats) |
| `python main.py --status` | Print stats to terminal |

## Configuration

### Environment Variables (`.env`)

```bash
ANTHROPIC_API_KEY=your_key_here
SCHEDULE_INTERVAL_HOURS=6     # How often to generate content
MAX_ARTICLES_PER_RUN=3        # Articles per run
DASHBOARD_PORT=5000           # Dashboard port
```

### Adding Your Own Niches (`data/niches.json`)

Edit after first run (file is auto-created):

```json
[
  {
    "name": "Your Niche",
    "description": "What products you promote",
    "affiliate_program": "Amazon Associates",
    "commission_rate": 0.04,
    "avg_product_price": 200,
    "keywords": [
      "best product for X",
      "product A vs product B review",
      "how to choose the right X"
    ],
    "products": [
      {"name": "Product Name", "price": 99, "url": "https://your-affiliate-link.com"}
    ]
  }
]
```

## Revenue Estimates

Revenue estimates in the dashboard are **conservative projections** based on:
- 50 monthly clicks per article (low estimate for new articles)
- Commission rate × average product price
- Real results vary widely based on your domain authority, SEO work, and niche

Typical affiliate content sites see **£500–£5,000/month** after 6–12 months of consistent publishing.

## Publishing Your Content

Generated articles are saved as Markdown in `output/<niche>/`. To publish:

1. **WordPress**: Use a Markdown plugin or paste into block editor
2. **Ghost**: Supports Markdown natively
3. **Webflow/Squarespace**: Copy into rich text editor
4. **Static sites (Hugo/Gatsby)**: Drop .md files directly into content folder

Replace `[AFFILIATE_LINK]` placeholders with your real affiliate URLs before publishing.

## File Structure

```
├── main.py           # Entry point & CLI
├── content_gen.py    # Claude content generation
├── scheduler.py      # APScheduler automation
├── dashboard.py      # Flask web dashboard
├── config.py         # Configuration & data helpers
├── data/
│   ├── niches.json   # Your niches & keywords (edit this!)
│   └── content_log.json  # Generated article log
└── output/           # Generated Markdown articles
    ├── Home_Office_Setup/
    ├── Personal_Finance_Tools/
    └── AI_Productivity_Tools/
```

## Cost Estimate

- Each article uses ~2,000–4,000 tokens (input + output)
- At Claude Haiku 4.5 pricing: ~$0.002–$0.01 per article (10–15× cheaper than Opus)
- 3 articles/run × 4 runs/day = ~$0.02–$0.12/day in API costs
- Well within range once articles start earning commissions
