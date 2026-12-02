"""Demo app pinned to model IDs that were removed in November 2026."""

CHAT_MODEL = "gpt-4o"
REASONING_MODEL = "o3"
FALLBACK_MODEL = "gpt-5-mini"
LEGACY_CLAUDE = "claude-sonnet-4-5-20250929"


def build_client():
    return {"chat": CHAT_MODEL, "reasoning": REASONING_MODEL}
