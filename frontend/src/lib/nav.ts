import type { LucideIcon } from 'lucide-react'
import {
  Beaker,
  BookOpen,
  CalendarRange,
  Database,
  FolderOpen,
  Globe2,
  LayoutDashboard,
  Library,
  Settings,
  Sparkles,
} from 'lucide-react'

export type NavItem = {
  label: string
  to: string
  icon: LucideIcon
  breadcrumb: string
}

export type NavSection = {
  id: string
  label: string
  items: NavItem[]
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

export const navSections: NavSection[] = [
  {
    id: 'main',
    label: 'Main',
    items: [
      {
        label: 'Dashboard',
        to: '/',
        icon: LayoutDashboard,
        breadcrumb: 'Dashboard',
      },
      {
        label: 'Research Timeline',
        to: '/timeline',
        icon: CalendarRange,
        breadcrumb: 'Research Timeline',
      },
      {
        label: 'Research Notebook',
        to: '/notebook',
        icon: BookOpen,
        breadcrumb: 'Research Notebook',
      },
    ],
  },
  {
    id: 'weeks',
    label: 'Weekly Experiments',
    items: [1, 2, 3, 4, 5, 6, 7].map((week) => ({
      label: `Week ${week} — ${WEEK_TOPICS[week]}`,
      to: `/weeks/${week}`,
      icon: Beaker,
      breadcrumb: `Week ${week}`,
    })),
  },
  {
    id: 'independent',
    label: 'Independent Research',
    items: [
      {
        label: 'Twin Earth Project',
        to: '/twin-earth',
        icon: Globe2,
        breadcrumb: 'Twin Earth Project',
      },
    ],
  },
  {
    id: 'tools',
    label: 'Research Tools',
    items: [
      {
        label: 'Experiment Runs',
        to: '/runs',
        icon: Sparkles,
        breadcrumb: 'Experiment Runs',
      },
      {
        label: 'Dataset Library',
        to: '/datasets',
        icon: Database,
        breadcrumb: 'Dataset Library',
      },
      {
        label: 'Evidence Library',
        to: '/evidence',
        icon: Library,
        breadcrumb: 'Evidence Library',
      },
      {
        label: 'Settings',
        to: '/settings',
        icon: Settings,
        breadcrumb: 'Settings',
      },
    ],
  },
]

export const allNavItems: NavItem[] = navSections.flatMap((s) => s.items)

export function matchNavItem(pathname: string): NavItem | undefined {
  if (pathname === '/') {
    return allNavItems.find((i) => i.to === '/')
  }
  return allNavItems
    .filter((i) => i.to !== '/')
    .find((i) => pathname === i.to || pathname.startsWith(`${i.to}/`))
}

export const brandIcon = FolderOpen
