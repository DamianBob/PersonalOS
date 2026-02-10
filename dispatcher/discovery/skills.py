"""
Skills Discovery

Scans .claude/skills/ for Claude Code skills with YAML frontmatter.
"""

import re
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field


@dataclass
class SkillDefinition:
    """Parsed skill from .claude/skills/ folder."""
    skill_id: str
    name: str
    description: str
    triggers: List[str]
    model: Optional[str]
    directive_path: Optional[str]
    source_path: str
    full_content: Optional[str] = None

    @property
    def requires_confirmation(self) -> bool:
        """Skills don't typically require confirmation (no paid APIs)."""
        return False


def parse_skill_file(filepath: Path) -> Optional[SkillDefinition]:
    """
    Parse a skill SKILL.md file and extract metadata.

    Args:
        filepath: Path to SKILL.md file

    Returns:
        SkillDefinition if valid, None otherwise
    """
    try:
        content = filepath.read_text(encoding='utf-8')
    except Exception:
        return None

    # Extract YAML frontmatter between --- markers
    frontmatter_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
    if not frontmatter_match:
        return None

    try:
        meta = yaml.safe_load(frontmatter_match.group(1))
    except yaml.YAMLError:
        return None

    if not meta:
        return None

    # Get skill name from folder or frontmatter
    skill_id = meta.get("name", filepath.parent.name)

    return SkillDefinition(
        skill_id=skill_id,
        name=meta.get("name", skill_id),
        description=meta.get("description", "No description"),
        triggers=meta.get("triggers", []),
        model=meta.get("model"),
        directive_path=meta.get("directive"),
        source_path=str(filepath),
        full_content=content
    )


def discover_skills(skills_path: Path) -> Dict[str, SkillDefinition]:
    """
    Scan skills folder and return all discovered skills.

    Args:
        skills_path: Path to .claude/skills/ folder

    Returns:
        Dictionary mapping skill_id to SkillDefinition
    """
    skills = {}

    if not skills_path.exists():
        return skills

    # Each skill is in its own subfolder with SKILL.md
    for skill_folder in skills_path.iterdir():
        if not skill_folder.is_dir():
            continue

        skill_file = skill_folder / "SKILL.md"
        if not skill_file.exists():
            continue

        skill = parse_skill_file(skill_file)
        if skill:
            skills[skill.skill_id] = skill

    return skills
