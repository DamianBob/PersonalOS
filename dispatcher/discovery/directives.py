"""
Directives Discovery

Scans directives/ folder for SOPs with YAML frontmatter.
"""

import re
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field


# Keywords that suggest a directive uses paid APIs
PAID_API_KEYWORDS = [
    "apify", "smartlead", "instantly", "scrape_apify",
    "gmaps_lead_pipeline", "enrich", "cost_estimate", "paid"
]


@dataclass
class DirectiveDefinition:
    """Parsed directive from directives/ folder."""
    directive_id: str
    name: str
    description: str
    triggers: List[str]
    inputs: str
    outputs: str
    execution_script: Optional[str]
    source_path: str
    full_content: Optional[str] = None
    _requires_confirmation: Optional[bool] = None

    @property
    def requires_confirmation(self) -> bool:
        """Check if this directive involves paid APIs."""
        if self._requires_confirmation is not None:
            return self._requires_confirmation

        # Check content for paid API keywords
        content_lower = (self.full_content or "").lower()
        return any(kw in content_lower for kw in PAID_API_KEYWORDS)


def parse_directive_file(filepath: Path) -> Optional[DirectiveDefinition]:
    """
    Parse a directive markdown file and extract metadata.

    Args:
        filepath: Path to directive .md file

    Returns:
        DirectiveDefinition if valid, None otherwise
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

    # Generate ID from filename
    directive_id = filepath.stem

    # Try to find execution script reference in content
    execution_script = None
    script_match = re.search(r'execution/(\w+\.py)', content)
    if script_match:
        execution_script = script_match.group(1)

    return DirectiveDefinition(
        directive_id=directive_id,
        name=meta.get("name", directive_id.replace("_", " ").title()),
        description=meta.get("description", "No description"),
        triggers=meta.get("triggers", []),
        inputs=meta.get("inputs", ""),
        outputs=meta.get("outputs", ""),
        execution_script=execution_script,
        source_path=str(filepath),
        full_content=content
    )


def discover_directives(directives_path: Path) -> Dict[str, DirectiveDefinition]:
    """
    Scan directives folder and return all discovered directives.

    Args:
        directives_path: Path to directives/ folder

    Returns:
        Dictionary mapping directive_id to DirectiveDefinition
    """
    directives = {}

    if not directives_path.exists():
        return directives

    for md_file in directives_path.glob("*.md"):
        directive = parse_directive_file(md_file)
        if directive:
            directives[directive.directive_id] = directive

    return directives
