#!/usr/bin/env python3
"""deprecated-model-check: find LLM model IDs in your repo that providers
have already deprecated or removed, before an SDK upgrade breaks you.

Scans code, config and docs for known-deprecated model IDs and prints a
file:line table. Exit code 1 when anything is found (CI-ready), 0 when
clean, 2 on error. Stdlib only, no API key, no network.

The bundled deprecation list is sourced, not guessed:
- Cline v4.1.28 (2026-11-27) removed deprecated IDs from its catalog:
  gpt-4o, gpt-4.1, gpt-5, gpt-5-mini, gpt-5.1, gpt-5.3-codex, o3, o3-pro;
  gpt-5.3-codex-spark is no longer listed for ChatGPT subscriptions.
- Pydantic AI v2.77.0 (2026-11-27) added DeprecatedModelWarning for
  requests targeting deprecated Anthropic or OpenAI models.
- Claude Sonnet 4.5 (claude-sonnet-4-5-20250929 and the
  claude-sonnet-4-5 alias) retired on the Claude API 2026-11-30;
  Anthropic recommends claude-sonnet-5-5.
- From 2026-12-01, Gemini API requests to gemini-2.5-pro route to
  gemini-3.8-flash and gemini-2.5-flash route to gemini-3.5-flash-lite,
  billed at the new model rates: the pinned ID no longer runs the
  named model (status "rerouted").
"""
import argparse
import json
import re
import sys
from pathlib import Path

# model id -> (status, source note)
DEPRECATED = {
    "gpt-4o": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-4.1": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-5": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-5-mini": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-5.1": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-5.3-codex": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "gpt-5.3-codex-spark": ("unlisted", "no longer listed for ChatGPT subscriptions, Cline v4.1.28"),
    "o3": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "o3-pro": ("removed", "removed from Cline catalog v4.1.28, 2026-11-27"),
    "claude-sonnet-4-5": ("retired", "retired on the Claude API 2026-11-30; use claude-sonnet-5-5"),
    "claude-sonnet-4-5-20250929": ("retired", "retired on the Claude API 2026-11-30; use claude-sonnet-5-5"),
    "gemini-2.5-pro": ("rerouted", "routes to gemini-3.8-flash from 2026-12-01, billed at new rates"),
    "gemini-2.5-flash": ("rerouted", "routes to gemini-3.5-flash-lite from 2026-12-01, billed at new rates"),
}

TEXT_EXTS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml", ".toml",
    ".md", ".txt", ".env", ".cfg", ".ini", ".sh", ".rb", ".go", ".rs",
    ".java", ".php", ".html", ".xml",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_BYTES = 1_000_000


def _pattern(model_id: str) -> re.Pattern:
    # Boundary: not preceded/followed by word char, dot or hyphen, so
    # "gpt-4o-mini" does not match "gpt-4o" and "gpt-5.1" does not match "gpt-5".
    return re.compile(r"(?<![\w.\-])" + re.escape(model_id) + r"(?![\w.\-])")


PATTERNS = {mid: _pattern(mid) for mid in DEPRECATED}


def scan_file(path: Path, root: Path) -> list:
    try:
        if path.stat().st_size > MAX_BYTES:
            return []
        text = path.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError):
        return []
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for mid, pat in PATTERNS.items():
            if pat.search(line):
                status, note = DEPRECATED[mid]
                findings.append({
                    "file": str(path.relative_to(root)),
                    "line": lineno,
                    "model": mid,
                    "status": status,
                    "note": note,
                })
    return findings


def scan(root: Path) -> list:
    findings = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_EXTS and path.name != ".env":
            continue
        findings.extend(scan_file(path, root))
    findings.sort(key=lambda f: (f["file"], f["line"], f["model"]))
    return findings


def render(findings: list, root) -> str:
    lines = [f"deprecated-model-check  {root}"]
    if not findings:
        lines.append("OK: no deprecated model IDs found.")
        return "\n".join(lines)
    lines.append(f"{'File':<28} {'Line':<6} {'Model':<22} Status")
    lines.append("-" * 74)
    for f in findings:
        lines.append(f"{f['file']:<28} {f['line']:<6} {f['model']:<22} {f['status']}")
    models = sorted({f["model"] for f in findings})
    lines.append("")
    lines.append(f"{len(findings)} hit(s), {len(models)} deprecated model(s): {', '.join(models)}")
    lines.append("Fix: point each hit at a model your provider still lists;")
    lines.append("retired IDs fail, rerouted IDs silently run (and bill as) a different model.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Find deprecated LLM model IDs in a repo.")
    ap.add_argument("path", nargs="?", default=".", help="directory to scan (default: .)")
    ap.add_argument("--demo", action="store_true", help="scan the bundled demo repo")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    root = Path(__file__).parent / "examples" / "demo-repo" if args.demo else Path(args.path)
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    findings = scan(root)
    if args.json:
        print(json.dumps({"root": str(root), "findings": findings}, indent=2))
    else:
        display = "examples/demo-repo" if args.demo else str(root)
        print(render(findings, display))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
