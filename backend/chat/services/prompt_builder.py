import logging
from chat import constants as CONSTANTS

logger = logging.getLogger(__name__)

# Rough estimate: 1 token ≈ 4 characters for English text
_CHARS_PER_TOKEN = 4


class PromptBuilder:
    @staticmethod
    def build(
        system_prompt: str,
        context: list[dict],
        history: list[dict],
        query: str,
        max_tokens: int = CONSTANTS.MAX_CONTEXT_LENGTH
    ) -> str:
        max_chars = max_tokens * _CHARS_PER_TOKEN

        parts = [system_prompt]

        # --- Context block ---
        if context:
            context_lines = ["\n--- Context ---"]
            for i, item in enumerate(context, 1):
                title = item.get("title", "")
                content = item.get("content", "")
                source_type = item.get("type", "source")
                score = item.get("relevance_score")
                score_str = f" (relevance: {score:.2f})" if score is not None else ""
                context_lines.append(
                    f"{i}. [{source_type.upper()}] {title}{score_str}\n"
                    f"   {content}"
                )
            parts.append("\n".join(context_lines))

        # --- History block ---
        if history:
            history_lines = ["\n--- Conversation History ---"]
            for msg in history:
                role = msg.get("role", "user").capitalize()
                content = msg.get("content", "")
                history_lines.append(f"{role}: {content}")
            parts.append("\n".join(history_lines))

        # --- User query ---
        parts.append(f"\n--- User Query ---\n{query}")

        prompt = "\n".join(parts)

        # Trim context if prompt exceeds limit
        if len(prompt) > max_chars and context:
            logger.warning("Prompt exceeds %d chars, truncating context", max_chars)
            # Halve context until it fits
            trimmed_context = context[:]
            while trimmed_context and len(prompt) > max_chars:
                trimmed_context = trimmed_context[:len(trimmed_context) // 2]
                prompt = PromptBuilder.build(
                    system_prompt=system_prompt,
                    context=trimmed_context,
                    history=history,
                    query=query,
                    max_tokens=max_tokens,
                )

        return prompt
