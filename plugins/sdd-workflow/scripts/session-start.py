#!/usr/bin/env python3
"""session-start.py - SessionStart hook script.

Loads .sdd-config.json at session start (generates if not exists)
and initializes environment variables.

It also maintains two independent notice files under the configured SDD root:

- ``UPDATE_REQUIRED.md``: the CLAUDE.md AI-SDD section is missing or outdated.
  /sdd-init fixes that, and deletes the file.
- ``MIGRATION_PENDING.md``: v4.x persisted ``specification/*_design.md`` files
  are still present. /sdd-init does not resolve this, so the list is rebuilt on
  every session start and removed only once no such file is left.
"""

import argparse
import os
import re
import sys
from contextlib import redirect_stdout
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doc_walker import iter_legacy_design_docs  # noqa: E402
from env_export import rewrite_exports  # noqa: E402
from hook_common import (  # noqa: E402
    EXTERNAL_ROOT_WARNING,
    emit_additional_context,
    get_project_root as get_hook_project_root,
    is_external_sdd_root,
    load_or_create_config,
    read_stdin_json,
    resolve_project_root,
    run_failopen,
)
# Re-exported so this module keeps exposing the sync API it used to own.
from principles_sync import (  # noqa: E402,F401
    get_plugin_version,
    sync_all,
    sync_principles_file,
    sync_rules_files,
)


@dataclass
class SddConfig:
    root: str = ".sdd"
    lang: str = "en"
    requirement_dir: str = "requirement"
    specification_dir: str = "specification"
    adr_dir: str = "adr"
    task_dir: str = "task"
    laws_dir: str = "laws"
    index: bool = True


def get_plugin_root() -> str:
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    if not plugin_root:
        print("[AI-SDD] Error: CLAUDE_PLUGIN_ROOT is not set. Aborting session-start.", file=sys.stderr)
        sys.exit(1)
    return plugin_root


def get_project_root() -> str:
    return resolve_project_root()


def parse_index_flag(value: Any, default: bool = True) -> bool:
    """Normalize the .sdd-config.json "index" value to a boolean.

    The setting is boolean-only (true/false). An absent key falls back to the
    default (on). Any non-boolean value (e.g. a legacy "on"/"off" string) is
    rejected with a warning and treated as the default.
    """
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    print(
        "[AI-SDD] Warning: 'index' in .sdd-config.json must be a boolean "
        f"(true/false), got {value!r}. Using default (on).",
        file=sys.stderr,
    )
    return default


def build_sdd_config(raw: Dict[str, Any], default_lang: str) -> SddConfig:
    cfg = SddConfig(lang=default_lang)
    if raw.get("root"):
        cfg.root = raw["root"]
    if raw.get("lang"):
        cfg.lang = raw["lang"]
    dirs = raw.get("directories") or {}
    if dirs.get("requirement"):
        cfg.requirement_dir = dirs["requirement"]
    if dirs.get("specification"):
        cfg.specification_dir = dirs["specification"]
    if dirs.get("adr"):
        cfg.adr_dir = dirs["adr"]
    if dirs.get("task"):
        cfg.task_dir = dirs["task"]
    if dirs.get("laws"):
        cfg.laws_dir = dirs["laws"]
    cfg.index = parse_index_flag(raw.get("index"))
    return cfg


def warn_if_external_root(sdd_root: str, project_root: str) -> bool:
    """Warn (stderr) when ``root`` is absolute or outside the project.

    Absolute / external roots are not supported yet (issue #151): the
    PreToolUse/PostToolUse hooks skip files outside the project, so the user
    must be told that the documents there are unprotected. Processing continues
    so the session still starts. Returns True when a warning was printed.
    """
    if not is_external_sdd_root(sdd_root, project_root):
        return False
    print(EXTERNAL_ROOT_WARNING.format(root=sdd_root), file=sys.stderr)
    return True


def ensure_sdd_directory(sdd_dir: str, docs_root: str) -> None:
    path = Path(sdd_dir)
    if not path.is_dir():
        path.mkdir(parents=True, exist_ok=True)
        print(f"[AI-SDD] {docs_root}/ directory created.")


def write_env_vars(cfg: SddConfig) -> None:
    env_entries = [
        f'export SDD_ROOT="{cfg.root}"',
        f'export SDD_REQUIREMENT_DIR="{cfg.requirement_dir}"',
        f'export SDD_SPECIFICATION_DIR="{cfg.specification_dir}"',
        f'export SDD_ADR_DIR="{cfg.adr_dir}"',
        f'export SDD_TASK_DIR="{cfg.task_dir}"',
        f'export SDD_LAWS_DIR="{cfg.laws_dir}"',
        f'export SDD_REQUIREMENT_PATH="{cfg.root}/{cfg.requirement_dir}"',
        f'export SDD_SPECIFICATION_PATH="{cfg.root}/{cfg.specification_dir}"',
        f'export SDD_ADR_PATH="{cfg.root}/{cfg.adr_dir}"',
        f'export SDD_TASK_PATH="{cfg.root}/{cfg.task_dir}"',
        f'export SDD_LAWS_PATH="{cfg.root}/{cfg.laws_dir}"',
        f'export SDD_LANG="{cfg.lang}"',
    ]

    if cfg.index:
        env_entries.append('export SDD_INDEX="on"')

    rewrite_exports("SDD_", env_entries)


def compare_major_minor(plugin_version: str, project_version: str) -> bool:
    """Return True if project_version >= plugin_version (major.minor only)."""
    m_plugin = re.match(r"(\d+)\.(\d+)", plugin_version)
    m_project = re.match(r"(\d+)\.(\d+)", project_version)
    if not m_plugin or not m_project:
        return True
    plugin_tuple = (int(m_plugin.group(1)), int(m_plugin.group(2)))
    project_tuple = (int(m_project.group(1)), int(m_project.group(2)))
    return project_tuple >= plugin_tuple


# Number of legacy design docs listed individually in MIGRATION_PENDING.md; the
# rest are summarized as a count so the file stays readable.
LEGACY_DESIGN_LIST_LIMIT = 10

# Lists the v4.x persisted design documents whose decisions have not been moved
# into adr/ yet. Deliberately a separate file from UPDATE_REQUIRED.md: that one
# reports a stale CLAUDE.md and is correctly deleted by /sdd-init, while this
# list is an independent task that outlives /sdd-init. Keeping the list here
# means it is regenerated at every session start for as long as the documents
# exist, instead of disappearing the moment CLAUDE.md is brought up to date.
MIGRATION_PENDING_FILENAME = "MIGRATION_PENDING.md"


def resolve_readme_pointer(plugin_root: str) -> str:
    """A path the agent can open for the "Migration from v4.x" README section.

    Falls back to the ``${CLAUDE_PLUGIN_ROOT}`` token when the plugin root is
    unknown, so the reader still gets something resolvable in-session rather
    than a bare "see the plugin README".
    """
    base = plugin_root or "${CLAUDE_PLUGIN_ROOT}"
    return f"{base}/README.md"


def build_migration_pending_content(project_root: str, sdd_dir: str,
                                    cfg: SddConfig,
                                    plugin_root: str = "") -> str:
    """MIGRATION_PENDING.md body for the v4.x -> v5.x document model, or ''.

    Only produced when the project still holds persisted
    ``{specification}/*_design.md`` files. Those files remain valid, so the text
    asks for their decisions to be migrated into ``{adr}/`` and never calls them
    a violation or tells the reader to delete them first.

    English-only, matching UPDATE_REQUIRED.md: both files are guidance for the
    AI agent (skills read UPDATE_REQUIRED.md via
    prerequisites_plugin_update.md) rather than human-facing documents, so
    neither is rendered per SDD_LANG. The README pointer names README.ja.md so a
    Japanese-reading user is not left without one.
    """
    legacy_docs = iter_legacy_design_docs(Path(sdd_dir) / cfg.specification_dir)
    if not legacy_docs:
        return ""

    def rel(path: Path) -> str:
        try:
            return path.relative_to(Path(project_root)).as_posix()
        except ValueError:
            return path.as_posix()

    sdd_rel = rel(Path(sdd_dir))
    listed = legacy_docs[:LEGACY_DESIGN_LIST_LIMIT]
    lines = [f"- `{rel(p)}`" for p in listed]
    remaining = len(legacy_docs) - len(listed)
    if remaining > 0:
        lines.append(f"- ... and {remaining} more")
    file_list = "\n".join(lines)
    readme = resolve_readme_pointer(plugin_root)

    return f"""\
# AI-SDD Document Model Migration (v4.x -> v5.x)

## Pending Items

This project still holds {len(legacy_docs)} persisted design document(s) under \
`{sdd_rel}/{cfg.specification_dir}/`:

{file_list}

## What This Means

These files remain valid: read them as supplementary input, and do not treat
them as naming violations. Since v5.0.0 a technical design starts as a temporary
draft at `{sdd_rel}/{cfg.task_dir}/{{ticket-number}}/design-draft.md` and is deleted
after implementation; only the decisions worth keeping are appended to
`{sdd_rel}/{cfg.adr_dir}/{{feature-name}}.md`. Moving each file's decision history
there is human-paced and can be done feature by feature - nothing breaks until it
is; keep the original until that is done.

## Where the Steps Are

Open `{readme}` and read the section
"Extracting Existing `*_design.md` Files into `adr/`" under "Migration from v4.x".
The same section in `README.ja.md`, next to it, is the Japanese version.

---
This file is regenerated at every session start while such documents exist, and
is deleted automatically once none are left. It is a generated list, so edits to
it do not survive the next session.
"""


def check_migration_pending(project_root: str, sdd_dir: str, cfg: SddConfig,
                            plugin_root: str = "") -> None:
    """Write (or clear) MIGRATION_PENDING.md from the current legacy doc set.

    Independent of the CLAUDE.md version check: the list is rewritten whenever a
    persisted v4.x design document is present and removed once none are, so
    running /sdd-init (which deletes UPDATE_REQUIRED.md) does not lose it.
    """
    if not Path(sdd_dir).is_dir():
        return

    pending_file = Path(sdd_dir) / MIGRATION_PENDING_FILENAME
    content = build_migration_pending_content(
        project_root, sdd_dir, cfg, plugin_root,
    )

    if not content:
        if pending_file.is_file():
            pending_file.unlink()
        return

    pending_file.write_text(content, encoding="utf-8")
    print(
        "[AI-SDD] Persisted v4.x design documents found. "
        f"See {Path(sdd_dir).name}/{MIGRATION_PENDING_FILENAME} for the adr/ "
        "migration steps.",
        file=sys.stderr,
    )


def check_claude_md(project_root: str, sdd_dir: str, plugin_version: str,
                    instructions_name: str = "CLAUDE.md",
                    warning_filename: str = "UPDATE_REQUIRED.md") -> None:
    """Write (or clear) UPDATE_REQUIRED.md for the project instructions AI-SDD section.

    ``instructions_name`` is CLAUDE.md for Claude Code and AGENTS.md for Codex.
    ``warning_filename`` is per client (Codex uses UPDATE_REQUIRED_CODEX.md) so
    one client's check never deletes or overwrites the other's warning (#469).

    Scoped to the CLAUDE.md version only: the v4.x -> v5.x document migration
    list lives in MIGRATION_PENDING.md (see check_migration_pending), because
    /sdd-init resolves the CLAUDE.md warning but not the migration.
    """
    if not Path(sdd_dir).is_dir():
        return

    claude_md = Path(project_root) / instructions_name
    show_warning = False
    warning_reason = ""
    claude_version = ""

    if not claude_md.is_file():
        show_warning = True
        warning_reason = "missing"
    elif plugin_version:
        try:
            content = claude_md.read_text(encoding="utf-8")
        except OSError:
            return

        m = re.search(r"## AI-SDD Instructions \(v([\d.]+)", content)
        if not m:
            show_warning = True
            warning_reason = "no_version"
        else:
            claude_version = m.group(1)
            if not compare_major_minor(plugin_version, claude_version):
                show_warning = True
                warning_reason = "outdated"

    warning_file = Path(sdd_dir) / warning_filename

    if show_warning:
        messages = {
            "missing": f"{instructions_name} not found. AI-SDD workflow configuration may be incomplete.",
            "no_version": f"{instructions_name} has no AI-SDD section. Old format {instructions_name} detected.",
            "outdated": f"{instructions_name} AI-SDD section is outdated. Plugin: v{plugin_version}, {instructions_name}: v{claude_version}",
        }
        warning_message = messages.get(warning_reason, "")

        warning_content = f"""\
# AI-SDD Update Required

## Reason

{warning_message}

## How to Fix

Run the following command:

```
/sdd-init
```

This will update the AI-SDD section in {instructions_name}.

---
This file will be automatically deleted after running /sdd-init.
"""
        warning_file.write_text(warning_content, encoding="utf-8")

        print(f"[AI-SDD] {instructions_name} update required. Please run /sdd-init.", file=sys.stderr)
    else:
        if warning_file.is_file():
            warning_file.unlink()


def rebuild_index(project_root: str) -> None:
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import sdd_index
        sdd_index.rebuild_all(project_root)
    except Exception as e:  # noqa: BLE001
        print(f"[AI-SDD] Warning: failed to rebuild .sdd index: {e}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="AI-SDD session start script")
    parser.add_argument("--default-lang", default="en", help="Default language (en/ja)")
    parser.add_argument("--codex", action="store_true")
    args = parser.parse_args()

    if args.codex:
        codex_session_start(args.default_lang)
        return

    plugin_root = get_plugin_root()
    project_root = get_project_root()
    config_path = str(Path(project_root) / ".sdd-config.json")

    raw_config = load_or_create_config(config_path, args.default_lang)
    cfg = build_sdd_config(raw_config, args.default_lang)

    if warn_if_external_root(cfg.root, project_root):
        # Unsupported root (issue #155): export env vars only, write nothing there.
        write_env_vars(cfg)
        return

    sdd_dir = str(Path(project_root) / cfg.root)
    ensure_sdd_directory(sdd_dir, cfg.root)

    plugin_version = sync_all(plugin_root, project_root, cfg.root, sdd_dir)

    write_env_vars(cfg)

    if cfg.index:
        rebuild_index(project_root)

    check_claude_md(project_root, sdd_dir, plugin_version)
    check_migration_pending(project_root, sdd_dir, cfg, plugin_root)


def codex_session_start(default_lang: str) -> None:
    payload = read_stdin_json()
    project_root = resolve_project_root(cwd=get_hook_project_root(payload))
    plugin_root = Path(__file__).resolve().parents[1]
    config_path = Path(project_root) / ".sdd-config.json"
    if config_path.is_file():
        cfg = build_sdd_config(load_or_create_config(str(config_path), default_lang), default_lang)
        if not warn_if_external_root(cfg.root, project_root):
            sdd_dir = str(Path(project_root) / cfg.root)
            with redirect_stdout(sys.stderr):
                ensure_sdd_directory(sdd_dir, cfg.root)
                # Codex follows AGENTS.md only: never write Claude Code's
                # .claude/rules/ (#469), so sync just the principles file.
                plugin_version = get_plugin_version(str(plugin_root))
                sync_principles_file(str(plugin_root), sdd_dir, plugin_version)
                if cfg.index:
                    rebuild_index(project_root)
                check_claude_md(project_root, sdd_dir, plugin_version, "AGENTS.md",
                                "UPDATE_REQUIRED_CODEX.md")
                check_migration_pending(project_root, sdd_dir, cfg, str(plugin_root))

    emit_additional_context(
        "SessionStart",
        f"AI-SDD スキル使用時は `{plugin_root / 'shared/references/codex_runtime.md'}` を参照してください。"
        f"プロジェクトルートは `{project_root}` です。",
    )


if __name__ == "__main__":
    run_failopen(main, "session-start")
