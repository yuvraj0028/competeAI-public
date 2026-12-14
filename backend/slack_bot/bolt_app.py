from django.conf import settings
from slack_bolt import App
from slack_bolt.adapter.django import SlackRequestHandler

from slack_bot.models import SlackWorkspace
from slack_bot.commands import CommandRouter
from slack_bot.events import EventHandler
from slack_bot.actions import ActionHandler

command_router = CommandRouter()
event_handler = EventHandler()
action_handler = ActionHandler()

_bolt_app = None
_handler = None


def _authorize(enterprise_id, team_id, user_id, client):
    ws = SlackWorkspace.objects.filter(team_id=team_id, is_active=True).first()
    if not ws:
        # Fallback to env var for dev/single-workspace
        token = getattr(settings, "SLACK_BOT_TOKEN", None)
        if token:
            from slack_bolt.authorization import AuthorizeResult
            return AuthorizeResult(
                enterprise_id=enterprise_id,
                team_id=team_id,
                bot_token=token,
            )
        return None
    from slack_bolt.authorization import AuthorizeResult
    return AuthorizeResult(
        enterprise_id=enterprise_id,
        team_id=team_id,
        bot_token=ws.bot_token,
        bot_user_id=ws.bot_user_id,
    )


def get_bolt_app():
    global _bolt_app
    if _bolt_app is None:
        signing_secret = getattr(settings, "SLACK_SIGNING_SECRET", None)
        if not signing_secret:
            return None

        _bolt_app = App(
            signing_secret=signing_secret,
            authorize=_authorize,
        )

        @_bolt_app.command("/compete")
        def handle_compete_command(ack, command, respond, client):
            ack()
            text = command.get("text", "").strip()
            parts = text.split(" ", 1)
            subcommand = parts[0].lower() if parts else "help"
            args = parts[1] if len(parts) > 1 else ""

            # Resolve internal org_id from Slack team_id
            team_id = command.get("team_id")
            org_id = None
            if team_id:
                ws = SlackWorkspace.objects.filter(team_id=team_id, is_active=True).first()
                if ws:
                    org_id = ws.organization_id

            response = command_router.route(subcommand, args, org_id)
            respond(response)

        @_bolt_app.event("app_mention")
        def handle_app_mention(event, say, client):
            event_handler.handle_app_mention(
                bot_token=client.token,
                channel=event["channel"],
                user=event["user"],
                text=event.get("text", ""),
            )

        @_bolt_app.action("view_signal")
        def handle_view_signal(ack, body, respond, client):
            ack()
            response = action_handler.handle_view_signal(
                bot_token=client.token,
                channel=body["channel"]["id"],
                response_url=body["response_url"],
            )
            respond(response)

        @_bolt_app.action("dismiss_signal")
        def handle_dismiss_signal(ack, body, respond, client):
            ack()
            response = action_handler.handle_dismiss_signal(
                bot_token=client.token,
                channel=body["channel"]["id"],
                response_url=body["response_url"],
            )
            respond(response)

    return _bolt_app


def get_handler():
    global _handler
    app = get_bolt_app()
    if app is None:
        _handler = None
    elif _handler is None:
        _handler = SlackRequestHandler(app)
    return _handler
