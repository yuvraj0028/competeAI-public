import json
from datetime import timedelta
from django.utils import timezone
from competitors.models import Competitor
from signals.models import Signal
from battlecards.models import Battlecard
from slack_bot.constants import COMMAND_REGISTRY


class CommandRouter:
    def route(self, command: str, args: str, org_id: int) -> dict:
        if not org_id:
            return self._text_response(
                "This Slack workspace isn't linked to a CompeteAI organization. "
                "Open Settings → Integrations and reconnect Slack."
            )
        handler_map = {
            "check": self._handle_check,
            "signals": self._handle_signals,
            "pulse": self._handle_pulse,
            "digest": self._handle_digest,
            "wins": self._handle_wins,
            "help": self._handle_help,
        }
        handler = handler_map.get(command, self._handle_help)
        return handler(args, org_id)

    def _handle_check(self, args: str, org_id: int) -> dict:
        name = args.strip()
        if not name:
            return self._text_response("Usage: `/compete check <competitor_name>`")

        competitor = Competitor.objects.filter(
            organization_id=org_id, name__icontains=name, is_active=True
        ).first()
        if not competitor:
            available = list(
                Competitor.objects.filter(
                    organization_id=org_id, is_active=True
                ).values_list("name", flat=True)[:10]
            )
            hint = f" Available competitors: {', '.join(available)}." if available else ""
            return self._text_response(f"No competitor found matching '{name}'.{hint}")

        card = Battlecard.objects.filter(
            organization_id=org_id, competitor=competitor, is_active=True
        ).first()

        recent_signals = Signal.objects.filter(
            organization_id=org_id, competitor=competitor,
        ).order_by("-created_at")[:5]

        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": f"🔍 {competitor.name}"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": (card.content or {}).get("overview", "") if card else "No battlecard available."}},
            {"type": "divider"},
        ]

        if recent_signals:
            signal_text = "\n".join([
                f"• {s.summary[:100]} ({s.impact}/10)" for s in recent_signals
            ])
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Recent Signals:*\n{signal_text}"},
            })

        return {"response_type": "ephemeral", "blocks": blocks}

    def _handle_signals(self, args: str, org_id: int) -> dict:
        since = timezone.now() - timedelta(days=7)
        signals = Signal.objects.filter(
            organization_id=org_id, created_at__gte=since,
        ).select_related("competitor")

        if args.strip():
            signals = signals.filter(competitor__name__icontains=args.strip())

        signals = signals.order_by("-impact")[:20]

        if not signals:
            return self._text_response("No signals found in the last 7 days.")

        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": "📡 Recent Signals (7d)"}},
        ]
        for s in signals:
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*{s.competitor.name}* — Impact {s.impact}/10\n{s.summary[:200]}"},
            })

        return {"response_type": "ephemeral", "blocks": blocks}

    def _handle_pulse(self, args: str, org_id: int) -> dict:
        from analytics.services.market_pulse import MarketPulse
        from datetime import timedelta as _td
        from django.utils import timezone as _tz
        since = _tz.now() - _td(days=30)
        service = MarketPulse(org_id=org_id, since=since, competitor_id=None)
        pulse = service.compute()

        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": "💓 Market Pulse"}},
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Score:*\n{pulse['score']}/100"},
                    {"type": "mrkdwn", "text": f"*Signal Velocity:*\n{pulse['breakdown']['signal_velocity']}"},
                ],
            },
        ]
        return {"response_type": "ephemeral", "blocks": blocks}

    def _handle_digest(self, args: str, org_id: int) -> dict:
        from notifications.models import Notification
        digest = Notification.objects.filter(
            organization_id=org_id, notification_type="digest",
        ).order_by("-created_at").first()

        if not digest:
            return self._text_response("No digest available. Generate one from the dashboard.")

        return {
            "response_type": "ephemeral",
            "blocks": [
                {"type": "header", "text": {"type": "plain_text", "text": "📊 Latest Digest"}},
                {"type": "section", "text": {"type": "mrkdwn", "text": digest.message}},
            ],
        }

    def _handle_wins(self, args: str, org_id: int) -> dict:
        from win_loss.models import DealOutcome
        outcomes = DealOutcome.objects.filter(organization_id=org_id)
        if args.strip():
            outcomes = outcomes.filter(competitor__name__icontains=args.strip())

        total = outcomes.count()
        won = outcomes.filter(outcome="won").count()
        win_rate = round(won / total * 100, 1) if total else 0

        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": "🏆 Win/Loss Summary"}},
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Total Deals:* {total}"},
                    {"type": "mrkdwn", "text": f"*Win Rate:* {win_rate}%"},
                    {"type": "mrkdwn", "text": f"*Won:* {won}"},
                    {"type": "mrkdwn", "text": f"*Lost:* {total - won}"},
                ],
            },
        ]
        return {"response_type": "ephemeral", "blocks": blocks}

    def _handle_help(self, args: str, org_id: int) -> dict:
        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": "🤖 CompeteAI Commands"}},
        ]
        for cmd_name, cmd_info in COMMAND_REGISTRY.items():
            blocks.append({
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*/compete {cmd_name}* — {cmd_info['description']}\n> {cmd_info['usage']}"},
            })
        return {"response_type": "ephemeral", "blocks": blocks}

    def _text_response(self, text: str) -> dict:
        return {
            "response_type": "ephemeral",
            "blocks": [
                {"type": "section", "text": {"type": "mrkdwn", "text": text}},
            ],
        }
