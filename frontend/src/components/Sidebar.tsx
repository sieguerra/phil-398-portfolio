import { NavLink } from 'react-router-dom'
import { ChevronsLeft, ChevronsRight } from 'lucide-react'
import { brandIcon as BrandIcon, navSections } from '../lib/nav'

type SidebarProps = {
  collapsed: boolean
  onToggle: () => void
}

export function Sidebar({ collapsed, onToggle }: SidebarProps) {
  return (
    <aside
      className={`flex h-full flex-col border-r border-[var(--border)] bg-[var(--sidebar)] transition-[width] duration-200 ${
        collapsed ? 'w-[4.25rem]' : 'w-72'
      }`}
      aria-label="Primary"
    >
      <div
        className={`flex items-center border-b border-[var(--border)] px-3 py-4 ${
          collapsed ? 'justify-center' : 'justify-between gap-2'
        }`}
      >
        {!collapsed && (
          <div className="min-w-0">
            <div className="flex items-center gap-2 text-[var(--fg)]">
              <BrandIcon className="h-4 w-4 shrink-0 text-[var(--accent)]" aria-hidden />
              <span className="truncate text-sm font-medium tracking-tight">
                Language &amp; Meaning Lab
              </span>
            </div>
            <p className="mt-1 truncate text-xs text-[var(--muted)]">PHIL 398</p>
          </div>
        )}
        <button
          type="button"
          onClick={onToggle}
          className="rounded-md border border-[var(--border)] p-1.5 text-[var(--muted)] hover:text-[var(--fg)]"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          aria-expanded={!collapsed}
        >
          {collapsed ? (
            <ChevronsRight className="h-4 w-4" />
          ) : (
            <ChevronsLeft className="h-4 w-4" />
          )}
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-3" aria-label="Research navigation">
        {navSections.map((section) => (
          <div key={section.id} className="mb-4">
            {!collapsed && (
              <p className="mb-1 px-2 text-[0.65rem] font-medium tracking-wider text-[var(--muted)] uppercase">
                {section.label}
              </p>
            )}
            <ul className="m-0 list-none space-y-0.5 p-0">
              {section.items.map((item) => {
                const Icon = item.icon
                return (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      end={item.to === '/'}
                      title={item.label}
                      className={({ isActive }) =>
                        `flex items-center gap-2 rounded-md px-2 py-2 text-sm no-underline transition-colors ${
                          collapsed ? 'justify-center' : ''
                        } ${
                          isActive
                            ? 'bg-[var(--accent-soft)] text-[var(--accent)]'
                            : 'text-[var(--muted)] hover:bg-[var(--hover)] hover:text-[var(--fg)]'
                        }`
                      }
                    >
                      <Icon className="h-4 w-4 shrink-0" aria-hidden />
                      {!collapsed && (
                        <span className="truncate leading-snug">{item.label}</span>
                      )}
                    </NavLink>
                  </li>
                )
              })}
            </ul>
          </div>
        ))}
      </nav>
    </aside>
  )
}
