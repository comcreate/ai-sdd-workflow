"""hook_common.py - Shared helpers for hook scripts.

Provides stdin JSON parsing, project root resolution,
.sdd-config.json loading, and hook output emission.
"""

import io
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


def read_stdin_json() -> Dict[str, Any]:
    try:
        data = json.load(sys.stdin)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, ValueError):
        return {}


def resolve_project_root(preferred: str = "", *, cwd: Optional[str] = None) -> str:
    """明示されたルート、または作業ディレクトリを基点にプロジェクトルートを解決する。

    cwd が未指定の場合は、従来どおり CLAUDE_PROJECT_DIR を優先する。
    """
    if preferred:
        return preferred
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if project_dir and cwd is None:
        return project_dir
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=cwd, capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return cwd or os.getcwd()


def load_or_create_config(config_path: str, default_lang: str) -> Dict[str, Any]:
    path = Path(config_path)
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        default_config = {
            "root": ".sdd",
            "lang": default_lang,
            "directories": {
                "requirement": "requirement",
                "specification": "specification",
                "adr": "adr",
                "task": "task",
            },
            "index": True,
        }
        try:
            with path.open("x", encoding="utf-8") as config_file:
                config_file.write(json.dumps(default_config, indent=2, ensure_ascii=False) + "\n")
            print("[AI-SDD] .sdd-config.json auto-generated.")
            return default_config
        except FileExistsError:
            pass

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"[AI-SDD] Warning: .sdd-config.json is invalid JSON or not UTF-8 ({e}). Using default values.", file=sys.stderr)
        return {}


def get_project_root(payload: Dict[str, Any]) -> str:
    cwd = payload.get("cwd", "")
    if cwd and Path(cwd).is_dir():
        return cwd
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if project_dir:
        return project_dir
    return os.getcwd()


def get_claude_project_root(payload: Dict[str, Any]) -> str:
    """Claude Code フックのプロジェクトルートを返す。

    フックに渡る ``cwd`` は、エージェントの ``cd`` に追従する（Claude Code 2.1.345 で実機確認）。
    サブディレクトリへ ``cd`` した後に ``cwd`` をプロジェクトルートに使うと、プロジェクト内の
    ファイルがプロジェクト外に見え、命名規則の拒否や更新漏れの注意が黙って効かなくなる。
    そのため ``cwd`` ではなく、セッション開始時のプロジェクトを指す ``CLAUDE_PROJECT_DIR`` を
    優先する。環境変数が無い（または存在しないディレクトリを指す）ときは、``cwd`` を基点に
    git のトップレベルを探し、それも無ければ ``cwd`` を使う。
    """
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if project_dir and Path(project_dir).is_dir():
        return project_dir
    return resolve_project_root(cwd=get_project_root(payload))


def codex_patch_paths(payload: Dict[str, Any], *, include_removed: bool) -> List[str]:
    """Codex のパッチに含まれるファイルを、変更の種別に応じて取得する。"""
    patch = payload.get("tool_input", {}).get("command", "")
    if not isinstance(patch, str):
        return []
    # Codex のローカル編集では、フック入力の cwd はツールの実行ディレクトリになる。
    # https://github.com/openai/codex/blob/main/codex-rs/hooks/src/events/pre_tool_use.rs
    # https://github.com/openai/codex/blob/main/codex-rs/hooks/src/events/post_tool_use.rs
    cwd = Path(get_project_root(payload))
    paths = []
    pending_update = None
    for line in patch.split("\n"):
        header, _, path = line.partition(": ")
        if header == "*** Update File" and path:
            pending_update = len(paths)
            paths.append(str(cwd / path))
            continue
        if header == "*** Move to" and path and pending_update is not None:
            if not include_removed:
                paths.pop(pending_update)
            paths.append(str(cwd / path))
        elif path and (header == "*** Add File" or (header == "*** Delete File" and include_removed)):
            paths.append(str(cwd / path))
        pending_update = None
    return list(dict.fromkeys(paths))


@dataclass(frozen=True)
class SddPaths:
    """Resolved ``.sdd`` directory names, plus their project-relative prefixes.

    Returned as an object rather than a tuple so adding a directory (``adr`` and
    ``task`` arrived after ``requirement``/``specification``) does not churn every
    call site. Keep the field names in sync with the ``directories`` keys written
    by sdd-init.
    """

    root: str = ".sdd"
    requirement_dir: str = "requirement"
    specification_dir: str = "specification"
    adr_dir: str = "adr"
    task_dir: str = "task"
    # Opt-in Bend law directories (proof gate). sdd-init does not write this
    # key; the default applies until a project sets ``directories.laws``.
    laws_dir: str = "laws"

    @property
    def requirement_prefix(self) -> str:
        return str(Path(self.root) / self.requirement_dir)

    @property
    def specification_prefix(self) -> str:
        return str(Path(self.root) / self.specification_dir)

    @property
    def adr_prefix(self) -> str:
        return str(Path(self.root) / self.adr_dir)

    @property
    def task_prefix(self) -> str:
        return str(Path(self.root) / self.task_dir)

    @property
    def laws_prefix(self) -> str:
        return str(Path(self.root) / self.laws_dir)


# Field name -> .sdd-config.json "directories" key.
_DIR_FIELDS = {
    "requirement_dir": "requirement",
    "specification_dir": "specification",
    "adr_dir": "adr",
    "task_dir": "task",
    "laws_dir": "laws",
}

PROOF_TIMEOUT_DEFAULT = 300


def read_sdd_config_json(project_root: str) -> dict:
    """Read and parse .sdd-config.json, or {} if absent/invalid.

    Callers that need more than one config-derived value in the same
    invocation (e.g. both the directory layout and the naming ignore
    patterns) should read this once and pass it as the ``raw`` argument to
    :func:`load_sdd_paths` / :func:`load_naming_ignore_patterns` instead of
    letting each of them re-read and re-parse the file.
    """
    config_path = Path(project_root) / ".sdd-config.json"
    if not config_path.is_file():
        return {}
    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return {}


def load_sdd_paths(project_root: str, raw: Optional[dict] = None) -> SddPaths:
    """Resolve the .sdd directory layout from .sdd-config.json, else defaults.

    Pass an already-parsed ``raw`` config dict to avoid re-reading the file.
    """
    if raw is None:
        raw = read_sdd_config_json(project_root)

    dirs = raw.get("directories") or {}
    resolved = {
        field: dirs[key] for field, key in _DIR_FIELDS.items() if dirs.get(key)
    }
    if raw.get("root"):
        resolved["root"] = raw["root"]
    return SddPaths(**resolved)


def load_proof_config(project_root: str, raw: Optional[dict] = None) -> Dict[str, Any]:
    """Return the proof-gate settings from .sdd-config.json ``proof`` (with defaults).

    ``timeout_seconds`` must be a positive int (a bool is not accepted even
    though it is an int subclass), else the default (300) applies.
    ``verdict`` is coerced with ``bool()`` and defaults to False.
    """
    if raw is None:
        raw = read_sdd_config_json(project_root)
    section = raw.get("proof") or {}
    if not isinstance(section, dict):
        section = {}
    timeout = section.get("timeout_seconds", PROOF_TIMEOUT_DEFAULT)
    if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0:
        timeout = PROOF_TIMEOUT_DEFAULT
    return {
        "timeout_seconds": timeout,
        "verdict": bool(section.get("verdict", False)),
    }


def resolve_lang_and_root(project_root: Path) -> Tuple[str, str]:
    """Read SDD_LANG and SDD_ROOT from .sdd-config.json (priority over environment variable).

    This ensures consistency with init-structure.py.
    """
    config_file = project_root / ".sdd-config.json"
    config_lang = ""
    config_root = ""
    if config_file.is_file():
        try:
            with open(config_file, "r", encoding="utf-8") as f:
                config = json.load(f)
            if isinstance(config, dict):
                config_lang = config.get("lang") or ""
                config_root = config.get("root") or ""
        except (json.JSONDecodeError, OSError, UnicodeDecodeError):
            config_lang = ""
            config_root = ""

    sdd_lang = config_lang or os.environ.get("SDD_LANG") or "en"
    sdd_root = config_root or os.environ.get("SDD_ROOT") or ".sdd"
    return sdd_lang, sdd_root


def load_naming_ignore_patterns(project_root: str, raw: Optional[dict] = None) -> Tuple[str, ...]:
    """Return the naming.ignore_patterns glob list from .sdd-config.json, or () if absent.

    Patterns are ``fnmatch`` globs (e.g. ``"*_test.md"``) matched against a
    file's basename by ``naming.validate_naming``. Pass an already-parsed
    ``raw`` config dict to avoid re-reading the file.
    """
    if raw is None:
        raw = read_sdd_config_json(project_root)
    patterns = raw.get("naming", {}).get("ignore_patterns", [])
    if not isinstance(patterns, list):
        return ()
    return tuple(p for p in patterns if isinstance(p, str))


SOURCE_EXTENSIONS = (
    ".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java",
    ".kt", ".swift", ".cs", ".rb", ".php", ".c", ".cc", ".cpp", ".h",
)


def emit_permission_deny(event_name: str, reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        },
    }, ensure_ascii=False))


def emit_additional_context(event_name: str, text: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": text,
        },
    }, ensure_ascii=False))


def is_within_project(file_path: str, project_root: str) -> bool:
    """True if file_path resolves to project_root or somewhere beneath it.

    This is the single decision point for "is this path in scope for the
    hooks?". Paths outside the project (which includes everything under an
    absolute ``.sdd-config.json`` ``root`` pointing outside the project, see
    issue #151) are currently out of scope: the hooks neither validate nor
    index them. If external roots are ever supported, change this helper (and
    :func:`is_external_sdd_root`) rather than each hook.
    """
    abs_path = Path(file_path).resolve()
    abs_root = Path(project_root).resolve()
    return abs_path == abs_root or abs_root in abs_path.parents


def relative_to_project(file_path: str, project_root: str) -> str:
    """Return file_path relative to project_root, or '' if outside."""
    if not is_within_project(file_path, project_root):
        return ""
    return str(Path(file_path).resolve().relative_to(Path(project_root).resolve()))


def is_external_sdd_root(sdd_root: str, project_root: str) -> bool:
    """True if the configured ``root`` is absolute or escapes the project.

    Absolute roots are unsupported even when they happen to point inside the
    project, because the hooks derive project-relative prefixes from the
    configured string (``SddPaths.requirement_prefix`` etc.) and compare them
    against project-relative paths. ``..`` segments that leave the project are
    treated the same way.
    """
    if Path(sdd_root).is_absolute():
        return True
    return not is_within_project(str(Path(project_root) / sdd_root), project_root)


EXTERNAL_ROOT_WARNING = (
    "[AI-SDD] Warning: '.sdd-config.json' sets \"root\" to '{root}', which is "
    "an absolute path or points outside the project. This is not supported "
    "yet: the PreToolUse/PostToolUse hooks only cover files inside the project, "
    "so naming validation, CONSTITUTION injection and the document index will "
    "not apply to that directory. Use a relative path inside the project "
    "(e.g. \".sdd\" or \"docs/sdd\"), or add the external directory as a git "
    "submodule inside the project. Writes to that directory (.cache/, "
    "AI-SDD-PRINCIPLES.md, UPDATE_REQUIRED.md) and the sync of in-project "
    "AI-SDD settings (.claude/rules/ etc.) were skipped."
)


def run_failopen(func: Callable[[], None], label: str = "hook") -> None:
    """Run a non-enforcing hook step; on an internal error, log one line and carry on.

    Warning / injection hooks are optional: the session works without them, so a
    crash there must not reach the user as a traceback or a non-zero exit (#445).
    The error becomes one stderr line and the hook ends with empty output.

    Never wrap an enforcing step (the naming deny): if that one cannot run, the
    tool call must stop, as before.
    """
    # Buffer stdout so a crash after a partial write still ends with empty output.
    buf = io.StringIO()
    real_stdout = sys.stdout
    sys.stdout = buf
    try:
        func()
    except (Exception, SystemExit) as e:  # noqa: BLE001
        sys.stdout = real_stdout
        if isinstance(e, SystemExit) and e.code in (0, None):
            real_stdout.write(buf.getvalue())
            return
        detail = f"exit {e.code}" if isinstance(e, SystemExit) else f"{type(e).__name__}: {e}"
        print(f"[AI-SDD] Warning: {label} failed and was skipped ({detail})", file=sys.stderr)
    else:
        sys.stdout = real_stdout
        real_stdout.write(buf.getvalue())
    finally:
        sys.stdout = real_stdout
