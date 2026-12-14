from slack_bot.services.slack_client import SlackClient
from slack_bot.services.message_builder import MessageBuilderFactory


class EventHandler:
    def handle_app_mention(self, bot_token: str, channel: str, user: str, text: str) -> None:
        client = SlackClient(bot_token)
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"Hi <@{user}>! Use `/compete help` to see available commands.",
                },
            },
        ]
        client.send_message(channel_id=channel, blocks=blocks)
