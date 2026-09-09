# React Content Generation Patterns

## Overview
Common patterns and pitfalls when building React frontends for AI content generation.

## Button State Management (CRITICAL)

### Loader Visibility
When generating content, the loader MUST be visible and centered:
```jsx
// BAD - loader disappears halfway
{loading ? <Spinner /> : null}

// GOOD - loader visible with text, centered
{loading && (
  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
    <Loader2 style={{ width: '18px', height: '18px' }} className="animate-spin" />
    <span>Amplificando...</span>
  </div>
)}
```

### Regenerate Button Not Working
Common causes:
1. **Missing `prompt` in request body**: Always pass `prompt` directly, not just `campaign_id`
2. **Stale state**: If `campaignId` is null/undefined, the request fails silently
3. **CORS issues**: Check Network tab for preflight failures

```jsx
// BAD - missing prompt
body: JSON.stringify({ campaign_id: campaignId, platform: 'instagram' })

// GOOD - includes prompt
body: JSON.stringify({ 
  campaign_id: campaignId, 
  platform: 'instagram',
  prompt: prompt  // Direct prompt overrides campaign
})
```

### State Updates After Generation
Always update BOTH local state and check for video/image URL:
```jsx
async function generateContent(type: 'image' | 'video') {
  const res = await fetch(`/api/generate/${type}`, {...})
  const data = await res.json()
  if (data.success) {
    if (type === 'image' && data.image_url) {
      setLocalImageUrl(data.image_url)
      setLocalVideoUrl(null)  // Clear video when generating new image
    } else if (type === 'video' && data.video_url) {
      setLocalVideoUrl(data.video_url)
    }
  }
}
```

## Image Upload Feedback

### Success/Error States
```jsx
const [success, setSuccess] = useState(false)
const [error, setError] = useState<string | null>(null)

// After upload success
setSuccess(true)
setTimeout(() => setSuccess(false), 3000)

// Visual feedback
{success && (
  <div style={{ position: 'absolute', ... }}>
    <Check style={{ width: '24px', height: '24px', color: 'white' }} />
  </div>
)}
```

## Reference Image Flow

### Passing Reference Through Component Tree
```jsx
// App.tsx
const [uploadedImage, setUploadedImage] = useState<string | null>(null)

// Pass to AmplifyPanel
<AmplifyPanel
  onImageUploaded={(url) => setUploadedImage(url || null)}
  // ...
/>

// Pass to PlatformGrid
<PlatformGrid
  referenceImage={uploadedImage}
  // ...
/>

// Pass to each PlatformPreview
<PlatformPreview
  referenceImage={referenceImage}
  // ...
/>
```

### Using Reference in API Calls
```jsx
// In PlatformPreview
body: JSON.stringify({ 
  campaign_id: campaignId, 
  platform: platform.name.toLowerCase(),
  prompt: prompt,
  reference_image: referenceImage || localImageUrl  // Use reference or generated
})
```

## Common Pitfalls

### 404 Errors After Adding New Routes
After adding a new FastAPI router (e.g., `/api/upload`), restart the backend:
```bash
pkill -f uvicorn
.venv/bin/uvicorn src.server.main:app --host 0.0.0.0 --port 8000
```

### TypeScript Errors with New Props
When adding new props to components:
1. Update the interface
2. Destructure in the function signature
3. Pass from parent component

```jsx
// 1. Update interface
interface PlatformPreviewProps {
  // ... existing props
  referenceImage?: string | null  // Add new prop
}

// 2. Destructure
export default function PlatformPreview({ 
  // ... existing
  referenceImage  // Add here
}: PlatformPreviewProps) {

// 3. Pass from parent
<PlatformPreview
  // ... existing
  referenceImage={referenceImage}  // Add here
/>
```

### Video Not Playing in Preview
```jsx
// BAD - video won't autoplay
<video src={url} />

// GOOD - autoplay, loop, muted (required for autoplay)
<video
  src={`http://localhost:8000${localVideoUrl}`}
  controls
  autoPlay
  loop
  muted
  style={{ width: '100%', height: '100%', objectFit: 'contain' }}
/>
```
