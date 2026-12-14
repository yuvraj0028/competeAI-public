from slack_bot.models import SlackWorkspace, SlackSubscription, SlackMessage
from slack_bot.services.slack_client import SlackClient
from slack_bot.services.message_builder import MessageBuilderFactory


class SlackNotificationService:
    def send_notification(
        self,
        notification_type: str,
        payload: dict,
    ) -> int:
        sent_count = 0
        subscriptions = SlackSubscription.objects.filter(
            notification_type=notification_type,
            is_active=True,
        ).select_related("workspace")

        for sub in subscriptions:
            if not sub.workspace.is_active:
                continue

            client = SlackClient(sub.workspace.bot_token)
            builder = MessageBuilderFactory.get_builder(notification_type)
            blocks = builder.build(**{notification_type: payload})

            if not blocks:
                continue

            result = client.send_message(
                channel_id=sub.channel_id,
                blocks=blocks,
            )
            if result:
                SlackMessage.objects.create(
                    workspace=sub.workspace,
                    channel_id=sub.channel_id,
                    ts=result["ts"],
                    message_type=notification_type,
                )
                sent_count += 1

        return sent_count
