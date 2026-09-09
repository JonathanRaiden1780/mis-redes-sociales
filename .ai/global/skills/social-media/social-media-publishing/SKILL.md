---
name: social-media-publishing
description: Publish to Instagram, TikTok, and Facebook via their APIs.
tags: [instagram, tiktok, facebook, meta-graph-api, oauth, publishing, social-media]
---

# Social Media Publishing

Integrate Instagram, TikTok, and Facebook APIs for automated content publishing from applications.

## When to Use

- Building automated posting workflows to social platforms
- Setting up OAuth flows for social media APIs
- Managing API keys for multiple platforms
- Publishing images/videos to Instagram, TikTok, or Facebook
- Checking API configuration status

## Platform Overview

| Platform | API | Auth Type | Required Keys |
|----------|-----|-----------|---------------|
| Instagram | Meta Graph API | OAuth 2.0 | Access Token, Account ID |
| TikTok | TikTok for Developers | OAuth 2.0 | Access Token, App Key, App Secret |
| Facebook | Meta Graph API | OAuth 2.0 | Page Access Token, Page ID |

## Instagram (Meta Graph API)

### Setup Steps
1. Create Meta Developer account at developers.facebook.com
2. Create a "Business" type app
3. Add Instagram product → Basic Display
4. Generate User Token via Token Generator
5. Get Account ID via Graph API Explorer

### Environment Variables
```bash
INSTAGRAM_ACCESS_TOKEN=your_long_lived_token
INSTAGRAM_ACCOUNT_ID=your_instagram_business_account_id
```

### Publishing Patterns

#### Publish Image Post
```python
import httpx

async def publish_image(token: str, account_id: str, image_url: str, caption: str):
    # 1. Create media container
    url = f"https://graph.facebook.com/v18.0/{account_id}/media"
    params = {
        "image_url": image_url,
        "caption": caption,
        "access_token": token,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, params=params)
        creation_id = resp.json().get("id")
        
        # 2. Publish container
        publish_url = f"https://graph.facebook.com/v18.0/{account_id}/media_publish"
        publish_params = {
            "creation_id": creation_id,
            "access_token": token,
        }
        resp = await client.post(publish_url, params=publish_params)
        return resp.json()
```

#### Publish Video (Reels)
```python
async def publish_video(token: str, account_id: str, video_url: str, caption: str):
    # Same flow as image but with video_url and media_type=REELS
    url = f"https://graph.facebook.com/v18.0/{account_id}/media"
    params = {
        "video_url": video_url,
        "caption": caption,
        "media_type": "REELS",
        "access_token": token,
    }
    # ... same two-step publish pattern
```

## TikTok

### Setup Steps
1. Create developer account at developers.tiktok.com
2. Create a "Public" app
3. Request video.upload and video.publish permissions
4. Generate access token via OAuth flow

### Environment Variables
```bash
TIKTOK_ACCESS_TOKEN=your_access_token
TIKTOK_APP_KEY=your_app_key
TIKTOK_APP_SECRET=your_app_secret
```

### Publishing Patterns

#### Publish Video
```python
async def publish_video(app_key: str, app_secret: str, token: str, video_url: str, caption: str):
    url = "https://open-api.tiktok.com/share/video/upload/"
    # Requires chunked upload for large files
    # See TikTok's direct posting API docs
```

## Facebook

### Setup Steps
1. Use same Meta app as Instagram
2. Add Facebook Login product
3. Generate Page Access Token via Graph API Explorer
4. Get Page ID from Page Settings

### Environment Variables
```bash
FACEBOOK_ACCESS_TOKEN=your_page_access_token
FACEBOOK_PAGE_ID=your_page_id
```

### Publishing Patterns

#### Publish Photo
```python
async def publish_photo(token: str, page_id: str, image_url: str, caption: str):
    url = f"https://graph.facebook.com/v18.0/{page_id}/photos"
    params = {
        "url": image_url,
        "caption": caption,
        "access_token": token,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, params=params)
        return resp.json()
```

#### Publish Video
```python
async def publish_video(token: str, page_id: str, video_url: str, caption: str):
    url = f"https://graph.facebook.com/v18.0/{page_id}/videos"
    params = {
        "file_url": video_url,
        "description": caption,
        "access_token": token,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, params=params)
        return resp.json()
```

## Common Patterns

### Client Factory
```python
class SocialClientFactory:
    _clients = {}
    
    @classmethod
    def get_client(cls, platform: str):
        if platform not in cls._clients:
            if platform == "instagram":
                token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
                account_id = os.getenv("INSTAGRAM_ACCOUNT_ID")
                if token and account_id:
                    cls._clients[platform] = InstagramClient(token, account_id)
            # ... similar for tiktok, facebook
        return cls._clients.get(platform)
```

### Configuration Status Check
```python
def get_platform_status() -> dict:
    return {
        "instagram": {
            "configured": bool(os.getenv("INSTAGRAM_ACCESS_TOKEN")),
            "account_id": os.getenv("INSTAGRAM_ACCOUNT_ID", "")[:8] + "...",
        },
        "tiktok": {
            "configured": bool(os.getenv("TIKTOK_ACCESS_TOKEN")),
        },
        "facebook": {
            "configured": bool(os.getenv("FACEBOOK_ACCESS_TOKEN")),
        },
    }
```

## Common Pitfalls

### Token Expiration
- **Problem**: Meta tokens expire in ~60 days
- **Solution**: Implement token refresh flow or use long-lived tokens
- **Detection**: API returns `OAuthException` with code 190

### Permission Issues
- **Problem**: "Insufficient permissions" error
- **Solution**: Request required permissions in app review
- **Common needs**: `instagram_basic`, `instagram_content_publish`, `pages_manage_posts`

### Rate Limiting
- **Problem**: 200 calls/hour/user for Instagram
- **Solution**: Implement exponential backoff and caching
- **Header**: `X-App-Usage` and `X-Business-Use-Case-Usage`

### Video Processing Delays
- **Problem**: Video not immediately available after upload
- **Solution**: Poll `media_container_id` status before publishing
- **Status values**: `IN_PROGRESS`, `FINISHED`, `ERROR`

## Security Best Practices

1. **Never commit API keys** — Use `.env` files (already in `.gitignore`)
2. **Rotate tokens regularly** — Set calendar reminders for expiration
3. **Use minimal permissions** — Only request what you need
4. **Store tokens encrypted** — Use environment variables or secret managers
5. **Monitor API usage** — Set up alerts for unusual activity

## References

- [Meta Graph API Docs](https://developers.facebook.com/docs/graph-api)
- [Instagram API Docs](https://developers.facebook.com/docs/instagram-api)
- [TikTok for Developers](https://developers.tiktok.com/)
- [Publishing Best Practices](references/publishing-best-practices.md)
