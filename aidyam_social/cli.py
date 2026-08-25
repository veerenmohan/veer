"""Command-line interface for the Aidyam social media team.

Usage:
  python -m aidyam_social run "Promote elderly care at home" \\
      --platforms instagram facebook --posts 4 --duration "2 weeks"
"""

import argparse
import os
import sys

from .config import DEFAULT_MODEL, CampaignBrief
from .orchestrator import SocialMediaTeam


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="aidyam_social",
        description="AI social media team for Aidyam Home Care Services",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Run a full campaign through all five agents")
    run.add_argument("goal", help="Campaign goal, e.g. 'Promote elderly care at home'")
    run.add_argument("--platforms", nargs="+", default=["instagram", "facebook"])
    run.add_argument("--posts", type=int, default=4, help="Number of posts")
    run.add_argument("--duration", default="2 weeks")
    run.add_argument(
        "--audience",
        default="Families arranging home care for parents or recovering relatives",
    )
    run.add_argument("--notes", default="", help="Extra instructions for the team")
    run.add_argument("--model", default=DEFAULT_MODEL)
    run.add_argument("--output", default="output", help="Output directory")

    args = parser.parse_args(argv)

    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        print(
            "Note: no ANTHROPIC_API_KEY set - the SDK will fall back to an "
            "`ant auth login` profile if one exists.",
            file=sys.stderr,
        )

    brief = CampaignBrief(
        goal=args.goal,
        platforms=args.platforms,
        num_posts=args.posts,
        duration=args.duration,
        audience=args.audience,
        notes=args.notes,
    )
    team = SocialMediaTeam(model=args.model, output_dir=args.output)
    team.run_campaign(brief)
    return 0


if __name__ == "__main__":
    sys.exit(main())
