from slack_bot.services.slack_client import SlackClient


class ActionHandler:
    def handle_view_signal(self, bot_token: str, channel: str, response_url: str) -> dict:
        return {"response_type": "ephemeral", "text": "Signal viewed in CompeteAI platform."}

    def handle_dismiss_signal(self, bot_token: str, channel: str, response_url: str) -> dict:
        return {"response_type": "ephemeral", "text": "Signal dismissed."}
