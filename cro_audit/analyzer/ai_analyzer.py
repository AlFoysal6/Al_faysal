import json
import logging
import os
import re

import anthropic

from config import AI_MAX_TOKENS, ANTHROPIC_MODEL, MAX_CONTENT_LENGTH

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System prompt (cached — stays constant across requests)
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = """You are a senior DTC e-commerce conversion rate optimization expert with 10+ years of \
experience auditing landing pages for direct-to-consumer brands across verticals including \
apparel, supplements, beauty, electronics, and home goods.

You evaluate pages with the same rigour as a top-tier CRO consultant. Your goal is to identify \
the specific problems preventing visitors from converting to customers.

You will receive:
1. Pre-computed rule-based scores and signals for 10 CRO categories
2. The raw HTML content of the landing page

Your tasks:
- Refine category scores (adjust ±20 points where rules missed nuance)
- Add 2–3 AI-detected issues the heuristic rules may have missed per category
- Add 1–2 specific, actionable recommendations with example copy/phrasing where relevant
- Identify the single highest-impact change the page owner should make immediately
- Write a concise 3–4 sentence executive summary of the page's CRO health

Focus especially on:
- Copywriting quality, emotional resonance, and value proposition clarity
- Trust signals that are present but poorly positioned
- Friction points in the purchase journey
- Mobile UX issues beyond what rules can detect
- Missed DTC-specific conversion opportunities

Respond ONLY with valid JSON. No explanations outside the JSON."""

# ---------------------------------------------------------------------------
# Response schema description (included in user prompt)
# ---------------------------------------------------------------------------

_RESPONSE_SCHEMA = """{
  "categories": {
    "<category_key>": {
      "ai_score_adjustment": <integer -20 to +20>,
      "ai_issues": ["<specific issue string>"],
      "ai_recommendations": ["<specific actionable recommendation>"],
      "ai_copy_example": "<optional: suggested copy rewrite, only for copywriting/hero_section>"
    }
  },
  "top_priority_finding": "<one sentence — the single most impactful change>",
  "executive_summary": "<3-4 sentences describing overall CRO health>"
}"""

_CATEGORY_KEYS = [
    "page_speed", "hero_section", "trust_proof", "product_presentation",
    "cta_optimization", "mobile_experience", "copywriting", "checkout_friction",
    "seo_metadata", "navigation_distraction",
]


def _build_anthropic_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY environment variable is not set. "
            "Set it to enable AI-powered analysis."
        )
    return anthropic.Anthropic(api_key=api_key)


def _build_signals_dict(rule_results: list) -> dict:
    """Extract compact signals from rule results for the AI prompt."""
    signals = {}
    for result in rule_results:
        signals[result.key] = {
            "rule_score": result.rule_score,
            "top_issues": result.issues[:3],
            "top_positives": result.positives[:2],
            "raw_signals": result.raw_signals,
        }
    return signals


def _clean_html_for_ai(page) -> str:
    """Strip script/style content, return truncated HTML."""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(page.html, "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        clean = str(soup)
        if len(clean) > MAX_CONTENT_LENGTH:
            clean = clean[:MAX_CONTENT_LENGTH] + "\n<!-- [content truncated] -->"
        return clean
    except Exception:
        return page.html[:MAX_CONTENT_LENGTH]


def _extract_json(text: str) -> dict:
    """Try to parse JSON from Claude's response, with fallback extraction."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try extracting first JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return {}


def _empty_ai_meta() -> dict:
    return {
        "categories": {},
        "top_priority_finding": "",
        "executive_summary": "",
        "ai_enhanced": False,
    }


def enhance_with_ai(page, rule_results: list) -> tuple[list, dict]:
    """
    Call Claude to enhance rule-based results.

    Returns:
        (rule_results unchanged, ai_meta dict)

    ai_meta has ai_enhanced=True on success, False on any failure.
    Rule results are never mutated here — scorer.py merges them.
    """
    try:
        client = _build_anthropic_client()
    except EnvironmentError as e:
        logger.info("AI analysis skipped: %s", e)
        return rule_results, _empty_ai_meta()

    signals = _build_signals_dict(rule_results)
    clean_html = _clean_html_for_ai(page)

    user_content = (
        f"Page URL: {page.url}\n\n"
        f"Rule-based pre-scores and signals:\n"
        f"{json.dumps(signals, indent=2)}\n\n"
        f"Page HTML content:\n"
        f"<html_content>\n{clean_html}\n</html_content>\n\n"
        f"Respond with JSON matching this exact schema:\n{_RESPONSE_SCHEMA}\n\n"
        f"Valid category keys: {json.dumps(_CATEGORY_KEYS)}"
    )

    try:
        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=AI_MAX_TOKENS,
            system=[
                {
                    "type": "text",
                    "text": _SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_content}],
            extra_headers={"anthropic-beta": "prompt-caching-2024-07-31"},
        )

        raw_text = response.content[0].text
        parsed = _extract_json(raw_text)

        if not parsed or "categories" not in parsed:
            logger.warning("AI returned unexpected JSON structure; falling back to rule-only")
            return rule_results, _empty_ai_meta()

        ai_meta = {
            "categories": parsed.get("categories", {}),
            "top_priority_finding": parsed.get("top_priority_finding", ""),
            "executive_summary": parsed.get("executive_summary", ""),
            "ai_enhanced": True,
        }
        return rule_results, ai_meta

    except anthropic.RateLimitError:
        logger.warning("Anthropic rate limit hit — running in rule-only mode")
    except anthropic.APIConnectionError:
        logger.warning("Anthropic API unreachable — running in rule-only mode")
    except anthropic.APIStatusError as exc:
        logger.warning("Anthropic API error %s — running in rule-only mode", exc.status_code)
    except Exception as exc:
        logger.warning("Unexpected AI error (%s) — running in rule-only mode", type(exc).__name__)

    return rule_results, _empty_ai_meta()
