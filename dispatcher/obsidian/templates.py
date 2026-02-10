"""
Note Templates

Templates for creating structured notes in Obsidian.
"""

from datetime import datetime
from typing import Dict, Optional


class NoteTemplates:
    """
    Provides templates for various note types.

    All templates use Obsidian-compatible markdown with YAML frontmatter.
    """

    def daily_note(self, date: datetime) -> str:
        """
        Template for daily notes.

        Args:
            date: Date for the note

        Returns:
            Formatted daily note template
        """
        date_str = date.strftime("%Y-%m-%d")
        day_name = date.strftime("%A")

        return f"""---
date: {date_str}
type: daily
---

# {day_name}, {date_str}

## Activity Log

"""

    def conversation_start(
        self,
        session_id: str,
        user_id: int,
        timestamp: datetime
    ) -> str:
        """
        Template for conversation session start.

        Args:
            session_id: Session identifier
            user_id: User identifier
            timestamp: Start timestamp

        Returns:
            Formatted conversation note template
        """
        date_str = timestamp.strftime("%Y-%m-%d")
        time_str = timestamp.strftime("%H:%M:%S")

        return f"""---
session_id: {session_id}
user_id: {user_id}
date: {date_str}
start_time: {time_str}
type: conversation
---

# Conversation: {session_id}

**Started:** {date_str} {time_str}

---

"""

    def learning_note(
        self,
        topic: str,
        content: str,
        timestamp: datetime
    ) -> str:
        """
        Template for learning/insight notes.

        Args:
            topic: Learning topic
            content: Learning content
            timestamp: When learned

        Returns:
            Formatted learning note
        """
        date_str = timestamp.strftime("%Y-%m-%d")

        return f"""---
topic: {topic}
date: {date_str}
type: learning
---

# {topic}

**Learned:** {date_str}

## Insight

{content}

## Related

-

## Tags

#learning
"""

    def entity_note(
        self,
        entity_type: str,
        name: str,
        info: Dict[str, str],
        timestamp: datetime
    ) -> str:
        """
        Template for entity notes (people, companies, projects).

        Args:
            entity_type: Type of entity
            name: Entity name
            info: Dictionary of information
            timestamp: Creation timestamp

        Returns:
            Formatted entity note
        """
        date_str = timestamp.strftime("%Y-%m-%d")

        # Format info as markdown
        info_lines = []
        for key, value in info.items():
            info_lines.append(f"- **{key}:** {value}")
        info_section = "\n".join(info_lines) if info_lines else "- No information yet"

        return f"""---
name: {name}
type: {entity_type.lower()}
created: {date_str}
---

# {name}

**Type:** {entity_type}
**Created:** {date_str}

## Information

{info_section}

## Notes

## Related

-

## Tags

#{entity_type.lower()}
"""

    def task_note(
        self,
        title: str,
        description: str,
        timestamp: datetime,
        priority: str = "normal"
    ) -> str:
        """
        Template for task/pending notes.

        Args:
            title: Task title
            description: Task description
            timestamp: Creation timestamp
            priority: Task priority

        Returns:
            Formatted task note
        """
        date_str = timestamp.strftime("%Y-%m-%d")

        return f"""---
title: {title}
created: {date_str}
priority: {priority}
status: pending
type: task
---

# {title}

**Created:** {date_str}
**Priority:** {priority}
**Status:** Pending

## Description

{description}

## Progress

- [ ] Not started

## Notes

"""

    def weekly_summary(
        self,
        start_date: datetime,
        end_date: datetime,
        highlights: list,
        learnings: list
    ) -> str:
        """
        Template for weekly summary notes.

        Args:
            start_date: Week start
            end_date: Week end
            highlights: List of highlights
            learnings: List of learnings

        Returns:
            Formatted weekly summary
        """
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        highlights_md = "\n".join(f"- {h}" for h in highlights) if highlights else "- None"
        learnings_md = "\n".join(f"- {l}" for l in learnings) if learnings else "- None"

        return f"""---
type: weekly-summary
start: {start_str}
end: {end_str}
---

# Week: {start_str} to {end_str}

## Highlights

{highlights_md}

## Learnings

{learnings_md}

## Conversations

(Auto-linked from Daily notes)

## Next Week

-

## Tags

#weekly #summary
"""
