"""
Flask web dashboard for the Passive Income Bot.
Shows generated articles, revenue estimates, and niche performance.
Run separately from the scheduler (or together via main.py --dashboard).
"""
import json
import threading
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template_string, jsonify

import config

app = Flask(__name__)

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Passive Income Bot — Dashboard</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #0f172a; color: #e2e8f0; min-height: 100vh; }
  .header { background: linear-gradient(135deg, #1e40af, #7c3aed);
            padding: 24px 32px; display: flex; align-items: center; gap: 16px; }
  .header h1 { font-size: 1.5rem; font-weight: 700; }
  .header .subtitle { font-size: 0.875rem; opacity: 0.8; margin-top: 2px; }
  .badge { background: rgba(255,255,255,0.2); padding: 4px 12px;
           border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
  .badge.live { background: #16a34a; animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.7} }
  .container { max-width: 1200px; margin: 0 auto; padding: 32px; }
  .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 16px; margin-bottom: 32px; }
  .stat-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px;
               padding: 20px; }
  .stat-card .label { font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;
                      letter-spacing: 0.05em; margin-bottom: 8px; }
  .stat-card .value { font-size: 2rem; font-weight: 700; color: #f1f5f9; }
  .stat-card .value.green { color: #4ade80; }
  .stat-card .value.blue { color: #60a5fa; }
  .stat-card .value.purple { color: #a78bfa; }
  .stat-card .sub { font-size: 0.75rem; color: #64748b; margin-top: 4px; }
  .section-title { font-size: 1.125rem; font-weight: 600; color: #f1f5f9;
                   margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }
  .table-wrap { background: #1e293b; border: 1px solid #334155; border-radius: 12px;
                overflow: hidden; margin-bottom: 32px; }
  table { width: 100%; border-collapse: collapse; }
  th { background: #0f172a; padding: 12px 16px; text-align: left;
       font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }
  td { padding: 12px 16px; border-top: 1px solid #1e293b;
       font-size: 0.875rem; color: #cbd5e1; }
  tr:hover td { background: #273449; }
  .niche-tag { display: inline-block; padding: 2px 10px; border-radius: 20px;
               font-size: 0.7rem; font-weight: 600; background: #1e40af; color: #bfdbfe; }
  .revenue { color: #4ade80; font-weight: 600; }
  .links-count { color: #a78bfa; }
  .empty { text-align: center; padding: 48px; color: #475569; }
  .niche-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 16px; margin-bottom: 32px; }
  .niche-card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; }
  .niche-card h3 { font-size: 0.875rem; font-weight: 600; color: #f1f5f9; margin-bottom: 8px; }
  .niche-card .program { font-size: 0.75rem; color: #64748b; margin-bottom: 12px; }
  .niche-stats { display: flex; gap: 16px; }
  .niche-stat { flex: 1; }
  .niche-stat .ns-label { font-size: 0.7rem; color: #64748b; margin-bottom: 4px; }
  .niche-stat .ns-value { font-size: 1.25rem; font-weight: 700; color: #e2e8f0; }
  .refresh-note { font-size: 0.75rem; color: #475569; text-align: right; margin-top: 8px; }
  .keyword-list { margin-top: 8px; }
  .kw { display: inline-block; margin: 2px 4px 2px 0; padding: 2px 8px;
        background: #0f172a; border-radius: 4px; font-size: 0.7rem; color: #94a3b8; }
</style>
</head>
<body>
<div class="header">
  <div>
    <h1>💰 Passive Income Bot</h1>
    <div class="subtitle">Claude-powered affiliate content automation</div>
  </div>
  <div class="badge live">● LIVE</div>
</div>

<div class="container">

  <div class="stats-grid">
    <div class="stat-card">
      <div class="label">Total Articles</div>
      <div class="value blue">{{ stats.total_articles }}</div>
      <div class="sub">across {{ stats.total_niches }} niches</div>
    </div>
    <div class="stat-card">
      <div class="label">Est. Monthly Revenue</div>
      <div class="value green">${{ "%.2f"|format(stats.total_monthly_revenue) }}</div>
      <div class="sub">conservative estimate</div>
    </div>
    <div class="stat-card">
      <div class="label">Est. Annual Revenue</div>
      <div class="value green">${{ "%.0f"|format(stats.total_monthly_revenue * 12) }}</div>
      <div class="sub">if maintained</div>
    </div>
    <div class="stat-card">
      <div class="label">Affiliate Link Slots</div>
      <div class="value purple">{{ stats.total_links }}</div>
      <div class="sub">monetization opportunities</div>
    </div>
    <div class="stat-card">
      <div class="label">Total Words Written</div>
      <div class="value">{{ "{:,}".format(stats.total_words) }}</div>
      <div class="sub">SEO-optimized content</div>
    </div>
    <div class="stat-card">
      <div class="label">Avg Revenue / Article</div>
      <div class="value green">
        ${{ "%.2f"|format(stats.avg_revenue_per_article) }}<span style="font-size:1rem">/mo</span>
      </div>
      <div class="sub">growing as articles rank</div>
    </div>
  </div>

  <div class="section-title">📊 Niche Performance</div>
  <div class="niche-grid">
    {% for niche in niche_stats %}
    <div class="niche-card">
      <h3>{{ niche.name }}</h3>
      <div class="program">{{ niche.affiliate_program }} • {{ (niche.commission_rate*100)|int }}% commission</div>
      <div class="niche-stats">
        <div class="niche-stat">
          <div class="ns-label">Articles</div>
          <div class="ns-value" style="color:#60a5fa">{{ niche.article_count }}</div>
        </div>
        <div class="niche-stat">
          <div class="ns-label">Est. Monthly</div>
          <div class="ns-value" style="color:#4ade80">${{ "%.2f"|format(niche.monthly_revenue) }}</div>
        </div>
        <div class="niche-stat">
          <div class="ns-label">Link Slots</div>
          <div class="ns-value" style="color:#a78bfa">{{ niche.links }}</div>
        </div>
      </div>
      <div class="keyword-list">
        {% for kw in niche.top_keywords[:3] %}
        <span class="kw">{{ kw }}</span>
        {% endfor %}
      </div>
    </div>
    {% endfor %}
    {% if not niche_stats %}
    <div class="empty">No articles yet. Run the bot to start generating!</div>
    {% endif %}
  </div>

  <div class="section-title">📝 Generated Articles</div>
  <div class="table-wrap">
    {% if articles %}
    <table>
      <thead>
        <tr>
          <th>Article</th>
          <th>Niche</th>
          <th>Words</th>
          <th>Links</th>
          <th>Est. Monthly</th>
          <th>Generated</th>
        </tr>
      </thead>
      <tbody>
        {% for a in articles %}
        <tr>
          <td>{{ a.title }}</td>
          <td><span class="niche-tag">{{ a.niche }}</span></td>
          <td>{{ "{:,}".format(a.word_count) }}</td>
          <td class="links-count">{{ a.affiliate_links }}</td>
          <td class="revenue">${{ "%.2f"|format(a.estimated_monthly_revenue) }}</td>
          <td>{{ a.generated_at[:10] }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <div class="empty">
      <div style="font-size:2rem;margin-bottom:12px">🚀</div>
      <div>No articles yet. Run <code style="background:#0f172a;padding:2px 8px;border-radius:4px">python main.py --once</code> to generate your first batch.</div>
    </div>
    {% endif %}
  </div>

  <div class="refresh-note">Dashboard auto-refreshes every 60s • Revenue estimates are conservative projections</div>

</div>
<script>setTimeout(() => location.reload(), 60000);</script>
</body>
</html>
"""


def _compute_stats(log: list[dict], niches: list[dict]) -> tuple[dict, list[dict]]:
    stats = {
        "total_articles": len(log),
        "total_niches": len(set(a["niche"] for a in log)) if log else 0,
        "total_monthly_revenue": sum(a["estimated_monthly_revenue"] for a in log),
        "total_links": sum(a["affiliate_links"] for a in log),
        "total_words": sum(a["word_count"] for a in log),
        "avg_revenue_per_article": (
            sum(a["estimated_monthly_revenue"] for a in log) / len(log) if log else 0
        ),
    }

    niche_map = {}
    for article in log:
        n = article["niche"]
        if n not in niche_map:
            niche_map[n] = {
                "name": n,
                "affiliate_program": article["affiliate_program"],
                "commission_rate": article["commission_rate"],
                "article_count": 0,
                "monthly_revenue": 0,
                "links": 0,
                "top_keywords": [],
            }
        niche_map[n]["article_count"] += 1
        niche_map[n]["monthly_revenue"] += article["estimated_monthly_revenue"]
        niche_map[n]["links"] += article["affiliate_links"]
        niche_map[n]["top_keywords"].append(article["keyword"])

    # Fill in niches that have no articles yet
    for niche in niches:
        if niche["name"] not in niche_map:
            niche_map[niche["name"]] = {
                "name": niche["name"],
                "affiliate_program": niche["affiliate_program"],
                "commission_rate": niche["commission_rate"],
                "article_count": 0,
                "monthly_revenue": 0,
                "links": 0,
                "top_keywords": niche["keywords"][:3],
            }

    return stats, list(niche_map.values())


@app.route("/")
def index():
    log = config.load_content_log()
    niches = config.load_niches()
    stats, niche_stats = _compute_stats(log, niches)
    articles = sorted(log, key=lambda a: a["generated_at"], reverse=True)
    return render_template_string(
        DASHBOARD_HTML,
        stats=stats,
        niche_stats=niche_stats,
        articles=articles,
    )


@app.route("/api/stats")
def api_stats():
    log = config.load_content_log()
    niches = config.load_niches()
    stats, niche_stats = _compute_stats(log, niches)
    return jsonify({"stats": stats, "niches": niche_stats, "articles": log})


def run_dashboard():
    print(f"Dashboard running at http://localhost:{config.DASHBOARD_PORT}")
    app.run(host="0.0.0.0", port=config.DASHBOARD_PORT, debug=False, use_reloader=False)


def start_dashboard_thread():
    t = threading.Thread(target=run_dashboard, daemon=True)
    t.start()
    return t
