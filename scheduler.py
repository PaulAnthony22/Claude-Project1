"""
Automation scheduler for the Passive Income Bot.
Runs content generation on a configurable interval using APScheduler.
Logs all generated content to data/content_log.json.
"""
import signal
import sys
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

import config
import content_gen


def run_generation_job():
    """Main job: generate a batch of articles and save to log."""
    print(f"\n{'='*60}")
    print(f"PASSIVE INCOME BOT — Content Generation Run")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    if not config.ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")
        return

    niches = config.load_niches()
    print(f"Loaded {len(niches)} niches with {sum(len(n['keywords']) for n in niches)} keywords")
    print(f"Generating up to {config.MAX_ARTICLES_PER_RUN} articles...\n")

    new_articles = content_gen.generate_batch(niches, config.MAX_ARTICLES_PER_RUN)

    if new_articles:
        # Append to content log
        log = config.load_content_log()
        log.extend(new_articles)
        config.save_content_log(log)

        total_revenue = sum(a["estimated_monthly_revenue"] for a in new_articles)
        total_links = sum(a["affiliate_links"] for a in new_articles)

        print(f"\n{'─'*60}")
        print(f"Run complete: {len(new_articles)} articles generated")
        print(f"  Total affiliate link slots: {total_links}")
        print(f"  Est. monthly revenue (new articles): ${total_revenue:.2f}")

        all_revenue = sum(a["estimated_monthly_revenue"] for a in log)
        print(f"  Est. monthly revenue (all {len(log)} articles): ${all_revenue:.2f}/mo")
        print(f"{'─'*60}")
    else:
        print("No articles generated this run.")

    print(f"Next run in {config.SCHEDULE_INTERVAL_HOURS} hour(s)\n")


def start(run_now: bool = True):
    """Start the scheduler. Optionally run immediately on launch."""
    scheduler = BlockingScheduler(timezone="UTC")

    scheduler.add_job(
        run_generation_job,
        trigger=IntervalTrigger(hours=config.SCHEDULE_INTERVAL_HOURS),
        id="content_generation",
        name="Affiliate Content Generation",
        next_run_time=datetime.utcnow() if run_now else None,
    )

    def _shutdown(signum, frame):
        print("\nShutting down scheduler...")
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    print(f"Passive Income Bot scheduler started.")
    print(f"Schedule: every {config.SCHEDULE_INTERVAL_HOURS} hour(s)")
    print(f"Max articles per run: {config.MAX_ARTICLES_PER_RUN}")
    print(f"Output directory: {config.OUTPUT_DIR.absolute()}")
    print("Press Ctrl+C to stop.\n")

    scheduler.start()
