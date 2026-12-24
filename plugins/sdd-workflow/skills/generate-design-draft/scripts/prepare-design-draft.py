#!/usr/bin/env python3
"""
prepare-design-draft.py
Prepare templates for /generate-design-draft skill
Reduces Claude's Read tool calls by pre-loading necessary files
"""

import os
import sys
import shutil
from pathlib import Path

# Shared modules live in plugins/sdd-workflow/scripts (three levels up + scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from hook_common import resolve_lang_and_root, resolve_project_root  # noqa: E402
from env_export import rewrite_exports  # noqa: E402


def log(message: str) -> None:
    """Print log message to stderr"""
    print(f"[prepare-design-draft] {message}", file=sys.stderr)


def get_project_root() -> Path:
    """Get project root directory"""
    return Path(resolve_project_root())


def read_config(project_root: Path) -> dict:
    """Resolve lang/root: .sdd-config.json, else SDD_LANG/SDD_ROOT, else defaults"""
    lang, root = resolve_lang_and_root(project_root)
    return {"lang": lang, "root": root}


def get_plugin_root() -> Path:
    """Get plugin root directory"""
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if plugin_root:
        return Path(plugin_root)

    # Fallback: calculate from script location
    # scripts/prepare-design-draft.py -> skills/generate-design-draft/scripts/prepare-design-draft.py
    script_dir = Path(__file__).parent.resolve()
    return script_dir.parent.parent.parent


def prepare_templates(
    project_root: Path,
    plugin_root: Path,
    sdd_root: str,
    sdd_lang: str,
    output_dir: Path
) -> None:
    """Prepare design draft templates"""
    log("Preparing templates...")

    skill_dir = plugin_root / "skills" / "generate-design-draft"

    # Design template
    project_design_template = project_root / sdd_root / "DESIGN_DOC_TEMPLATE.md"
    skill_design_template = skill_dir / "templates" / sdd_lang / "design_template.md"

    if project_design_template.exists():
        shutil.copy2(project_design_template, output_dir / "design_template.md")
        log(f"Using project design template: {sdd_root}/DESIGN_DOC_TEMPLATE.md")
    elif skill_design_template.exists():
        shutil.copy2(skill_design_template, output_dir / "design_template.md")
        log(f"Using skill design template: templates/{sdd_lang}/design_template.md")
    else:
        log("WARNING: No design template found")

    # Lightweight design template (--light): always from the skill
    skill_light_template = skill_dir / "templates" / sdd_lang / "design_light_template.md"
    if skill_light_template.exists():
        shutil.copy2(skill_light_template, output_dir / "design_light_template.md")
        log(f"Using skill light template: templates/{sdd_lang}/design_light_template.md")
    else:
        log("WARNING: No light design template found")


def export_env_vars(output_dir: Path) -> None:
    """Export metadata to CLAUDE_ENV_FILE"""
    wrote = rewrite_exports("GENERATE_DESIGN_DRAFT_", [
        f'export GENERATE_DESIGN_DRAFT_CACHE_DIR="{output_dir}"',
        f'export GENERATE_DESIGN_DRAFT_DESIGN_TEMPLATE="{output_dir / "design_template.md"}"',
        f'export GENERATE_DESIGN_DRAFT_LIGHT_TEMPLATE="{output_dir / "design_light_template.md"}"',
    ])
    if wrote:
        log("Environment variables exported to CLAUDE_ENV_FILE")


def main() -> None:
    """Main execution"""
    try:
        # Get directories
        project_root = get_project_root()
        plugin_root = get_plugin_root()

        # Read configuration
        config = read_config(project_root)
        sdd_lang = config["lang"]
        sdd_root = config["root"]

        # Create output directory
        output_dir = project_root / sdd_root / ".cache" / "generate-design-draft"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Prepare templates
        prepare_templates(project_root, plugin_root, sdd_root, sdd_lang, output_dir)

        # Export environment variables
        export_env_vars(output_dir)

        log("Preparation complete")
        log(f"Cache location: {output_dir}")

    except Exception as e:
        log(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
