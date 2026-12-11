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
    resolve_project_root,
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

    findings = "\n".join(f"- {item}" for item in matched)
    guidance = (
        "実装前に sdd-workflow:vibe-detector スキルを読み、ユーザーの指示を評価してください。"
        if codex else
        "Before doing anything else, invoke the Skill tool with skill \"sdd-workflow:vibe-detector\" "
        "and the user prompt as its argument, and output its risk report before implementing."
    )
    emit_additional_context(
        "UserPromptSubmit",
        "[AI-SDD] Potential Vibe Coding signals detected in the user prompt:\n"
        f"{findings}\n{guidance}",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex", action="store_true")
    main(codex=parser.parse_args().codex)
