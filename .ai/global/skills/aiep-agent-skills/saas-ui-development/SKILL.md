---
name: saas-ui-development
description: Builds SaaS dashboards with API fallbacks.
---

# SaaS UI Development

## Overview

Build SaaS dashboard interfaces that work reliably even when external services aren't configured. The key principle: **always provide a manual fallback** so users can accomplish their goals regardless of API configuration state.

## When to Use

- Building dashboard/internal tool UIs
- Products that depend on external APIs (Twilio, social media, AI services)
- Multi-step workflows (generate → review → publish)
- Settings pages with API key management

## Core Patterns

### 1. Inline Styles as Reliable Fallback

When Tailwind CSS v4 (or similar utility-class frameworks) fail to compile classes properly — a known issue with some Vite + `@import "tailwindcss"` setups where classes silently don't apply — **use inline styles as the fallback**.

```tsx
// When Tailwind classes don't compile, use inline styles:
<div style={{
  background: 'rgba(15, 23, 42, 0.5)',
  border: '1px solid #1e293b',
  borderRadius: '12px',
  padding: '24px'
}}>
```

This is not "bad practice" in this context — it's the pragmatic fix when the utility-class pipeline is broken.

### 2. Manual Diffusion Pattern (API Fallback)

When external APIs aren't configured, always provide a **manual diffusion** mode:

- Generate platform-specific messages (WhatsApp, Telegram, Instagram, TikTok, Facebook, X/Twitter)
- Each message is formatted for that platform's conventions
- User can copy-paste directly — no API keys required
- This is a **feature**, not a compromise

```python
# Example: Build platform-specific messages
def build_whatsapp(result) -> str:
    return f"🔥 {result.text_overlay}\n\n📢 {result.cta}\n\n📲 ¡Pide el tuyo ahora!"

def build_instagram(result) -> str:
    return f"✨ {result.text_overlay}\n\n🔥 {result.cta}\n\n👉 Link en bio"
```

### 3. Service Status Indicators

Always show clear visual status for external service configuration:

```tsx
// Green = configured, Red = not configured
<StatusBadge configured={bool(env_var)} />
```

This prevents confusion about why features aren't working. Users should immediately see "Twilio not configured" instead of silent failures.

### 4. SaaS Navigation Structure

For dashboard-style SaaS apps, a three-tab navigation is proven:

- **Dashboard** — Main action (create/generate), recent history sidebar
- **History** — Full list of past campaigns with detail view
- **Settings** — API keys, service status, configuration

Keep the nav sticky at the top. Use icon + label for each tab. Highlight the active tab.

## Design Iteration Pattern

Users often reject multiple UI attempts before finding the right one. This is normal:

1. **Start minimal** — clean layout, clear hierarchy, no decorative gradients
2. **Get feedback early** — show a draft, ask what's wrong
3. **Iterate based on signal** — "too vertical" means add columns, "flat" means add visual interest, "broken" means fix layout
4. **Don't get attached** — the first design is rarely the final one

Common user signals and their meanings:
- "Plano" / "flat" → Add visual hierarchy, cards, subtle backgrounds
- "Desalineada" / "broken" → Fix grid/flex alignment, check column widths
- "No me convence" → Try a different layout direction (more horizontal, different nav position)
- "Perfecto" → Stop iterating, move to functionality

## Dark Theme SaaS Palette

For dark-mode SaaS products, use these proven values:

| Element | Value | Usage |
|---------|-------|-------|
| Background | `#0f172a` | Page background |
| Surface | `rgba(15, 23, 42, 0.5)` | Cards, panels |
| Border | `#1e293b` | Card borders |
| Border hover | `#3f3f46` | Interactive elements |
| Text primary | `#f8fafc` | Headings |
| Text secondary | `#94a3b8` | Body text |
| Text tertiary | `#64748b` | Labels, metadata |
| Accent | `#7c3aed` | Primary actions |
| Success | `#10b981` | Configured, active |
| Error | `#ef4444` | Not configured, failed |

## Verification

- [ ] Works without external APIs (manual fallback)
- [ ] Service status clearly visible for each integration
- [ ] Navigation between Dashboard/History/Settings works
- [ ] Copy-to-clipboard for generated content
- [ ] Inline styles render correctly if Tailwind fails

## See Also

- `references/session-2026-08-31.md` — Real implementation example: "Mis Redes Sociales" SaaS platform built with these patterns. Contains user feedback signals, file structure, and endpoint catalog.
