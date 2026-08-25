"""Publish posts to Facebook Pages and Instagram via the Meta Graph API.

Requirements (one-time setup in Meta Business Suite / developers.facebook.com):
  1. A Facebook Page for Aidyam Home Care Services.
  2. An Instagram Business/Creator account linked to that Page.
  3. A Meta app with a long-lived Page access token that has the permissions:
     pages_manage_posts, pages_read_engagement,
     instagram_basic, instagram_content_publish.

Environment variables:
  META_ACCESS_TOKEN   Page access token (required)
  META_FB_PAGE_ID     Facebook Page ID (required for Facebook posts)
  META_IG_USER_ID     Instagram Business account ID (required for Instagram)
  META_API_VERSION    Graph API version (default: v23.0)

Note: the Instagram content-publishing API only accepts a public image URL —
the image must already be hosted somewhere reachable by Meta's servers.
"""

import os
import time

import requests

GRAPH_URL = "https://graph.facebook.com"
IG_CAPTION_LIMIT = 2200


class MetaAPIError(RuntimeError):
    """An error returned by the Meta Graph API."""


class MetaPublisher:
    def __init__(
        self,
        access_token: str | None = None,
        fb_page_id: str | None = None,
        ig_user_id: str | None = None,
        api_version: str | None = None,
    ):
        self.access_token = access_token or os.environ.get("META_ACCESS_TOKEN")
        self.fb_page_id = fb_page_id or os.environ.get("META_FB_PAGE_ID")
        self.ig_user_id = ig_user_id or os.environ.get("META_IG_USER_ID")
        self.api_version = api_version or os.environ.get("META_API_VERSION", "v23.0")
        if not self.access_token:
            raise ValueError(
                "Meta access token missing - set the META_ACCESS_TOKEN "
                "environment variable (a Page access token with "
                "pages_manage_posts and instagram_content_publish permissions)."
            )

    # ------------------------------------------------------------------ #

    def _call(self, method: str, path: str, **params) -> dict:
        url = f"{GRAPH_URL}/{self.api_version}/{path}"
        params["access_token"] = self.access_token
        if method == "GET":
            resp = requests.get(url, params=params, timeout=60)
        else:
            resp = requests.post(url, data=params, timeout=60)
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            raise MetaAPIError(f"Non-JSON response from {path}")
        if "error" in data:
            err = data["error"]
            raise MetaAPIError(
                f"{err.get('type', 'GraphAPIError')} (code {err.get('code')}): "
                f"{err.get('message')}"
            )
        return data

    # ------------------------------ Facebook -------------------------- #

    def publish_facebook(
        self,
        caption: str,
        image_url: str | None = None,
        scheduled_unix_time: int | None = None,
    ) -> str:
        """Publish (or schedule) a post on the Facebook Page. Returns the post ID.

        With image_url -> photo post; without -> text post.
        scheduled_unix_time must be 10 minutes to 75 days in the future.
        """
        if not self.fb_page_id:
            raise ValueError("META_FB_PAGE_ID is not set")

        params: dict = {}
        if scheduled_unix_time:
            params["published"] = "false"
            params["scheduled_publish_time"] = str(scheduled_unix_time)

        if image_url:
            data = self._call(
                "POST", f"{self.fb_page_id}/photos",
                url=image_url, caption=caption, **params,
            )
            return data.get("post_id") or data["id"]
        data = self._call("POST", f"{self.fb_page_id}/feed", message=caption, **params)
        return data["id"]

    # ------------------------------ Instagram ------------------------- #

    def publish_instagram(self, caption: str, image_url: str) -> str:
        """Publish an image post to Instagram. Returns the media ID.

        Two-step flow: create a media container, wait until Meta has
        fetched/processed the image, then publish the container.
        """
        if not self.ig_user_id:
            raise ValueError("META_IG_USER_ID is not set")
        if not image_url:
            raise ValueError("Instagram posts require a public image_url")
        if len(caption) > IG_CAPTION_LIMIT:
            raise ValueError(
                f"Instagram caption is {len(caption)} chars "
                f"(limit {IG_CAPTION_LIMIT}) - shorten it"
            )

        container = self._call(
            "POST", f"{self.ig_user_id}/media",
            image_url=image_url, caption=caption,
        )
        creation_id = container["id"]

        for _ in range(30):  # up to ~60s for Meta to process the image
            status = self._call("GET", creation_id, fields="status_code")
            code = status.get("status_code")
            if code == "FINISHED":
                break
            if code == "ERROR":
                raise MetaAPIError(
                    "Instagram could not process the image - check that the "
                    "URL is public and the image is JPEG, 320-1440px wide, "
                    "aspect ratio between 4:5 and 1.91:1."
                )
            time.sleep(2)

        published = self._call(
            "POST", f"{self.ig_user_id}/media_publish", creation_id=creation_id,
        )
        return published["id"]

    # ------------------------------ Both ------------------------------ #

    def publish(
        self,
        caption: str,
        image_url: str | None = None,
        platforms: list[str] | None = None,
        scheduled_unix_time: int | None = None,
        log=print,
    ) -> dict[str, str]:
        """Publish to the given platforms. Returns {platform: post/media id}.

        Scheduling is Facebook-only (the Instagram API has no scheduling);
        an Instagram post with a schedule time raises an error rather than
        silently publishing immediately.
        """
        platforms = [p.lower() for p in (platforms or ["instagram", "facebook"])]
        results: dict[str, str] = {}

        for platform in platforms:
            if platform == "facebook":
                log("Publishing to Facebook Page...")
                results["facebook"] = self.publish_facebook(
                    caption, image_url, scheduled_unix_time
                )
                log(f"  Facebook post ID: {results['facebook']}")
            elif platform == "instagram":
                if scheduled_unix_time:
                    raise ValueError(
                        "The Instagram API does not support scheduling - "
                        "publish now, or schedule Instagram posts via "
                        "Meta Business Suite."
                    )
                log("Publishing to Instagram...")
                results["instagram"] = self.publish_instagram(caption, image_url)
                log(f"  Instagram media ID: {results['instagram']}")
            else:
                raise ValueError(
                    f"Unsupported platform '{platform}' - "
                    "supported: instagram, facebook"
                )
        return results
