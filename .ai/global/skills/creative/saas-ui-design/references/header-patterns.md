# Header Patterns from Session

## Problem
User had a flat, generic header that didn't look premium. Multiple iterations were needed to get it right.

## Solution
Created a premium SaaS header with:
- Sticky positioning with backdrop-blur-xl
- Logo with gradient accent (violet-to-indigo)
- Nav links with Lucide icons
- Status indicator with pulse animation
- CTA button with gradient + hover shadow
- Mobile menu toggle

## Key Insight
The user explicitly asked to "busca ideas para mejorarlo" and mentioned "no me convence para nada". This signals that header design is critical and generic solutions don't work. The final version was based on research into Linear, Vercel, Supabase header patterns.

## Code Pattern

```tsx
<header className="sticky top-0 z-50 backdrop-blur-xl bg-slate-950/80 border-b border-slate-800/60">
  <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
    {/* Left: Logo + Nav */}
    <div className="flex items-center gap-8">
      <a href="/" className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center">
          <Zap className="w-4 h-4 text-white" />
        </div>
        <span className="text-sm font-semibold text-white">Product</span>
      </a>
      <nav className="hidden md:flex items-center gap-1">
        <a href="#" className="px-3 py-2 rounded-lg text-sm font-medium text-white bg-white/5">
          Dashboard
        </a>
        <a href="#" className="px-3 py-2 rounded-lg text-sm font-medium text-slate-400 hover:text-white hover:bg-white/5">
          Settings
        </a>
      </nav>
    </div>

    {/* Right: Status + CTA */}
    <div className="flex items-center gap-3">
      <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20">
        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
        <span className="text-xs font-medium text-emerald-400">Active</span>
      </div>
      <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-gradient-to-r from-violet-600 to-indigo-600 text-white text-sm font-medium hover:shadow-lg hover:shadow-violet-500/25 transition-all">
        <Sparkles className="w-4 h-4" />
        New
      </button>
    </div>
  </div>
</header>
```

## Common Mistakes to Avoid
- Flat header without backdrop-blur (looks amateur)
- Logo without visual interest (use gradient or distinctive shape)
- Nav links without icons (harder to scan)
- Missing status indicator (users want system state awareness)
- CTA without gradient/shadow (doesn't stand out)
- No mobile menu (breaks on small screens)

## Color Palette Used
- Background: `bg-slate-950` (#020617)
- Card: `bg-slate-900/50` with `border-slate-800`
- Text primary: `text-white`
- Text secondary: `text-slate-400`
- Text tertiary: `text-slate-500`
- Accent: `bg-violet-500/10` with `text-violet-400`
- Success: `bg-emerald-500/10` with `text-emerald-400`