from rfp.models import RfpAnalysis, RfpResponse
from rfp.services.parser import ParserFactory, extract_competitor_mentions
from rfp.services.retriever import BattlecardRepository, SignalRepository
from rfp.services.generator import RfpResponseGenerator
from competitors.models import Competitor


class RfpAnalysisService:
    def __init__(self):
        self.parser = ParserFactory.get_parser("txt")
        self.battlecard_repo = BattlecardRepository()
        self.signal_repo = SignalRepository()
        self.generator = RfpResponseGenerator()

    def analyze(self, org_id: int, content: str | bytes, file_type: str = "txt") -> RfpAnalysis:
        self.parser = ParserFactory.get_parser(file_type)
        text = self.parser.get_text(content)
        parsed_sections = self.parser.parse(content)
        competitor_names = list(
            Competitor.objects.filter(
                organization_id=org_id, is_active=True
            ).values_list("name", flat=True)
        )
        detected = extract_competitor_mentions(text, competitor_names)
        competitor_map = {
            c.name: c
            for c in Competitor.objects.filter(
                organization_id=org_id, name__in=detected
            )
        }

        # Generate AI analysis
        ai_result = self.generator.analyze_rfp(text)

        analysis = RfpAnalysis.objects.create(
            organization_id=org_id,
            original_text=text,
            parsed_sections={"sections": parsed_sections},
            competitors_detected=detected,
            result=ai_result,
        )

        # Generate per-competitor responses
        for comp_info in ai_result.get("competitors", []):
            comp_name = comp_info.get("name", "")
            competitor = competitor_map.get(comp_name)
            if not competitor:
                continue

            battlecard = self.battlecard_repo.get_for_competitor(
                org_id, competitor.id
            )
            signals = self.signal_repo.get_recent_for_competitor(
                org_id, competitor.id
            )

            responses = self.generator.generate_responses(
                rfp_analysis=ai_result,
                competitor_name=comp_name,
                battlecard_intel=battlecard,
                recent_signals=signals,
            )

            for resp in responses:
                RfpResponse.objects.create(
                    analysis=analysis,
                    competitor=competitor,
                    question_category=resp.get("question_category", "general"),
                    question=resp.get("question", ""),
                    suggested_response=resp.get("suggested_response", ""),
                    source_signals=resp.get("source_signals", []),
                )

        return analysis
