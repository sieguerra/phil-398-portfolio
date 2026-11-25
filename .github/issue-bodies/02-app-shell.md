**Complexity: 50/100** — scope: 3 (global layout, theme, all primary routes); coupling: 2 (navigation contract for every workspace); risk: 1; uncertainty: 1; verification: 2 (route tests / smoke navigation)

## Problem

After scaffolding, the app still lacks the academic research workstation chrome specified for the portfolio: collapsible sidebar, top bar (current experiment, model status, breadcrumbs), light/dark themes, and route stubs for Dashboard, Timeline, Notebook, Weeks 1–7, Twin Earth, Experiment Runs, Dataset Library, Evidence Library, and Settings. Without this shell, weekly workspaces cannot be navigated consistently.

## Goal

Ship a polished, minimalist app shell with working navigation to every top-level destination (placeholder page content is fine), theme toggle, and responsive desktop/tablet layout matching the scientific aesthetic (neutral backgrounds, restrained accents, clear hierarchy).

## Approach

1. Establish design tokens (CSS variables / Tailwind theme): typography, spacing, light/dark.
2. Implement `AppLayout` with:
   - Collapsible sidebar sections: Main / Weekly Experiments / Independent Research / Research Tools
   - Top bar: breadcrumbs, model status indicator (from health or settings stub), current experiment label when applicable
3. Register React Router routes for all destinations; each renders a titled empty/placeholder state (no fake activity metrics).
4. Use accessible components (shadcn/ui or equivalent); Lucide icons.
5. Avoid cluttered cards, exaggerated gradients, and decorative noise.

## Acceptance criteria

- [ ] Every sidebar destination is reachable and shows a clear page title
- [ ] Sidebar collapses and expands without breaking layout
- [ ] Light and dark themes both work
- [ ] Top bar shows breadcrumbs for nested routes
- [ ] No fabricated dashboard statistics
- [ ] Basic navigation test or documented manual checklist passes

---
Created with LLM: Composer | high | Harness: Claude Code
