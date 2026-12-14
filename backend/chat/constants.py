from django.conf import settings as django_settings
from django.conf import settings

GEMINI_MODEL = settings.GEMINI_MODEL

# Models
CHAT_MODEL = GEMINI_MODEL
COMPLEX_MODEL = GEMINI_MODEL
EMBEDDING_MODEL = getattr(django_settings, "EMBEDDING_MODEL", "gemini-embedding-001")

# Limits
MAX_CONTEXT_LENGTH = 12000
MAX_HISTORY_MESSAGES = 20
MAX_CONTEXT_SOURCES = 15

# Intent classification prompt
INTENT_CLASSIFICATION_PROMPT = """
You are a query classifier for a competitive intelligence platform.
Classify the following user query into exactly one of these intents:
- signal_query: Asking about competitive signals, changes, updates, events
- battlecard_query: Asking about battlecards, competitive comparisons, positioning
- ad_query: Asking about competitor ads, campaigns, ad spend, ad relevance
- competitor_query: Asking about competitor details, profiles, information
- win_loss_query: Asking about deal outcomes, wins/losses, win/loss analysis, reasons for winning/losing
- analytics_query: Asking about trends, metrics, market pulse, signal frequency, data analysis
- digest_query: Asking about weekly digest, recent activity summary, what happened recently, roundup
- rfp_query: Asking about RFP analysis, proposal strategies, competitive positioning in RFPs, bid responses
- prediction_query: Asking about predictive moves, future trends, forecasts, what competitors might do next
- general_question: Anything else (analysis, opinions, summaries, strategic advice)

Query: {query}
"""
