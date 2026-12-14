class ChatError(Exception):
    """Base chat exception."""
    pass


class BudgetExceeded(ChatError):
    """Organization has exceeded AI token budget."""
    pass


class SessionNotFound(ChatError):
    """Chat session does not exist."""
    pass
