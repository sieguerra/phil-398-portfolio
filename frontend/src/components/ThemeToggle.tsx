import { Monitor, Moon, Sun } from 'lucide-react'
import { useTheme, type ThemeMode } from '../lib/theme'

const LABELS: Record<ThemeMode, string> = {
  light: 'Light',
  dark: 'Dark',
  system: 'System',
}

export function ThemeToggle() {
  const { mode, cycleMode } = useTheme()
  const Icon = mode === 'light' ? Sun : mode === 'dark' ? Moon : Monitor

  return (
    <button
      type="button"
      onClick={cycleMode}
      className="inline-flex items-center gap-2 rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 py-1.5 text-sm text-[var(--fg)] hover:border-[var(--accent)]"
      aria-label={`Theme: ${LABELS[mode]}. Click to change.`}
      title={`Theme: ${LABELS[mode]}`}
    >
      <Icon className="h-4 w-4" aria-hidden />
      <span className="hidden sm:inline">{LABELS[mode]}</span>
    </button>
  )
}
