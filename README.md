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

All output is written as Markdown files to `output/<campaign-name>/`:
strategy, calendar, one file per post (copy + design brief + reach plan),
and the final review.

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

## Configuration

- Brand voice, services, visual identity, and compliance rules live in
  `aidyam_social/config.py` (`BRAND_PROFILE`) — edit them there once and every
  agent picks them up.
- Default model is `claude-opus-5`; override with `--model` or the
  `AIDYAM_MODEL` environment variable.
