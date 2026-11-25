import { Link, useLocation } from 'react-router-dom'
import { matchNavItem } from '../lib/nav'
import { ModelStatus } from './ModelStatus'
import { ThemeToggle } from './ThemeToggle'

function breadcrumbsFor(pathname: string): { label: string; to?: string }[] {
  const crumbs: { label: string; to?: string }[] = [{ label: 'Lab', to: '/' }]
  const item = matchNavItem(pathname)
  if (!item) {
    crumbs.push({ label: 'Not found' })
    return crumbs
  }
  if (item.to === '/') {
    crumbs.push({ label: 'Dashboard' })
    return crumbs
  }
  if (pathname.startsWith('/weeks/')) {
    crumbs.push({ label: 'Weekly Experiments' })
    crumbs.push({ label: item.breadcrumb })
    const section = pathname.split('/')[3]
    if (section) {
      crumbs.push({ label: section.replace(/-/g, ' ') })
    }
    return crumbs
  }
  crumbs.push({ label: item.breadcrumb })
  return crumbs
}

export function TopBar() {
  const { pathname } = useLocation()
  const crumbs = breadcrumbsFor(pathname)
  const item = matchNavItem(pathname)
  const experimentLabel =
    item?.to.startsWith('/weeks/') || item?.to === '/twin-earth'
      ? item.breadcrumb
      : 'No experiment selected'

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] bg-[var(--card)] px-4 py-3">
      <div className="min-w-0 space-y-1">
        <nav aria-label="Breadcrumb" className="text-xs text-[var(--muted)]">
          <ol className="m-0 flex list-none flex-wrap items-center gap-1 p-0">
            {crumbs.map((crumb, index) => (
              <li key={`${crumb.label}-${index}`} className="flex items-center gap-1">
                {index > 0 && <span aria-hidden>/</span>}
                {crumb.to && index < crumbs.length - 1 ? (
                  <Link to={crumb.to} className="text-[var(--muted)] hover:text-[var(--fg)]">
                    {crumb.label}
                  </Link>
                ) : (
                  <span className="text-[var(--fg)]">{crumb.label}</span>
                )}
              </li>
            ))}
          </ol>
        </nav>
        <p className="m-0 truncate text-sm text-[var(--muted)]">
          Current experiment:{' '}
          <span className="text-[var(--fg)]">{experimentLabel}</span>
        </p>
      </div>
      <div className="flex items-center gap-3">
        <ModelStatus />
        <ThemeToggle />
      </div>
    </header>
  )
}
