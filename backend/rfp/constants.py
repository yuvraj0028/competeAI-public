RFP_ANALYSIS_PROMPT = """You are a competitive intelligence analyst. Analyze the following RFP document and extract information strictly from the text provided.

RFP TEXT:
{rfp_text}

First, determine what this RFP is actually about based solely on the text above. Then identify any competitor companies that are explicitly named in the text. If no specific competitor companies are mentioned, return an empty competitors list.

For each competitor actually named in the text, provide:
1. Competitor name
2. Their likely approach/positioning for this RFP
3. Key differentiators we can highlight against them
4. Risk flags or weaknesses in their positioning
5. Win themes we should emphasize
6. Suggested response strategies per RFP section

Also identify based on the actual RFP content:
- Overall win probability against each competitor
- Key technical requirements where we excel vs competitors
- Commercial/pricing considerations
- Any security or compliance concerns

CRITICAL: Only include competitors explicitly mentioned in the RFP text. Do not invent competitors. If none are mentioned, set "competitors" to an empty array.

Return ONLY valid JSON with the following structure:
{{
  "competitors": [
    {{
      "name": "...",
      "approach": "...",
      "differentiators": ["...", "..."],
      "risk_flags": ["...", "..."],
      "win_themes": ["...", "..."],
      "win_probability": 0-100,
      "response_strategies": [
        {{"section": "...", "strategy": "..."}}
      ]
    }}
  ],
  "key_technical_advantages": ["...", "..."],
  "commercial_considerations": ["...", "..."],
  "security_compliance_notes": ["...", "..."],
  "overall_recommendation": "..."
}}
"""


RFP_RESPONSE_GENERATION_PROMPT = """Based on the RFP analysis and our battlecard intelligence, generate specific response suggestions.

RFP ANALYSIS CONTEXT:
{rfp_analysis}

BATLECARD INTEL FOR {competitor_name}:
{battlecard_intel}

RECENT SIGNALS FOR {competitor_name}:
{recent_signals}

For each RFP section identified, generate:
1. The specific question or requirement
2. A suggested response that highlights our differentiators
3. Reference relevant source signals that support our positioning

Return JSON array:
[
  {{
    "question_category": "technical|security|commercial|general",
    "question": "The specific RFP question",
    "suggested_response": "Our suggested response text",
    "source_signals": ["signal reference 1", "signal reference 2"]
  }}
]
"""
