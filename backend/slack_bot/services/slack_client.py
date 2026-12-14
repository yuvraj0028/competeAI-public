from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


class SlackClient:
    def __init__(self, bot_token: str):
        self.client = WebClient(token=bot_token)

    def send_message(self, channel_id: str, blocks: list[dict], text: str = "") -> dict | None:
        try:
            response = self.client.chat_postMessage(
                channel=channel_id,
                blocks=blocks,
                text=text or "Notification from CompeteAI",
            )
            return {"ts": response["ts"], "channel": response["channel"]}
        except SlackApiError as e:
            return None

    def open_conversation(self, user_id: str) -> str | None:
        try:
            response = self.client.conversations_open(users=user_id)
            return response["channel"]["id"]
        except SlackApiError:
            return None

    def get_channel_info(self, channel_id: str) -> dict | None:
        try:
            response = self.client.conversations_info(channel=channel_id)
            return response["channel"]
        except SlackApiError:
            return None

    def get_user_info(self, user_id: str) -> dict | None:
        try:
            response = self.client.users_info(user=user_id)
            return response["user"]
        except SlackApiError:
            return None
