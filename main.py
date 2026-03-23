#!/usr/bin/env python3
"""
Passive Income Automation Bot
=============================
Uses Claude to auto-generate SEO-optimized affiliate content on a schedule.
Money-making machine that runs while you sleep. 💰

Usage:
  python main.py               # Run scheduler + dashboard (full mode)
  python main.py --once        # Generate one batch and exit
  python main.py --dashboard   # Dashboard only (no scheduler)
  python main.py --status      # Show current stats and exit

Setup:
  1. cp .env.example .env
  2. Add your ANTHROPIC_API_KEY to .env
  3. Edit data/niches.json to add your affiliate programs
  4. Run: python main.py
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


def check_env():
    import config
    if not config.ANTHROPIC_API_KEY:
        print("⚠️  ANTHROPIC_API_KEY not set!")
        print("   1. Copy .env.example to .env")
        print("   2. Add your API key from https://console.anthropic.com")
        sys.exit(1)


def cmd_once():
    """Generate one batch of articles and exit."""
    check_env()
    import scheduler
    scheduler.run_generation_job()


def cmd_status():
    """Print current stats to the terminal."""
    import config
    log = config.load_content_log()
    niches = config.load_niches()

    print("\n" + "="*60)
    print("PASSIVE INCOME BOT — Status Report")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    if not log:
        print("\nNo articles generated yet. Run: python main.py --once\n")
        return

    total_revenue = sum(a["estimated_monthly_revenue"] for a in log)
    total_links = sum(a["affiliate_links"] for a in log)
    total_words = sum(a["word_count"] for a in log)

    print(f"\n📊 Overall")
    print(f"  Total Articles:         {len(log)}")
    print(f"  Total Words:            {total_words:,}")
    print(f"  Affiliate Link Slots:   {total_links}")
    print(f"  Est. Monthly Revenue:   £{total_revenue:.2f}")
    print(f"  Est. Annual Revenue:    £{total_revenue*12:.0f}")

    # Per-niche breakdown
    niche_map = {}
    for a in log:
        n = a["niche"]
        niche_map.setdefault(n, {"count": 0, "revenue": 0, "links": 0})
        niche_map[n]["count"] += 1
        niche_map[n]["revenue"] += a["estimated_monthly_revenue"]
        niche_map[n]["links"] += a["affiliate_links"]

    print(f"\n📂 By Niche")
    for name, data in niche_map.items():
        print(f"  {name}")
        print(f"    Articles: {data['count']} | Links: {data['links']} | "
              f"Est. Monthly: ${data['revenue']:.2f}")

    print(f"\n📝 Recent Articles")
    for a in sorted(log, key=lambda x: x["generated_at"], reverse=True)[:5]:
        print(f"  [{a['generated_at'][:10]}] {a['title'][:55]}")
        print(f"           Niche: {a['niche']} | "
              f"Words: {a['word_count']} | "
              f"Est: £{a['estimated_monthly_revenue']:.2f}/mo")

    print(f"\n💡 Output files: {Path('output').absolute()}")
    print(f"💡 Dashboard:    python main.py --dashboard  (then open localhost:5000)\n")


def cmd_dashboard_only():
    """Run just the dashboard."""
    import dashboard
    print("Starting dashboard only (no scheduler)...")
    dashboard.run_dashboard()


def cmd_full():
    """Run scheduler + dashboard together."""
    check_env()
    import dashboard
    import scheduler

    # Start dashboard in background thread
    dashboard.start_dashboard_thread()
    print(f"Dashboard: http://localhost:{__import__('config').DASHBOARD_PORT}\n")

    # Run scheduler (blocks)
    scheduler.start(run_now=True)


def main():
    parser = argparse.ArgumentParser(
        description="Passive Income Automation Bot — Claude-powered affiliate content engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--once", action="store_true",
                        help="Generate one batch and exit")
    parser.add_argument("--dashboard", action="store_true",
                        help="Run dashboard only (no scheduler)")
    parser.add_argument("--status", action="store_true",
                        help="Show stats and exit")

    args = parser.parse_args()

    if args.status:
        cmd_status()
    elif args.once:
        cmd_once()
    elif args.dashboard:
        cmd_dashboard_only()
    else:
        cmd_full()


if __name__ == "__main__":
    main()
