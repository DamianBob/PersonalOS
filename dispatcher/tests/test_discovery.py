"""
Tests for tool discovery.
"""

import pytest
from pathlib import Path
import tempfile
import shutil

from dispatcher.discovery.skills import parse_skill_file, discover_skills
from dispatcher.discovery.directives import parse_directive_file, discover_directives
from dispatcher.discovery.unified import ToolRegistry, UnifiedTool


class TestSkillDiscovery:
    """Tests for skill discovery."""

    def test_parse_skill_with_frontmatter(self, tmp_path):
        """Test parsing a skill with valid frontmatter."""
        skill_dir = tmp_path / "test-skill"
        skill_dir.mkdir()

        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text("""---
name: test-skill
description: A test skill for unit testing
triggers:
  - "run test"
  - "execute test"
model: opus
---

# Test Skill

This is a test skill.
""")

        skill = parse_skill_file(skill_file)

        assert skill is not None
        assert skill.skill_id == "test-skill"
        assert skill.name == "test-skill"
        assert skill.description == "A test skill for unit testing"
        assert "run test" in skill.triggers
        assert skill.model == "opus"

    def test_parse_skill_without_frontmatter(self, tmp_path):
        """Test parsing a skill without frontmatter returns None."""
        skill_dir = tmp_path / "no-frontmatter"
        skill_dir.mkdir()

        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text("# No Frontmatter\n\nJust content.")

        skill = parse_skill_file(skill_file)
        assert skill is None

    def test_discover_skills(self, tmp_path):
        """Test discovering multiple skills."""
        # Create two skill folders
        for name in ["skill-a", "skill-b"]:
            skill_dir = tmp_path / name
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(f"""---
name: {name}
description: Skill {name}
triggers:
  - "{name} trigger"
---

# {name}
""")

        skills = discover_skills(tmp_path)

        assert len(skills) == 2
        assert "skill-a" in skills
        assert "skill-b" in skills


class TestDirectiveDiscovery:
    """Tests for directive discovery."""

    def test_parse_directive_with_frontmatter(self, tmp_path):
        """Test parsing a directive with valid frontmatter."""
        directive_file = tmp_path / "test_directive.md"
        directive_file.write_text("""---
description: Test directive for unit testing
triggers:
  - "test this"
  - "run test"
inputs: Some input
outputs: Some output
---

# Test Directive

Execute with `execution/test_script.py`
""")

        directive = parse_directive_file(directive_file)

        assert directive is not None
        assert directive.directive_id == "test_directive"
        assert "test this" in directive.triggers
        assert directive.execution_script == "test_script.py"

    def test_directive_paid_api_detection(self, tmp_path):
        """Test that paid API keywords are detected."""
        directive_file = tmp_path / "paid_directive.md"
        directive_file.write_text("""---
description: A paid API directive
triggers:
  - "scrape leads"
---

# Paid Directive

Uses Apify for scraping.
Cost estimate: $5-10
""")

        directive = parse_directive_file(directive_file)

        assert directive is not None
        assert directive.requires_confirmation is True


class TestUnifiedRegistry:
    """Tests for unified tool registry."""

    def test_registry_merges_sources(self, tmp_path):
        """Test that registry merges skills and directives."""
        skills_path = tmp_path / "skills"
        directives_path = tmp_path / "directives"
        skills_path.mkdir()
        directives_path.mkdir()

        # Create a skill
        skill_dir = skills_path / "my-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("""---
name: my-skill
description: A skill
triggers:
  - "do skill"
---
""")

        # Create a directive
        (directives_path / "my_directive.md").write_text("""---
description: A directive
triggers:
  - "do directive"
---
""")

        registry = ToolRegistry(skills_path, directives_path)
        tools = registry.discover()

        assert len(tools) == 2
        assert "skill_my-skill" in tools
        assert "directive_my_directive" in tools

    def test_find_by_trigger(self, tmp_path):
        """Test finding tools by trigger phrase."""
        skills_path = tmp_path / "skills"
        directives_path = tmp_path / "directives"
        skills_path.mkdir()
        directives_path.mkdir()

        # Create a directive with specific trigger
        (directives_path / "scraper.md").write_text("""---
description: Scrapes websites
triggers:
  - "scrape leads"
  - "get leads from"
---
""")

        registry = ToolRegistry(skills_path, directives_path)
        matches = registry.find_by_trigger("can you scrape leads from google")

        assert len(matches) == 1
        assert matches[0].name == "Scraper"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
