"""Base agent: a named role with a system prompt and its own conversation memory."""

import anthropic

from ..config import BRAND_PROFILE, DEFAULT_MODEL


class BaseAgent:
    """A single specialist agent backed by the Claude API.

    Each agent keeps its own multi-turn conversation history, so follow-up
    requests (e.g. the Marketing Head asking for a revision) retain context.
    """

    name: str = "agent"
    role_prompt: str = ""

    def __init__(self, client: anthropic.Anthropic, model: str = DEFAULT_MODEL):
        self.client = client
        self.model = model
        self.messages: list[dict] = []

    @property
    def system_prompt(self) -> str:
        return (
            f"{self.role_prompt}\n\n"
            "You are part of the social media team for Aidyam Home Care Services. "
            "Follow the brand profile below in everything you produce.\n\n"
            f"{BRAND_PROFILE}"
        )

    def ask(self, prompt: str, max_tokens: int = 16000) -> str:
        """Send a task to this agent and return its text response."""
        self.messages.append({"role": "user", "content": prompt})

        with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            system=[
                {
                    "type": "text",
                    "text": self.system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=self.messages,
        ) as stream:
            response = stream.get_final_message()

        if response.stop_reason == "refusal":
            detail = ""
            if response.stop_details and response.stop_details.explanation:
                detail = f" ({response.stop_details.explanation})"
            raise RuntimeError(f"{self.name} declined the request{detail}")

        text = "".join(b.text for b in response.content if b.type == "text")
        self.messages.append({"role": "assistant", "content": response.content})
        return text

    def reset(self) -> None:
        """Clear this agent's conversation memory."""
        self.messages = []
