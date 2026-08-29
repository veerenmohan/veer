"""Runs the full team workflow for a campaign.

Pipeline (mirrors a real social media team):

  Marketing Head  ->  strategy
  Planner         ->  content calendar
  For each post:
      Content Creator -> ready-to-upload copy
      Designer        -> visual design brief
      Reach Manager   -> hashtags, timing, engagement plan
  Marketing Head  ->  final review & approval
"""

import re
from pathlib import Path

import anthropic

from .agents import ContentCreator, Designer, MarketingHead, Planner, ReachManager
from .config import DEFAULT_MODEL, CampaignBrief


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "campaign"


class SocialMediaTeam:
    def __init__(self, model: str = DEFAULT_MODEL, output_dir: str = "output"):
        client = anthropic.Anthropic()
        self.marketing_head = MarketingHead(client, model)
        self.planner = Planner(client, model)
        self.content_creator = ContentCreator(client, model)
        self.designer = Designer(client, model)
        self.reach_manager = ReachManager(client, model)
        self.output_dir = Path(output_dir)

    def run_campaign(self, brief: CampaignBrief, log=print) -> Path:
        """Run the full workflow and write results to the output directory."""
        campaign_dir = self.output_dir / _slugify(brief.goal)
        campaign_dir.mkdir(parents=True, exist_ok=True)
        brief_text = brief.describe()

        log("[1/4] Marketing Head: creating strategy...")
        strategy = self.marketing_head.create_strategy(brief_text)
        (campaign_dir / "01-strategy.md").write_text(strategy)

        log("[2/4] Planner: building content calendar...")
        calendar = self.planner.build_calendar(strategy, brief_text)
        (campaign_dir / "02-calendar.md").write_text(calendar)

        log(f"[3/4] Producing {brief.num_posts} posts...")
        posts: list[str] = []
        for i in range(1, brief.num_posts + 1):
            entry = (
                f"Post #{i} from the calendar below (produce ONLY post #{i}):\n\n"
                + calendar
            )

            log(f"  - Post {i}: Content Creator writing copy...")
            copy = self.content_creator.write_post(entry, strategy)

            caption = self.content_creator.ask(
                "Now output ONLY the final caption for that post, exactly as "
                "it should be pasted when uploading: hook, body, and call to "
                "action combined, plus hashtags on the last line if any. "
                "No headings, no markdown, no commentary."
            )
            (campaign_dir / f"post-{i:02d}-caption.txt").write_text(caption.strip() + "\n")

            log(f"  - Post {i}: Designer creating design brief...")
            design = self.designer.design_brief(copy, entry)

            log(f"  - Post {i}: Reach Manager planning hashtags & timing...")
            reach = self.reach_manager.reach_plan(copy, entry)

            post_doc = (
                f"# Post {i}\n\n## Copy (ready to upload)\n\n{copy}\n\n"
                f"## Design brief\n\n{design}\n\n"
                f"## Reach & engagement plan\n\n{reach}\n"
            )
            (campaign_dir / f"post-{i:02d}.md").write_text(post_doc)
            posts.append(post_doc)

        log("[4/4] Marketing Head: final review...")
        package = (
            f"### Brief\n{brief_text}\n\n### Calendar\n{calendar}\n\n"
            + "\n\n---\n\n".join(posts)
        )
        review = self.marketing_head.review(package)
        (campaign_dir / "99-final-review.md").write_text(review)

        log(f"\nDone. Campaign files written to {campaign_dir}/")
        log(
            "To publish a post once its image is hosted:\n"
            f"  python -m aidyam_social publish "
            f"--caption-file {campaign_dir}/post-01-caption.txt "
            "--image <public-image-url> --platforms instagram facebook"
        )
        return campaign_dir
