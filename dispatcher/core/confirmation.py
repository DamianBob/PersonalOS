"""
Paid API Confirmation Gate

Ensures all paid API calls require explicit user confirmation.
"""

from typing import Set, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


# Keywords that indicate paid API usage
PAID_API_KEYWORDS: Set[str] = {
    # Scraping services
    "apify",
    "scrape_apify",
    "gmaps_lead_pipeline",
    "gmaps_parallel_pipeline",
    "upwork_apify_scraper",

    # Email services
    "smartlead",
    "instantly",
    "enrich_emails",

    # Cost indicators in directives
    "cost_estimate",
    "paid",
    "credits",
    "api_cost",
}


# Maximum automatic spend (in USD)
MAX_AUTO_SPEND = 0.0  # Always confirm


@dataclass
class ConfirmationRequest:
    """A pending confirmation request."""
    tool_id: str
    tool_name: str
    parameters: dict
    estimated_cost: Optional[str] = None
    reason: str = "paid API"


def requires_confirmation(
    tool_id: str,
    tool_content: Optional[str] = None,
    explicit_flag: Optional[bool] = None
) -> bool:
    """
    Determine if a tool requires user confirmation.

    Args:
        tool_id: Tool identifier
        tool_content: Optional full tool content to scan
        explicit_flag: If set, override detection

    Returns:
        True if confirmation required
    """
    # Explicit flag takes precedence
    if explicit_flag is not None:
        return explicit_flag

    # Check tool ID against known paid APIs
    tool_id_lower = tool_id.lower()
    for keyword in PAID_API_KEYWORDS:
        if keyword in tool_id_lower:
            return True

    # Check content if provided
    if tool_content:
        content_lower = tool_content.lower()
        for keyword in PAID_API_KEYWORDS:
            if keyword in content_lower:
                return True

    return False


def format_confirmation_message(request: ConfirmationRequest) -> str:
    """
    Format a confirmation request message.

    Args:
        request: The confirmation request

    Returns:
        Formatted message string
    """
    lines = [
        f"**Paid API call: {request.tool_name}**",
        "",
        "Parameters:"
    ]

    for key, value in request.parameters.items():
        # Truncate long values
        str_value = str(value)
        if len(str_value) > 100:
            str_value = str_value[:100] + "..."
        lines.append(f"  - {key}: {str_value}")

    if request.estimated_cost:
        lines.append(f"\nEstimated cost: {request.estimated_cost}")

    lines.append(f"\nReason: {request.reason}")
    lines.append("\nReply 'yes' to proceed or 'no' to cancel.")

    return "\n".join(lines)


def is_affirmative(response: str) -> bool:
    """
    Check if a response is affirmative.

    Args:
        response: User's response text

    Returns:
        True if affirmative
    """
    affirmatives = {"yes", "y", "confirm", "ok", "proceed", "do it", "go", "sure"}
    return response.lower().strip() in affirmatives


def is_negative(response: str) -> bool:
    """
    Check if a response is negative.

    Args:
        response: User's response text

    Returns:
        True if negative
    """
    negatives = {"no", "n", "cancel", "abort", "stop", "nope", "don't"}
    return response.lower().strip() in negatives


class ConfirmationGate:
    """
    Manages confirmation flow for paid APIs.

    Usage:
        gate = ConfirmationGate()

        # Check if tool needs confirmation
        if gate.needs_confirmation(tool):
            request = gate.create_request(tool, params)
            # Send request.format_message() to user

        # Later, when user responds:
        if gate.process_response(user_id, response):
            # Execute the tool
        else:
            # Cancelled or invalid response
    """

    def __init__(self):
        """Initialize the confirmation gate."""
        self._pending: dict = {}  # user_id -> ConfirmationRequest

    def needs_confirmation(
        self,
        tool_id: str,
        tool_content: Optional[str] = None,
        requires_flag: Optional[bool] = None
    ) -> bool:
        """
        Check if a tool needs confirmation.

        Args:
            tool_id: Tool identifier
            tool_content: Optional full content
            requires_flag: Optional explicit flag

        Returns:
            True if confirmation needed
        """
        return requires_confirmation(tool_id, tool_content, requires_flag)

    def create_request(
        self,
        tool_id: str,
        tool_name: str,
        parameters: dict,
        user_id: int,
        estimated_cost: Optional[str] = None
    ) -> ConfirmationRequest:
        """
        Create and store a confirmation request.

        Args:
            tool_id: Tool identifier
            tool_name: Human-readable tool name
            parameters: Tool parameters
            user_id: User ID for the request
            estimated_cost: Optional cost estimate

        Returns:
            ConfirmationRequest
        """
        request = ConfirmationRequest(
            tool_id=tool_id,
            tool_name=tool_name,
            parameters=parameters,
            estimated_cost=estimated_cost
        )

        self._pending[user_id] = request
        logger.info(f"Created confirmation request for user {user_id}: {tool_name}")

        return request

    def has_pending(self, user_id: int) -> bool:
        """Check if user has pending confirmation."""
        return user_id in self._pending

    def get_pending(self, user_id: int) -> Optional[ConfirmationRequest]:
        """Get pending request for user."""
        return self._pending.get(user_id)

    def process_response(self, user_id: int, response: str) -> Optional[ConfirmationRequest]:
        """
        Process a user's confirmation response.

        Args:
            user_id: User ID
            response: User's response text

        Returns:
            ConfirmationRequest if confirmed, None otherwise
        """
        if user_id not in self._pending:
            return None

        if is_affirmative(response):
            request = self._pending.pop(user_id)
            logger.info(f"Confirmation accepted for user {user_id}: {request.tool_name}")
            return request

        if is_negative(response):
            self._pending.pop(user_id)
            logger.info(f"Confirmation rejected for user {user_id}")
            return None

        # Invalid response - keep pending
        logger.debug(f"Invalid confirmation response from user {user_id}: {response}")
        return None

    def cancel(self, user_id: int):
        """Cancel pending confirmation for user."""
        if user_id in self._pending:
            del self._pending[user_id]
            logger.info(f"Cancelled pending confirmation for user {user_id}")
