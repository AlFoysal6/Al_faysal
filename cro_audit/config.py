CATEGORY_WEIGHTS = {
    "hero_section":           0.14,
    "trust_proof":            0.12,
    "product_presentation":   0.12,
    "cta_optimization":       0.12,
    "mobile_experience":      0.10,
    "copywriting":            0.10,
    "checkout_friction":      0.10,
    "page_speed":             0.08,
    "seo_metadata":           0.06,
    "navigation_distraction": 0.06,
}

GRADE_THRESHOLDS = {"A": 90, "B": 75, "C": 60, "D": 45, "F": 0}

GRADE_COLORS = {
    "A": "#198754",
    "B": "#40afcc",
    "C": "#ffc107",
    "D": "#fd7e14",
    "F": "#dc3545",
}

MAX_CONTENT_LENGTH = 150_000
REQUEST_TIMEOUT = 15
AI_MAX_TOKENS = 2048
ANTHROPIC_MODEL = "claude-sonnet-4-6"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

CATEGORY_ICONS = {
    "page_speed":             "bi-speedometer2",
    "hero_section":           "bi-layout-text-window-reverse",
    "trust_proof":            "bi-shield-check",
    "product_presentation":   "bi-bag",
    "cta_optimization":       "bi-cursor-fill",
    "mobile_experience":      "bi-phone",
    "copywriting":            "bi-chat-quote",
    "checkout_friction":      "bi-cart-check",
    "seo_metadata":           "bi-search",
    "navigation_distraction": "bi-signpost-split",
}

CATEGORY_LABELS = {
    "page_speed":             "Page Speed",
    "hero_section":           "Hero Section",
    "trust_proof":            "Trust & Social Proof",
    "product_presentation":   "Product Presentation",
    "cta_optimization":       "CTA Optimization",
    "mobile_experience":      "Mobile Experience",
    "copywriting":            "Copywriting & Messaging",
    "checkout_friction":      "Checkout & Friction",
    "seo_metadata":           "SEO & Metadata",
    "navigation_distraction": "Navigation & Distraction",
}
