"""
Semantic Trigger Matching

Fuzzy/semantic matching for tool triggers to handle:
- Typos (scheduler vs scheduled)
- Word variations (schedule vs scheduled vs scheduling)
- Synonyms (busy vs meetings vs events)
"""

import asyncio
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def fuzzy_substring_match(trigger: str, text: str, threshold: float = 0.75) -> bool:
    """
    Fuzzy substring matching using character-level similarity.

    Handles typos and minor variations without needing embeddings.

    Args:
        trigger: Trigger phrase to look for
        text: User's query text
        threshold: Similarity threshold (0.0-1.0)

    Returns:
        True if fuzzy match found
    """
    trigger_lower = trigger.lower()
    text_lower = text.lower()

    # Exact substring match (fastest, most accurate)
    if trigger_lower in text_lower:
        return True

    # Check if trigger words appear in text (handles word order variations)
    trigger_words = set(trigger_lower.split())
    text_words = set(text_lower.split())

    # If all trigger words appear in text, it's a match
    if trigger_words.issubset(text_words):
        return True

    # Check for fuzzy word matches (handles typos)
    matched_words = 0
    for trigger_word in trigger_words:
        if len(trigger_word) <= 3:
            # Short words must match exactly
            if trigger_word in text_words:
                matched_words += 1
        else:
            # Longer words can have typos
            for text_word in text_words:
                similarity = _word_similarity(trigger_word, text_word)
                if similarity >= threshold:
                    matched_words += 1
                    break

    # Match if most trigger words found (fuzzy)
    match_ratio = matched_words / len(trigger_words) if trigger_words else 0
    return match_ratio >= 0.75


def _word_similarity(word1: str, word2: str) -> float:
    """
    Calculate similarity between two words using edit distance.

    Returns value between 0.0 (completely different) and 1.0 (identical).
    """
    if word1 == word2:
        return 1.0

    # Levenshtein distance (edit distance)
    len1, len2 = len(word1), len(word2)

    # If length difference is too large, not similar
    if abs(len1 - len2) > max(len1, len2) * 0.3:
        return 0.0

    # Create distance matrix
    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j

    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            cost = 0 if word1[i-1] == word2[j-1] else 1
            matrix[i][j] = min(
                matrix[i-1][j] + 1,      # deletion
                matrix[i][j-1] + 1,      # insertion
                matrix[i-1][j-1] + cost  # substitution
            )

    distance = matrix[len1][len2]
    max_len = max(len1, len2)
    similarity = 1.0 - (distance / max_len)

    return similarity


class SemanticTriggerMatcher:
    """
    Semantic matching using embeddings for more robust trigger matching.

    Falls back to fuzzy matching if embeddings unavailable.
    """

    def __init__(self, embedding_client=None):
        """
        Initialize semantic matcher.

        Args:
            embedding_client: Optional EmbeddingClient for semantic matching
        """
        self.embedding_client = embedding_client
        self._cache = {}  # Cache embeddings for triggers

    async def match_triggers(
        self,
        text: str,
        triggers: List[str],
        use_semantic: bool = True
    ) -> List[Tuple[str, float]]:
        """
        Match text against triggers using fuzzy and semantic matching.

        Args:
            text: User's query text
            triggers: List of trigger phrases
            use_semantic: Whether to use semantic matching (slower but better)

        Returns:
            List of (trigger, score) tuples, sorted by score (highest first)
        """
        matches = []

        # Step 1: Fuzzy substring matching (fast, handles typos)
        for trigger in triggers:
            if fuzzy_substring_match(trigger, text, threshold=0.85):
                # Exact or fuzzy match found - high confidence
                matches.append((trigger, 1.0))

        # If we found matches with fuzzy matching, return them
        if matches:
            return sorted(matches, key=lambda x: x[1], reverse=True)

        # Step 2: Semantic matching (slower, handles synonyms and concepts)
        if use_semantic and self.embedding_client:
            try:
                semantic_matches = await self._semantic_match(text, triggers)
                matches.extend(semantic_matches)
            except Exception as e:
                logger.warning(f"Semantic matching failed: {e}")

        return sorted(matches, key=lambda x: x[1], reverse=True)

    async def _semantic_match(
        self,
        text: str,
        triggers: List[str],
        threshold: float = 0.75
    ) -> List[Tuple[str, float]]:
        """
        Match using embedding similarity.

        Args:
            text: User query
            triggers: Trigger phrases
            threshold: Minimum similarity score

        Returns:
            List of (trigger, similarity) tuples above threshold
        """
        # Get embedding for user query
        query_response = await self.embedding_client.embed(text)
        query_embedding = query_response.embedding

        matches = []

        for trigger in triggers:
            # Get or compute trigger embedding
            if trigger not in self._cache:
                trigger_response = await self.embedding_client.embed(trigger)
                self._cache[trigger] = trigger_response.embedding

            trigger_embedding = self._cache[trigger]

            # Compute cosine similarity
            similarity = _cosine_similarity(query_embedding, trigger_embedding)

            if similarity >= threshold:
                matches.append((trigger, similarity))

        return matches


def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Compute cosine similarity between two vectors.

    Returns value between 0.0 (orthogonal) and 1.0 (identical).
    """
    if len(vec1) != len(vec2):
        return 0.0

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = sum(a * a for a in vec1) ** 0.5
    magnitude2 = sum(b * b for b in vec2) ** 0.5

    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0

    return dot_product / (magnitude1 * magnitude2)
