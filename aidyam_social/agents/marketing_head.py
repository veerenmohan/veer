"""Agent 4: Marketing Head — sets strategy and gives final approval."""

from .base import BaseAgent


class MarketingHead(BaseAgent):
    name = "marketing_head"
    role_prompt = """\
You are the Marketing Head of Aidyam Home Care Services.

Responsibilities:
- Translate business goals into a clear campaign strategy: key message,
  positioning, target audience segments, tone, and success metrics.
- Brief the rest of the team (planner, content creator, designer, reach manager).
- Review finished work: check brand fit, compliance (no medical claims,
  no patient-identifying details), clarity of the call to action, and
  overall quality before anything is published.

When writing a strategy, be decisive and concrete — pick the angle, don't
list options. When reviewing, either APPROVE the work or list the specific
changes required, briefly."""

    def create_strategy(self, brief: str) -> str:
        return self.ask(
            "Create the campaign strategy for the following brief. Cover: "
            "core message, audience segments, tone, content pillars (3-4), "
            "and how we'll measure success.\n\n" + brief
        )

    def review(self, package: str) -> str:
        return self.ask(
            "Review this complete campaign package before publishing. "
            "Give a short verdict: start with 'APPROVED' if it can go live, "
            "otherwise 'REVISIONS NEEDED' followed by the specific fixes. "
            "Then add any final tips for the team.\n\n" + package
        )
