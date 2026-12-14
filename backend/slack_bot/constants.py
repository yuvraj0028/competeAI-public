# ─── Slack OAuth Scopes ───

SLACK_SCOPES = [
    "chat:write",
    "commands",
    "channels:read",
    "groups:read",
    "users:read",
]

# ─── Slash Command Descriptions ───

COMMAND_REGISTRY = {
    "check": {
        "description": "Quick competitor snapshot",
        "usage": "/compete check <competitor_name>",
    },
    "signals": {
        "description": "List recent signals (last 7 days)",
        "usage": "/compete signals [competitor_name]",
    },
    "pulse": {
        "description": "Current market pulse score",
        "usage": "/compete pulse",
    },
    "digest": {
        "description": "Latest weekly digest",
        "usage": "/compete digest",
    },
    "wins": {
        "description": "Win/loss summary",
        "usage": "/compete wins [competitor_name]",
    },
    "help": {
        "description": "List all available commands",
        "usage": "/compete help",
    },
}

# ─── Notification Type Labels ───

NOTIFICATION_LABELS = {
    "signal": "🔴 Signal Alerts",
    "digest": "📊 Weekly Digest",
    "prediction": "🔮 Prediction Alerts",
    "win_loss": "🏆 Win/Loss Insights",
}
