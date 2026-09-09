# Social Media Content Engine — Implementation Reference

Session: Built a premium SaaS UI for an AI content amplification tool.

## What Was Built

- **Header**: Sticky navbar with logo (gradient), nav links (Lucide icons), status indicator (pulse animation), CTA button (gradient)
- **Layout**: 2-column grid (5/7 split) with form on left, results on right
- **Form**: Card with textarea (character counter), style selector, amplify button, suggestion chips
- **Results**: Campaign data display with sale_type/emotion/tone/style grid, color palette, hashtags, WhatsApp diffusion message
- **Platform Grid**: Cards per platform (Instagram, TikTok, Facebook, WhatsApp) with copy/edit/generate buttons
- **History**: Campaign history panel with reuse/delete actions
- **Manual Diffusion**: Kit generator with copy-paste ready content for 6+ platforms
- **WhatsApp Panel**: Send messages via Twilio with fallback to manual diffusion

## Key Design Decisions

### Tailwind CSS Issue
Tailwind v4 with Vite 7 had compilation issues where classes silently didn't apply. The fix was switching to inline `style={{}}` props. This is now documented in the main SKILL.md as "When Tailwind CSS Fails".

### Color Palette
```css
--bg-primary: #0f172a;      /* slate-950 */
--bg-surface: rgba(15, 23, 42, 0.5);
--border: #1e293b;           /* slate-800 */
--text-primary: #e2e8f0;
--text-secondary: #94a3b8;
--text-tertiary: #64748b;
--accent-gradient: linear-gradient(135deg, #7c3aed, #6366f1);
--accent-bg: rgba(139, 92, 246, 0.1);
--accent-text: #a78bfa;
```

### Inline Style Pattern (when Tailwind fails)
```tsx
<div style={{
  display: 'flex',
  alignItems: 'center',
  gap: '8px',
  padding: '12px 16px',
  background: 'rgba(15, 23, 42, 0.5)',
  border: '1px solid #1e293b',
  borderRadius: '8px'
}}>
```

## Files Created

- `src/client/src/App.tsx` — Main app with header, hero, grid layout
- `src/client/src/components/AmplifyPanel.tsx` — Form with idea input, style selector, examples
- `src/client/src/components/ResultPanel.tsx` — Results display
- `src/client/src/components/PlatformGrid.tsx` — Platform cards grid
- `src/client/src/components/PlatformPreview.tsx` — Individual platform card with generate buttons
- `src/client/src/components/ManualDiffusion.tsx` — Manual diffusion kit with copy per platform
- `src/client/src/components/WhatsAppPanel.tsx` — WhatsApp send panel with Twilio integration
- `src/client/src/types.ts` — TypeScript types

## User Feedback Iterations

1. **First attempt**: Used Tailwind classes → user reported "header is broken, doesn't display correctly" → switched to inline styles
2. **Second attempt**: User wanted "modern, professional, premium SaaS (Vercel/Linear/Supabase style)" → added backdrop-blur, gradient logo, pulse indicator
3. **Third attempt**: User said "header doesn't convince me at all, look for ideas to improve it" → added nav links with icons, status indicator, CTA button
4. **Fourth attempt**: User said "layout is very vertical, misaligned, elements floating without proper container" → implemented strict 2-column grid with card containers
5. **Fifth attempt**: User said "it's perfect, let's continue with functionality" → approved design, moved to functionality

## Functional Design Requirements

The user explicitly required that UI elements **do something**, not just look pretty:

- **Copy buttons** must actually copy to clipboard (navigator.clipboard.writeText)
- **Generate buttons** must trigger real API calls with loading spinners
- **Send buttons** must attempt actual API calls (Twilio, Agnes, etc.)
- **Show feedback** after every action (success toast, error message)
- **Loading states** must be visible during async operations

## Manual Fallback Pattern

When external APIs (Agnes, Twilio, etc.) aren't available, always provide a manual alternative:

1. **Detect API availability** on component mount (check config endpoint)
2. **Show clear status** ("API no configurada" vs "Activa")
3. **Provide manual alternative** (copy-paste ready content)
4. **Style differently** (warning color for unavailable, success for available)

```tsx
// Show warning when API not configured
{config && !config.configured && (
  <div style={{ background: 'rgba(251, 191, 36, 0.1)', border: '1px solid rgba(251, 191, 36, 0.3)' }}>
    <AlertCircle /> Twilio no configurado. Usa la difusión manual.
  </div>
)}
```

### Manual Diffusion Kit

The `/api/diffuse/prepare` endpoint generates platform-specific messages:
- WhatsApp (with emoji formatting)
- Telegram (with markdown bold/italic)
- Instagram (with "link in bio" CTA)
- TikTok (short, punchy)
- Facebook (with bullet points)
- Twitter/X (ultra-short)

Each message is displayed in a card with a "Copy" button that copies to clipboard.

## Lessons Learned

1. **Tailwind v4 + Vite 7 is unreliable** — classes may silently not apply; inline styles are the fallback
2. **Inline styles are verbose but deterministic** — use when Tailwind fails or for rapid prototyping
3. **SaaS users expect specific patterns**: sticky header with blur, gradient logo, status pulse, icon nav links
4. **2-column layout is standard** for form + results SaaS apps
5. **Users iterate on design** — expect multiple rounds before approval
6. **Functionality > aesthetics** — buttons must work, not just look good
7. **Always provide manual fallback** — when APIs fail, give users copy-paste ready content
8. **Detect API state upfront** — don't wait for user to attempt action to learn API is unavailable