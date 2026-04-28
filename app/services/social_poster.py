"""
Auto Content Generator — Social Media Poster
Posts content to social media platforms.
In demo mode, saves posts locally as JSON files.
"""
import json
from datetime import datetime
from pathlib import Path

import httpx

from app.config import (
    DEMO_MODE, POSTS_DIR,
    INSTAGRAM_ACCESS_TOKEN,
    TWITTER_API_KEY, TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET,
    PINTEREST_ACCESS_TOKEN,
)


class PostResult:
    """Result of a posting attempt."""
    def __init__(self, success: bool, platform: str, message: str = "", post_id: str = ""):
        self.success = success
        self.platform = platform
        self.message = message
        self.post_id = post_id

    def to_dict(self):
        return {
            "success": self.success,
            "platform": self.platform,
            "message": self.message,
            "post_id": self.post_id,
        }


async def post_to_platform(
    platform: str,
    content_text: str,
    image_path: str = None,
    **kwargs
) -> PostResult:
    """
    Post content to a social media platform.
    Routes to the appropriate handler based on platform.
    """
    if DEMO_MODE:
        return await _demo_post(platform, content_text, image_path)

    handlers = {
        "instagram": _post_to_instagram,
        "twitter": _post_to_twitter,
        "pinterest": _post_to_pinterest,
    }

    handler = handlers.get(platform.lower())
    if not handler:
        return PostResult(False, platform, f"Unknown platform: {platform}")

    try:
        return await handler(content_text, image_path, **kwargs)
    except Exception as e:
        return PostResult(False, platform, f"Posting failed: {str(e)}")


async def _demo_post(platform: str, content_text: str, image_path: str = None) -> PostResult:
    """Save post locally in demo mode."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    post_data = {
        "platform": platform,
        "content_text": content_text,
        "image_path": image_path,
        "posted_at": datetime.now().isoformat(),
        "mode": "demo",
        "status": "simulated_success",
    }

    filename = f"{platform}_{timestamp}.json"
    filepath = POSTS_DIR / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(post_data, f, indent=2, ensure_ascii=False)

    return PostResult(
        success=True,
        platform=platform,
        message=f"[DEMO] Post saved to {filename}",
        post_id=f"demo_{timestamp}",
    )


async def _post_to_instagram(content_text: str, image_path: str = None, **kwargs) -> PostResult:
    """Post to Instagram via Meta Graph API."""
    if not INSTAGRAM_ACCESS_TOKEN:
        return PostResult(False, "instagram", "Instagram access token not configured")

    # Step 1: Create media container
    async with httpx.AsyncClient() as client:
        # Upload image first (requires publicly accessible URL)
        create_url = "https://graph.facebook.com/v18.0/me/media"
        params = {
            "caption": content_text,
            "access_token": INSTAGRAM_ACCESS_TOKEN,
        }
        if image_path:
            params["image_url"] = image_path  # Must be a public URL

        response = await client.post(create_url, params=params)
        data = response.json()

        if "id" not in data:
            return PostResult(False, "instagram", f"Failed: {data.get('error', {}).get('message', 'Unknown error')}")

        # Step 2: Publish the container
        container_id = data["id"]
        publish_url = "https://graph.facebook.com/v18.0/me/media_publish"
        publish_params = {
            "creation_id": container_id,
            "access_token": INSTAGRAM_ACCESS_TOKEN,
        }
        pub_response = await client.post(publish_url, params=publish_params)
        pub_data = pub_response.json()

        if "id" in pub_data:
            return PostResult(True, "instagram", "Posted successfully", pub_data["id"])
        else:
            return PostResult(False, "instagram", f"Publish failed: {pub_data}")


async def _post_to_twitter(content_text: str, image_path: str = None, **kwargs) -> PostResult:
    """Post to Twitter/X via API v2."""
    if not TWITTER_API_KEY:
        return PostResult(False, "twitter", "Twitter API key not configured")

    # Note: Full OAuth 1.0a flow is needed for posting
    # This is a simplified version — production would use tweepy or authlib
    async with httpx.AsyncClient() as client:
        tweet_url = "https://api.twitter.com/2/tweets"
        headers = {
            "Authorization": f"Bearer {TWITTER_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        payload = {"text": content_text[:280]}  # Twitter char limit

        response = await client.post(tweet_url, headers=headers, json=payload)
        data = response.json()

        if response.status_code == 201:
            return PostResult(True, "twitter", "Tweeted successfully", data.get("data", {}).get("id", ""))
        else:
            return PostResult(False, "twitter", f"Tweet failed: {data}")


async def _post_to_pinterest(content_text: str, image_path: str = None, **kwargs) -> PostResult:
    """Post a pin to Pinterest."""
    if not PINTEREST_ACCESS_TOKEN:
        return PostResult(False, "pinterest", "Pinterest access token not configured")

    async with httpx.AsyncClient() as client:
        pin_url = "https://api.pinterest.com/v5/pins"
        headers = {
            "Authorization": f"Bearer {PINTEREST_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        payload = {
            "title": content_text[:100],
            "description": content_text,
            "board_id": kwargs.get("board_id", ""),
        }
        if image_path:
            payload["media_source"] = {
                "source_type": "image_url",
                "url": image_path,
            }

        response = await client.post(pin_url, headers=headers, json=payload)
        data = response.json()

        if response.status_code in (200, 201):
            return PostResult(True, "pinterest", "Pinned successfully", data.get("id", ""))
        else:
            return PostResult(False, "pinterest", f"Pin failed: {data}")


def get_platform_status() -> dict:
    """Check which platforms are configured."""
    return {
        "instagram": {
            "configured": bool(INSTAGRAM_ACCESS_TOKEN),
            "mode": "live" if INSTAGRAM_ACCESS_TOKEN else "demo",
        },
        "twitter": {
            "configured": bool(TWITTER_API_KEY),
            "mode": "live" if TWITTER_API_KEY else "demo",
        },
        "pinterest": {
            "configured": bool(PINTEREST_ACCESS_TOKEN),
            "mode": "live" if PINTEREST_ACCESS_TOKEN else "demo",
        },
        "demo_mode": DEMO_MODE,
    }
