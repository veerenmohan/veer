"""Configuration for the Aidyam Home Care Services social media agent team."""

import os
from dataclasses import dataclass, field

DEFAULT_MODEL = os.environ.get("AIDYAM_MODEL", "claude-opus-5")

BRAND_PROFILE = """\
## Brand: Aidyam Home Care Services

Aidyam Home Care Services provides compassionate, professional home care —
elderly care, post-operative care, nursing at home, physiotherapy support,
mother & newborn care, and companionship for people who want quality care
in the comfort of their own home.

### Brand voice
- Warm, trustworthy, compassionate, and professional.
- Family-first: we speak to adult children arranging care for parents,
  new mothers, and patients recovering at home.
- Reassuring, never fear-mongering. Hopeful, dignified, respectful of elders.
- Simple language; avoid heavy medical jargon.

### Visual identity
- Calm, caring palette: soft teal/green, warm white, gentle accents.
- Real, human imagery: caregivers with elders, families, home settings.
- Clean, uncluttered layouts with a clear headline and one call to action.

### Services to highlight
1. Elderly / senior care at home
2. Nursing care at home (injections, wound care, vitals monitoring)
3. Post-operative & recovery care
4. Physiotherapy at home
5. Mother & newborn care
6. Companionship & daily-living assistance

### Standard call to action
"Book a free care consultation" — phone / WhatsApp / website enquiry.

### Compliance
- Never make medical claims or guarantee outcomes.
- Never share identifiable patient details; testimonials must be anonymized.
- Always position care as delivered by trained, verified caregivers/nurses.
"""


@dataclass
class CampaignBrief:
    """What the team is being asked to produce."""

    goal: str
    platforms: list[str] = field(default_factory=lambda: ["instagram", "facebook"])
    num_posts: int = 4
    duration: str = "2 weeks"
    audience: str = "Families arranging home care for parents or recovering relatives"
    notes: str = ""

    def describe(self) -> str:
        return (
            f"Campaign goal: {self.goal}\n"
            f"Platforms: {', '.join(self.platforms)}\n"
            f"Number of posts: {self.num_posts}\n"
            f"Duration: {self.duration}\n"
            f"Target audience: {self.audience}\n"
            + (f"Extra notes: {self.notes}\n" if self.notes else "")
        )
