"""
Claude-powered SEO content generator.
Generates affiliate blog posts, product reviews, and comparison articles.
Uses streaming + adaptive thinking for high-quality, monetizable content.
"""
import anthropic
import json
import random
import re
from datetime import datetime
from pathlib import Path

import config


def _build_system_prompt() -> str:
    return """You are an expert affiliate content marketer and SEO writer with 10+ years of experience.
You write engaging, helpful, and honest product reviews and comparison articles that rank well on Google.

Your writing style:
- Conversational yet authoritative
- Data-driven with specific details and examples
- Balanced (mention pros and cons honestly)
- Optimized for featured snippets and long-tail keywords
- Naturally incorporates affiliate links without being pushy

Always structure articles with:
1. A compelling H1 title with the target keyword
2. A clear introduction (hook + what they'll learn)
3. Organized sections with H2/H3 headers
4. Honest product recommendations with reasons
5. A clear conclusion with a call-to-action
6. FAQ section (good for voice search + featured snippets)

Output valid Markdown."""


def _build_article_prompt(niche: dict, keyword: str) -> str:
    products_str = json.dumps(niche["products"], indent=2)
    return f"""Write a comprehensive, SEO-optimized affiliate blog post targeting this keyword:

**Target Keyword:** "{keyword}"

**Niche:** {niche["name"]}
**Niche Description:** {niche["description"]}
**Affiliate Program:** {niche["affiliate_program"]} ({niche["commission_rate"]*100:.0f}% commission)

**Products to Review/Mention:**
{products_str}

Requirements:
- 1,200–1,800 words (enough to rank, not padded)
- Include the target keyword in the title, first paragraph, and 2–3 subheadings naturally
- Add [AFFILIATE_LINK] placeholder after each product mention where a real link would go
- Include a comparison table if reviewing 3+ products
- Add 5 FAQ questions at the end with answers
- Write the current year as 2025 where relevant

Write the full article now:"""


def generate_article(niche: dict, keyword: str) -> dict:
    """
    Generate a monetizable affiliate article using Claude with adaptive thinking.
    Returns a dict with the article content and metadata.
    """
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    print(f"  Generating: '{keyword}' in niche '{niche['name']}'...")

    # Use streaming for long articles — prevents timeout
    full_text = ""
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=_build_system_prompt(),
        messages=[
            {"role": "user", "content": _build_article_prompt(niche, keyword)}
        ],
    ) as stream:
        for event in stream:
            if (
                event.type == "content_block_delta"
                and event.delta.type == "text_delta"
            ):
                full_text += event.delta.text

        final_msg = stream.get_final_message()
        usage = final_msg.usage

    # Extract title from first H1
    title_match = re.search(r"^#\s+(.+)$", full_text, re.MULTILINE)
    title = title_match.group(1) if title_match else keyword.title()

    # Estimate word count
    word_count = len(full_text.split())

    # Estimate affiliate link opportunities
    link_count = full_text.count("[AFFILIATE_LINK]")

    # Estimate monthly revenue potential
    avg_cpc = 1.5  # Rough avg CPC for affiliate keywords ($)
    estimated_monthly_clicks = 50  # Conservative for a new article
    estimated_monthly_revenue = (
        estimated_monthly_clicks
        * (niche["commission_rate"])
        * niche["avg_product_price"]
    )

    timestamp = datetime.now()
    slug = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")
    filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{slug[:50]}.md"
    output_path = config.OUTPUT_DIR / niche["name"].replace(" ", "_") / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write markdown file
    with open(output_path, "w") as f:
        f.write(f"<!-- Niche: {niche['name']} | Keyword: {keyword} -->\n")
        f.write(f"<!-- Generated: {timestamp.isoformat()} -->\n")
        f.write(f"<!-- Affiliate Program: {niche['affiliate_program']} -->\n\n")
        f.write(full_text)

    result = {
        "id": f"{timestamp.strftime('%Y%m%d%H%M%S')}_{random.randint(1000,9999)}",
        "title": title,
        "keyword": keyword,
        "niche": niche["name"],
        "affiliate_program": niche["affiliate_program"],
        "commission_rate": niche["commission_rate"],
        "word_count": word_count,
        "affiliate_links": link_count,
        "estimated_monthly_revenue": round(estimated_monthly_revenue, 2),
        "file_path": str(output_path),
        "generated_at": timestamp.isoformat(),
        "tokens_used": {
            "input": usage.input_tokens,
            "output": usage.output_tokens,
        },
        "status": "generated",
    }

    print(f"  Done: '{title}' ({word_count} words, {link_count} affiliate links)")
    print(f"  Saved: {output_path}")
    return result


def generate_batch(niches: list[dict], max_articles: int = 3) -> list[dict]:
    """
    Generate a batch of articles across all niches.
    Rotates through niches and picks unused keywords first.
    """
    content_log = config.load_content_log()
    used_keywords = {entry["keyword"] for entry in content_log}

    # Build queue: unused keywords first, then rotate
    queue = []
    for niche in niches:
        for keyword in niche["keywords"]:
            if keyword not in used_keywords:
                queue.append((niche, keyword))

    # If all keywords used, pick random ones to refresh
    if not queue:
        print("  All keywords used — refreshing with random picks...")
        for niche in niches:
            keyword = random.choice(niche["keywords"])
            queue.append((niche, keyword))

    random.shuffle(queue)
    results = []

    for niche, keyword in queue[:max_articles]:
        try:
            article = generate_article(niche, keyword)
            results.append(article)
        except anthropic.APIError as e:
            print(f"  API error for '{keyword}': {e}")
        except Exception as e:
            print(f"  Unexpected error for '{keyword}': {e}")

    return results
