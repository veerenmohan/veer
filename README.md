# Aidyam Social — AI Social Media Team

An AI-powered social media management system for **Aidyam Home Care Services**,
built on the Claude API. Five specialist agents work together like a real
marketing team:

| # | Agent | File | What it does |
|---|-------|------|--------------|
| 1 | **Content Creator** | `aidyam_social/agents/content_creator.py` | Writes ready-to-upload posts: hook, caption, CTA, on-image text |
| 2 | **Reach Manager** | `aidyam_social/agents/reach_manager.py` | Hashtags (tiered), best posting times, engagement tactics for maximum reach |
| 3 | **Planner** | `aidyam_social/agents/planner.py` | Planning & execution: builds the content calendar and sequences the campaign |
| 4 | **Marketing Head** | `aidyam_social/agents/marketing_head.py` | Sets campaign strategy up front; reviews and approves the final package |
| 5 | **Designer** | `aidyam_social/agents/designer.py` | Visual design briefs: layout, imagery prompts, colors, platform dimensions |

## Workflow

```
Marketing Head (strategy)
        ↓
Planner (content calendar)
        ↓
For each post:  Content Creator → Designer → Reach Manager
        ↓
Marketing Head (final review & approval)
```

All output is written to `output/<campaign-name>/`: strategy, calendar, one
Markdown file per post (copy + design brief + reach plan), a plain
`post-NN-caption.txt` ready for publishing, and the final review.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # or use `ant auth login`
```

## Usage

```bash
# Full campaign: strategy → calendar → posts → review
python -m aidyam_social run "Promote elderly care at home" \
    --platforms instagram facebook \
    --posts 4 \
    --duration "2 weeks"

# More options
python -m aidyam_social run "Diwali wellness campaign" \
    --posts 6 --duration "3 weeks" \
    --audience "Adult children of seniors in Bengaluru" \
    --notes "Include one post about our physiotherapy service"
```

Or from Python:

```python
from aidyam_social import CampaignBrief, SocialMediaTeam

team = SocialMediaTeam()
team.run_campaign(CampaignBrief(goal="Promote post-operative care at home", num_posts=3))
```

## Publishing to Instagram & Facebook

Posts are published through the **Meta Graph API** (`aidyam_social/publisher.py`).

### One-time setup

1. Create a Facebook Page for Aidyam and link an **Instagram Business/Creator
   account** to it (Meta Business Suite → Settings → Linked accounts).
2. Create an app at [developers.facebook.com](https://developers.facebook.com),
   and generate a **long-lived Page access token** with these permissions:
   `pages_manage_posts`, `pages_read_engagement`, `instagram_basic`,
   `instagram_content_publish` (easiest via the Graph API Explorer, then
   extend the token in the Access Token Debugger).
3. Find your Page ID (Page → About) and Instagram account ID
   (`GET /{page-id}?fields=instagram_business_account`).

```bash
export META_ACCESS_TOKEN=EAAB...       # long-lived Page access token
export META_FB_PAGE_ID=1234567890
export META_IG_USER_ID=17841400000000
```

### Publish a post

The Instagram API only accepts a **public image URL**, so host the designed
image first (your website, S3, Cloudinary, etc.).

```bash
# Publish to both platforms now
python -m aidyam_social publish \
    --caption-file output/promote-elderly-care-at-home/post-01-caption.txt \
    --image https://aidyam.example.com/media/post1.jpg \
    --platforms instagram facebook

# Schedule a Facebook post (Instagram has no API scheduling —
# use Meta Business Suite for that)
python -m aidyam_social publish \
    --caption "Caring for parents from far away is hard..." \
    --image https://aidyam.example.com/media/post2.jpg \
    --platforms facebook --schedule "2026-08-28 10:30"
```

Or from Python:

```python
from aidyam_social import MetaPublisher

publisher = MetaPublisher()
publisher.publish(caption="...", image_url="https://...", platforms=["instagram"])
```

Notes: Facebook posts without `--image` become text posts; Instagram requires
an image (JPEG, 320–1440px wide, aspect ratio between 4:5 and 1.91:1) and
captions up to 2,200 characters. Instagram limits API publishing to 25
posts per 24 hours.

## Configuration

- Brand voice, services, visual identity, and compliance rules live in
  `aidyam_social/config.py` (`BRAND_PROFILE`) — edit them there once and every
  agent picks them up.
- Default model is `claude-opus-5`; override with `--model` or the
  `AIDYAM_MODEL` environment variable.
