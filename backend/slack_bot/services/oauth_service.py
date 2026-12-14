import json
from base64 import urlsafe_b64encode, urlsafe_b64decode
from django.conf import settings
from slack_sdk.oauth import AuthorizeUrlGenerator
from slack_bot.models import SlackWorkspace


class SlackOAuthService:
    def __init__(self):
        self.client_id = settings.SLACK_CLIENT_ID
        self.client_secret = settings.SLACK_CLIENT_SECRET
        self.scopes = settings.SLACK_SCOPES

    def get_install_url(self, redirect_uri: str, org_id: int, frontend_redirect: str = "") -> str:
        state_data = json.dumps({"org_id": org_id, "redirect": frontend_redirect})
        state = urlsafe_b64encode(state_data.encode()).decode()
        generator = AuthorizeUrlGenerator(
            client_id=self.client_id,
            scopes=self.scopes,
            redirect_uri=redirect_uri,
        )
        return generator.generate(state=state)

    @staticmethod
    def decode_state(state: str) -> dict | None:
        try:
            raw = urlsafe_b64decode(state.encode()).decode()
            return json.loads(raw)
        except Exception:
            return None

    def install_workspace(
        self,
        org_id: int,
        team_id: str,
        team_name: str,
        bot_token: str,
        bot_user_id: str,
    ) -> SlackWorkspace:
        # team_id is unique, so key on it to support reinstalling/reassigning
        # a workspace to a different organization without an IntegrityError.
        SlackWorkspace.objects.filter(organization_id=org_id).exclude(
            team_id=team_id
        ).delete()
        workspace, _ = SlackWorkspace.objects.update_or_create(
            team_id=team_id,
            defaults={
                "organization_id": org_id,
                "team_name": team_name,
                "bot_token": bot_token,
                "bot_user_id": bot_user_id,
                "is_active": True,
            },
        )
        return workspace

    def disconnect_workspace(self, org_id: int) -> bool:
        deleted, _ = SlackWorkspace.objects.filter(
            organization_id=org_id
        ).delete()
        return deleted > 0
