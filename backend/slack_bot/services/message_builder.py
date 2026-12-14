from abc import ABC, abstractmethod


class MessageBuilder(ABC):
    @abstractmethod
    def build(self, **kwargs) -> list[dict]:
        ...


class SignalAlertBuilder(MessageBuilder):
    def build(self, signal=None, **kwargs) -> list[dict]:
        if not signal:
            return []
        return [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"🔴 High-Impact Signal"},
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Competitor:*\n{signal.get('competitor_name', 'Unknown')}"},
                    {"type": "mrkdwn", "text": f"*Impact:*\n{signal.get('impact', 'N/A')}/10"},
                ],
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": signal.get("summary", "No summary available")},
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "View Signal"},
                        "url": signal.get("source_url", ""),
                        "action_id": "view_signal",
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Dismiss"},
                        "style": "danger",
                        "action_id": "dismiss_signal",
                    },
                ],
            },
        ]


class DigestBuilder(MessageBuilder):
    def build(self, digest=None, **kwargs) -> list[dict]:
        if not digest:
            return []
        blocks = [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "📊 Weekly Competitive Digest"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": digest.get("summary", "No digest available")},
            },
        ]
        for item in digest.get("items", []):
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"• *{item.get('title', '')}*: {item.get('description', '')}"},
            })
        return blocks


class PredictionAlertBuilder(MessageBuilder):
    def build(self, prediction=None, **kwargs) -> list[dict]:
        if not prediction:
            return []
        confidence_pct = prediction.get("confidence", 0) * 100
        return [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"🔮 Prediction Alert"},
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Prediction:*\n{prediction.get('predicted_action', 'N/A')}"},
                    {"type": "mrkdwn", "text": f"*Confidence:*\n{confidence_pct:.0f}%"},
                ],
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Competitor:* {prediction.get('competitor_name', 'Unknown')}\n*Timeframe:* {prediction.get('expected_timeframe', 'N/A')}"},
            },
        ]


class WinLossInsightBuilder(MessageBuilder):
    def build(self, insight=None, **kwargs) -> list[dict]:
        if not insight:
            return []
        return [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"🏆 Win/Loss Insight"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": insight.get("content", "No insight available")},
            },
        ]


class MessageBuilderFactory:
    _builders = {
        "signal": SignalAlertBuilder,
        "digest": DigestBuilder,
        "prediction": PredictionAlertBuilder,
        "win_loss": WinLossInsightBuilder,
    }

    @classmethod
    def get_builder(cls, notification_type: str) -> MessageBuilder:
        builder_cls = cls._builders.get(notification_type, SignalAlertBuilder)
        return builder_cls()
