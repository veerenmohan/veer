"""Command-line interface for the Aidyam social media team.

Usage:
  python -m aidyam_social run "Promote elderly care at home" \\
      --platforms instagram facebook --posts 4 --duration "2 weeks"

  python -m aidyam_social publish --caption-file output/.../post-01-caption.txt \\
      --image https://example.com/post1.jpg --platforms instagram facebook
"""

import argparse
import os
import sys
from datetime import datetime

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

    pub = sub.add_parser("publish", help="Publish a post to Instagram/Facebook")
    caption_src = pub.add_mutually_exclusive_group(required=True)
    caption_src.add_argument("--caption", help="Caption text to publish")
    caption_src.add_argument("--caption-file", help="File containing the caption")
    pub.add_argument("--image", help="Public URL of the post image "
                                     "(required for Instagram)")
    pub.add_argument("--platforms", nargs="+", default=["instagram", "facebook"])
    pub.add_argument("--schedule", help="Schedule time 'YYYY-MM-DD HH:MM' "
                                        "(local time; Facebook only)")

    args = parser.parse_args(argv)

    if args.command == "publish":
        return _publish(args)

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


def _publish(args) -> int:
    from .publisher import MetaAPIError, MetaPublisher

    if args.caption_file:
        with open(args.caption_file, encoding="utf-8") as f:
            caption = f.read().strip()
    else:
        caption = args.caption

    scheduled = None
    if args.schedule:
        scheduled = int(datetime.strptime(args.schedule, "%Y-%m-%d %H:%M").timestamp())

    try:
        publisher = MetaPublisher()
        results = publisher.publish(
            caption=caption,
            image_url=args.image,
            platforms=args.platforms,
            scheduled_unix_time=scheduled,
        )
    except (MetaAPIError, ValueError) as e:
        print(f"Publishing failed: {e}", file=sys.stderr)
        return 1

    print("\nPublished:")
    for platform, post_id in results.items():
        print(f"  {platform}: {post_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
