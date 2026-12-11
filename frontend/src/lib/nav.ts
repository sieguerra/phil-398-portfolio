import type { LucideIcon } from 'lucide-react'
import {
  BookOpen,
  CalendarRange,
  FlaskConical,
  Globe2,
  History,
  House,
  Library,
  ListChecks,
  NotebookPen,
  Scale,
  Settings,
} from 'lucide-react'

export type NavItem = {
  label: string
  to: string
  icon: LucideIcon
  title: string
}

export const WEEK_TOPICS: Record<number, string> = {
  1: 'Meaning and Representation',
  2: 'Linguistic Norms',
  3: 'Language in Use',
  4: 'Speech Acts and Agency',
  5: 'Reference and the World',
  6: 'Logical Space of Reasons',
  7: 'Inferentialism Revisited',
}

export const primaryNav: NavItem[] = [
  { label: 'Home', to: '/', icon: House, title: 'Home' },
  { label: 'INCE (Brandom)', to: '/ince', icon: Scale, title: 'INCE Brandom experiment' },
  { label: 'Week 1 study', to: '/weeks/1', icon: FlaskConical, title: 'Week 1 study' },
  { label: 'Sentences', to: '/datasets', icon: ListChecks, title: 'Test sentences' },
  { label: 'Notebook', to: '/notebook', icon: NotebookPen, title: 'Notebook' },
  { label: 'Settings', to: '/settings', icon: Settings, title: 'Settings' },
]

export const moreNav: NavItem[] = [
  ...[2, 3, 4, 5, 6, 7].map((week) => ({
    label: `Week ${week} · ${WEEK_TOPICS[week]}`,
    to: `/weeks/${week}`,
    icon: BookOpen,
    title: `Week ${week}`,
  })),
  { label: 'Twin Earth project', to: '/twin-earth', icon: Globe2, title: 'Twin Earth project' },
  { label: 'Past runs', to: '/runs', icon: History, title: 'Past runs' },
  { label: 'Evidence', to: '/evidence', icon: Library, title: 'Evidence' },
  { label: 'Timeline', to: '/timeline', icon: CalendarRange, title: 'Timeline' },
]

export const allNavItems: NavItem[] = [...primaryNav, ...moreNav]

export function matchNavItem(pathname: string): NavItem | undefined {
  if (pathname === '/') return primaryNav[0]
  return allNavItems
    .filter((i) => i.to !== '/')
    .find((i) => pathname === i.to || pathname.startsWith(`${i.to}/`))
}
