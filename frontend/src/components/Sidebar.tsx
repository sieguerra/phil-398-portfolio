import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { ChevronDown, PanelLeftClose, PanelLeftOpen, Sparkles } from 'lucide-react'
import { moreNav, primaryNav, type NavItem } from '../lib/nav'

type SidebarProps = {
  collapsed: boolean
  onToggle: () => void
}

function Item({ item, collapsed }: { item: NavItem; collapsed: boolean }) {
  const Icon = item.icon
  return (
    <NavLink
      to={item.to}
      end={item.to === '/'}
      title={item.label}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-xl px-3 py-2.5 text-[0.95rem] no-underline transition-colors ${
          collapsed ? 'justify-center' : ''
        } ${
          isActive
            ? 'bg-[var(--accent-soft)] font-medium text-[var(--accent)]'
            : 'text-[var(--muted)] hover:bg-[var(--hover)] hover:text-[var(--fg)]'
        }`
      }
    >
      <Icon className="h-[1.15rem] w-[1.15rem] shrink-0" aria-hidden />
      {!collapsed && <span className="truncate">{item.label}</span>}
    </NavLink>
  )
}

export function Sidebar({ collapsed, onToggle }: SidebarProps) {
  const [showMore, setShowMore] = useState(false)

  return (
    <aside
      className={`flex h-screen flex-col border-r border-[var(--border)] bg-[var(--sidebar)] transition-[width] duration-200 ${
        collapsed ? 'w-[4.5rem]' : 'w-64'
      }`}
      aria-label="Main menu"
    >
      <div
        className={`flex items-center px-4 pt-5 pb-6 ${
          collapsed ? 'justify-center' : 'justify-between'
        }`}
      >
        {!collapsed && (
          <div className="flex items-center gap-2.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[var(--accent)] text-[var(--on-accent)]">
              <Sparkles className="h-4 w-4" aria-hidden />
            </span>
            <div className="leading-tight">
              <p className="m-0 text-sm font-semibold">Meaning Lab</p>
              <p className="m-0 text-xs text-[var(--muted)]">PHIL 398</p>
            </div>
          </div>
        )}
        <button
          type="button"
          onClick={onToggle}
          className="rounded-lg p-1.5 text-[var(--muted)] hover:bg-[var(--hover)] hover:text-[var(--fg)]"
          aria-label={collapsed ? 'Expand menu' : 'Collapse menu'}
        >
          {collapsed ? (
            <PanelLeftOpen className="h-4 w-4" />
          ) : (
            <PanelLeftClose className="h-4 w-4" />
          )}
        </button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3">
        {primaryNav.map((item) => (
          <Item key={item.to} item={item} collapsed={collapsed} />
        ))}

        {!collapsed && (
          <div className="pt-6">
            <button
              type="button"
              onClick={() => setShowMore((v) => !v)}
              className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-xs font-medium tracking-wide text-[var(--muted)] uppercase hover:text-[var(--fg)]"
              aria-expanded={showMore}
            >
              Later weeks &amp; more
              <ChevronDown
                className={`h-4 w-4 transition-transform ${showMore ? 'rotate-180' : ''}`}
              />
            </button>
            {showMore && (
              <div className="mt-1 space-y-1">
                {moreNav.map((item) => (
                  <Item key={item.to} item={item} collapsed={false} />
                ))}
              </div>
            )}
          </div>
        )}
      </nav>
    </aside>
  )
}
