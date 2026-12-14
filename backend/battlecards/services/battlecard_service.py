"""Service layer for Battlecard — business logic and DB queries."""

import logging
from typing import Optional

from django.db.models import QuerySet
from django.http import HttpResponse

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape

from battlecards.models import Battlecard
from auth_service.models import Organization

logger = logging.getLogger(__name__)


class BattlecardService:
    """
    Business logic for Battlecard — querying and PDF export.
    """

    def get_battlecards(
        self,
        organization: Organization,
        competitor_id: Optional[int] = None,
    ) -> QuerySet[Battlecard]:
        queryset = Battlecard.objects.filter(
            competitor__organization=organization,
            competitor__is_active=True,
        )
        if competitor_id is not None:
            queryset = queryset.filter(competitor_id=competitor_id)
        return queryset

    def export_battlecard_pdf(self, battlecard: Battlecard) -> HttpResponse:
        competitor = battlecard.competitor
        content = battlecard.content

        response = HttpResponse(content_type='application/pdf')
        filename = f"CompeteAI_Battlecard_{competitor.name.replace(' ', '_')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        doc = SimpleDocTemplate(response, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        safe_name = escape(competitor.name)
        elements.append(Paragraph(f"Competitive Battlecard: {safe_name}", styles['Title']))
        elements.append(Spacer(1, 12))

        updated_str = battlecard.updated_at.strftime('%Y-%m-%d')
        elements.append(Paragraph(f"Version: {battlecard.version} | Last Updated: {updated_str}", styles['Normal']))
        elements.append(Paragraph(f"Confidence Score: {int(battlecard.confidence_score * 100)}%", styles['Normal']))
        elements.append(Spacer(1, 24))

        for section, data in content.items():
            section_title = escape(section.replace('_', ' ').title())
            elements.append(Paragraph(section_title, styles['Heading2']))

            if isinstance(data, dict):
                for key, value in data.items():
                    key_title = escape(key.replace('_', ' ').title())
                    safe_val = escape(str(value))
                    elements.append(Paragraph(f"<b>{key_title}:</b> {safe_val}", styles['Normal']))
            elif isinstance(data, list):
                for item in data:
                    elements.append(Paragraph(f"\u2022 {escape(str(item))}", styles['Normal']))
            else:
                elements.append(Paragraph(escape(str(data)), styles['Normal']))

            elements.append(Spacer(1, 12))

        doc.build(elements)
        return response
