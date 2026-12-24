#!/usr/bin/env python3
"""user-prompt-submit.py - UserPromptSubmit hook script.

Detects Vibe Coding signals (vague instructions) in the user prompt
and injects additional context prompting a vibe-detector style analysis.
Detection only; never blocks the prompt.
"""

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hook_common import (  # noqa: E402
    emit_additional_context,
    get_project_root,
    read_stdin_json,
    resolve_lang_and_root,
    resolve_project_root,
    run_failopen,
)

# (label, regex) pairs based on the vibe-detector skill detection patterns
VAGUE_PATTERNS = [
    ("subjective expression", r"いい感じ|よしなに|なんとなく|それっぽく|うまいこと|うまくやって"),
    ("subjective expression", r"\bmake it (nice|work|pretty|look good)\b|\bsomehow\b"),
    ("unclear degree", r"とりあえず動|ざっくり|適当に|少し(速く|良く)|もうちょっと"),
    ("unclear degree", r"\broughly working\b|\ba bit (faster|better)\b"),
    ("ambiguous scope / implicit assumption", r"前と同じ|いつもの|例のやつ|例の(機能|あれ)|さっきの感じ"),
    ("ambiguous scope / implicit assumption", r"\bsame as (before|last time)\b|\bas usual\b|\bthe usual\b"),
    ("ambiguous priority", r"できれば|ついでに|時間があれば|余裕があれば"),
    ("ambiguous priority", r"\bif possible\b|\bwhile you're at it\b|\bwhen you have time\b"),
]


def detect_vague_expressions(prompt: str) -> list:
    matched = []
    for label, pattern in VAGUE_PATTERNS:
        m = re.search(pattern, prompt, re.IGNORECASE)
        if m:
            matched.append(f"{label}: \"{m.group(0)}\"")
    return matched


def build_context(matched: list, *, lang: str, codex: bool = False) -> str:
    """Build the injected context in EN or JA (matched strings are kept as-is)."""
    findings = "\n".join(f"- {item}" for item in matched)
    if lang == "ja":
        header = "[AI-SDD] ユーザーの指示に Vibe Coding の兆候（曖昧な表現）を検知しました:"
        guidance = (
            "実装前に sdd-workflow:vibe-detector スキルを読み、ユーザーの指示を評価してください。"
            if codex else
            "他の作業より先に、Skill ツールで skill \"sdd-workflow:vibe-detector\" を"
            "ユーザーの指示を引数にして呼び出し、実装前にそのリスク検出レポートを出力してください。"
        )
    else:
        header = "[AI-SDD] Potential Vibe Coding signals detected in the user prompt:"
        guidance = (
            "Before implementing, read the sdd-workflow:vibe-detector skill and evaluate the user's instruction."
            if codex else
            "Before doing anything else, invoke the Skill tool with skill \"sdd-workflow:vibe-detector\" "
            "and the user prompt as its argument, and output its risk report before implementing."
        )
    return f"{header}\n{findings}\n{guidance}"


def main(*, codex: bool = False) -> None:
    payload = read_stdin_json()
    if codex:
        project_root = resolve_project_root(cwd=get_project_root(payload))
        if not (Path(project_root) / ".sdd-config.json").is_file():
            return

    prompt = payload.get("prompt", "")
    if not prompt:
        return

    matched = detect_vague_expressions(prompt)
    if not matched:
        return

    project_root = resolve_project_root(cwd=get_project_root(payload))
    lang, _ = resolve_lang_and_root(Path(project_root))
    emit_additional_context(
        "UserPromptSubmit",
        build_context(matched, lang=lang, codex=codex),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex", action="store_true")
    args = parser.parse_args()
    run_failopen(lambda: main(codex=args.codex), "user-prompt-submit")
