import logging
from django.db import models
from django.db.models import Q
from win_loss.models import DealOutcome

logger = logging.getLogger(__name__)


class OutcomeService:
    @staticmethod
    def list_outcomes(org_id: int, competitor_id: int | None = None) -> list[DealOutcome]:
        qs = DealOutcome.objects.filter(organization_id=org_id).select_related("competitor")
        if competitor_id:
            qs = qs.filter(competitor_id=competitor_id)
        return qs

    @staticmethod
    def create_outcome(org_id: int, **data) -> DealOutcome:
        return DealOutcome.objects.create(organization_id=org_id, **data)

    @staticmethod
    def update_outcome(outcome: DealOutcome, **data) -> DealOutcome:
        for key, val in data.items():
            setattr(outcome, key, val)
        outcome.save()
        return outcome

    @staticmethod
    def delete_outcome(outcome: DealOutcome) -> None:
        outcome.delete()

    @staticmethod
    def stats(org_id: int, competitor_id: int | None = None) -> dict:
        qs = DealOutcome.objects.filter(organization_id=org_id)
        if competitor_id:
            qs = qs.filter(competitor_id=competitor_id)

        total = qs.count()
        won = qs.filter(outcome=DealOutcome.Outcome.WON).count()
        lost = qs.filter(outcome=DealOutcome.Outcome.LOST).count()

        per_competitor = (
            qs.values("competitor_id")
            .annotate(
                competitor_name=models.F("competitor__name"),
                total=models.Count("id"),
                won=models.Count("id", filter=Q(outcome=DealOutcome.Outcome.WON)),
                lost=models.Count("id", filter=Q(outcome=DealOutcome.Outcome.LOST)),
                avg_value=models.Avg("deal_value"),
            )
            .order_by("-total")
        )

        return {
            "total": total,
            "won": won,
            "lost": lost,
            "win_rate": round((won / total * 100), 1) if total else 0,
            "per_competitor": [
                {
                    "competitor_id": r["competitor_id"],
                    "competitor_name": r["competitor_name"],
                    "total": r["total"],
                    "won": r["won"],
                    "lost": r["lost"],
                    "win_rate": round((r["won"] / r["total"] * 100), 1) if r["total"] else 0,
                    "avg_value": float(r["avg_value"]) if r["avg_value"] else None,
                }
                for r in per_competitor
            ],
        }
