import { useLocation } from 'react-router-dom'
import { matchNavItem } from '../lib/nav'
import { ThemeToggle } from './ThemeToggle'

export function TopBar() {
  const { pathname } = useLocation()
  const title = pathname === '/' ? '' : (matchNavItem(pathname)?.title ?? '')

  return (
    <header className="flex items-center justify-between px-6 pt-5 pb-2 sm:px-10">
      <p className="m-0 text-sm text-[var(--muted)]">{title}</p>
      <ThemeToggle />
    </header>
  )
}
