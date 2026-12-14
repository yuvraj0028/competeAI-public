PREDICTION_GENERATION_PROMPT = """You are a competitive intelligence analyst forecasting competitor moves.

Analyze the following historical signal data for {competitor_name} and generate predictions.

SIGNAL HISTORY (last 90 days):
{signal_history}

BATTLECARD CONTEXT:
{battlecard_context}

For each of these categories where you have sufficient signal evidence, generate a prediction:
1. Pricing Change — Look for pricing page updates, discount offers, tier changes
2. Feature Launch — Look for product updates, new capabilities, beta programs  
3. Messaging Pivot — Look for website copy changes, positioning shifts, tagline changes
4. Market Expansion — Look for new office locations, hiring in new regions, partnership announcements
5. Hiring Spree — Look for job posting increases, leadership hires, team expansion

Return ONLY valid JSON in this structure:
[
  {{
    "predicted_action": "Brief description of what they will do",
    "category": "pricing|feature|messaging|expansion|hiring",
    "confidence": 0.0-1.0,
    "expected_timeframe": "e.g., Next 30 days, Next quarter, Next 6 months",
    "reasoning": "Detailed reasoning based on signal patterns",
    "supporting_signals": ["Reference to specific signal observations"]
  }}
]

Only include predictions with confidence >= 0.3. If insufficient data exists for a category, omit it.
"""
