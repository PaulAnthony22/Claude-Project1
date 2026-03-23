"""
Configuration for the Passive Income Automation Bot.
Edit niches.json to add your own affiliate products and keywords.
"""
import os
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
SCHEDULE_INTERVAL_HOURS = int(os.getenv("SCHEDULE_INTERVAL_HOURS", "6"))
MAX_ARTICLES_PER_RUN = int(os.getenv("MAX_ARTICLES_PER_RUN", "3"))
DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", "5000"))

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
NICHES_FILE = DATA_DIR / "niches.json"
CONTENT_LOG_FILE = DATA_DIR / "content_log.json"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Default niches — edit niches.json after first run to customize
DEFAULT_NICHES = [
    {
        "name": "Home Office Setup",
        "description": "Products for remote workers and home office setups",
        "affiliate_program": "Amazon Associates",
        "commission_rate": 0.04,
        "avg_product_price": 150,
        "keywords": [
            "best ergonomic chair for home office",
            "standing desk reviews",
            "home office monitor arm",
            "noise cancelling headphones for work",
            "best webcam for remote meetings",
        ],
        "products": [
            {"name": "ErgoChair Pro", "price": 499, "url": "https://example.com/chair"},
            {"name": "FlexiSpot Standing Desk", "price": 349, "url": "https://example.com/desk"},
            {"name": "Logitech C920 Webcam", "price": 79, "url": "https://example.com/webcam"},
        ],
    },
    {
        "name": "Personal Finance Tools",
        "description": "Apps and tools for budgeting, investing, and saving",
        "affiliate_program": "FinanceHub",
        "commission_rate": 0.30,
        "avg_product_price": 99,
        "keywords": [
            "best budgeting app 2026",
            "YNAB vs Mint review",
            "robo advisor comparison",
            "best credit cards for cashback",
            "how to start investing with $1000",
        ],
        "products": [
            {"name": "YNAB", "price": 99, "url": "https://ynab.com"},
            {"name": "Betterment", "price": 0, "url": "https://betterment.com"},
            {"name": "Acorns", "price": 36, "url": "https://acorns.com"},
        ],
    },
    {
        "name": "AI Productivity Tools",
        "description": "AI-powered software for productivity and automation",
        "affiliate_program": "SaaS Affiliates",
        "commission_rate": 0.25,
        "avg_product_price": 200,
        "keywords": [
            "best AI writing tools 2026",
            "ChatGPT alternatives for business",
            "AI tools for content creators",
            "best AI code assistant",
            "AI automation tools for small business",
        ],
        "products": [
            {"name": "Notion AI", "price": 192, "url": "https://notion.so"},
            {"name": "Jasper AI", "price": 468, "url": "https://jasper.ai"},
            {"name": "Copy.ai", "price": 228, "url": "https://copy.ai"},
        ],
    },
]


def load_niches() -> list[dict]:
    if NICHES_FILE.exists():
        with open(NICHES_FILE) as f:
            return json.load(f)
    # First run: save defaults
    with open(NICHES_FILE, "w") as f:
        json.dump(DEFAULT_NICHES, f, indent=2)
    return DEFAULT_NICHES


def load_content_log() -> list[dict]:
    if CONTENT_LOG_FILE.exists():
        with open(CONTENT_LOG_FILE) as f:
            return json.load(f)
    return []


def save_content_log(log: list[dict]):
    with open(CONTENT_LOG_FILE, "w") as f:
        json.dump(log, f, indent=2, default=str)
