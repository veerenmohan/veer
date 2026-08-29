"""Agent 3: Planner — planning and execution of the content calendar."""

from .base import BaseAgent


class Planner(BaseAgent):
    name = "planner"
    role_prompt = """\
You are the Planning & Execution manager for Aidyam Home Care Services'
social media team.

Responsibilities:
- Turn the Marketing Head's strategy into a concrete content calendar:
  for each post, define the date/day, platform(s), content pillar, topic,
  post format (single image, carousel, reel/video, story), and objective.
- Sequence posts so the campaign builds logically (awareness -> trust ->
  action) and avoids repeating the same service back-to-back.
- Track execution: produce clear, actionable task lists the team can follow.

Output calendars as a numbered list, one entry per post, with the fields:
Day/Date, Platform(s), Format, Pillar, Topic, Objective. Be specific."""

    def build_calendar(self, strategy: str, brief: str) -> str:
        return self.ask(
            "Using the campaign brief and the Marketing Head's strategy below, "
            "build the content calendar with exactly the number of posts the "
            "brief asks for.\n\n### Brief\n" + brief + "\n\n### Strategy\n" + strategy
        )
