import logging
import os
import sys
from urllib.parse import urlparse

from flask import Flask, render_template, request, jsonify

# Ensure the cro_audit directory is on the path when run from any CWD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analyzer.scraper import fetch_page
from analyzer.rule_engine import run_all_checks
from analyzer.ai_analyzer import enhance_with_ai
from analyzer.scorer import compute_final_score

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "cro-audit-dev-key-change-in-prod")


def _normalise_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    return raw


def _validate_url(url: str) -> str | None:
    """Return error string if invalid, else None."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return "URL must start with http:// or https://"
    if not parsed.netloc or "." not in parsed.netloc:
        return "Please enter a valid URL including the domain (e.g. https://example.com)"
    return None


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/audit", methods=["POST"])
def audit():
    raw_url = request.form.get("url", "").strip()
    if not raw_url:
        return render_template("index.html", error="Please enter a URL to audit.")

    url = _normalise_url(raw_url)
    error = _validate_url(url)
    if error:
        return render_template("index.html", error=error)

    logger.info("Starting audit for: %s", url)

    # 1. Fetch page
    page = fetch_page(url)
    if page.error:
        return render_template("index.html", error=page.error)

    # 2. Rule-based checks
    rule_results = run_all_checks(page)

    # 3. AI enhancement (gracefully degrades if no API key)
    rule_results, ai_meta = enhance_with_ai(page, rule_results)

    # 4. Compute final scored report
    report = compute_final_score(rule_results, ai_meta, page)

    logger.info(
        "Audit complete — score: %.1f (%s), AI enhanced: %s",
        report.overall_score,
        report.letter_grade,
        report.ai_enhanced,
    )

    return render_template("report.html", report=report)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
