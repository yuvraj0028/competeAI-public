WIN_LOSS_ANALYSIS_PROMPT = """You are a competitive sales analyst analyzing {org_name}'s deal outcomes.

Data: {outcomes_json}

Tasks:
1. Identify the top 3 loss patterns (which competitor, what reason, how often)
2. Identify the top 3 winning strategies (what works best against which competitor)
3. Rate each competitor's competitive threat level (HIGH/MEDIUM/LOW)
4. Recommend battlecard updates (specific talking points or objection handlers)

Output format: JSON
{{
  "loss_patterns": [
    {{"competitor": "...", "pattern": "...", "frequency": 0.0-1.0, "recommendation": "..."}}
  ],
  "winning_strategies": [
    {{"competitor": "...", "strategy": "...", "win_rate": 0.0-1.0}}
  ],
  "competitor_threats": [
    {{"competitor": "...", "threat_level": "...", "reason": "..."}}
  ],
  "battlecard_updates": [
    {{"competitor": "...", "section": "...", "content": "..."}}
  ]
}}
"""
