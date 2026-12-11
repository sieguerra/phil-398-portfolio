import { useQuery } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { fetchScenarioNetwork, fetchScenarios } from '../../services/inceApi'

const RELATION_COLORS: Record<string, string> = {
  commitment_preserving: '#2f6b5a',
  entitlement_preserving_defeasible: '#8a6d3b',
  incompatibility: '#a3433f',
  non_entailing: '#6b6860',
}

export function InceNetwork() {
  const scenarios = useQuery({ queryKey: ['ince-scenarios'], queryFn: fetchScenarios })
  const [scenarioId, setScenarioId] = useState('copper_familiar')
  const network = useQuery({
    queryKey: ['ince-network', scenarioId],
    queryFn: () => fetchScenarioNetwork(scenarioId),
  })

  const layout = useMemo(() => {
    const nodes = network.data?.network.nodes || []
    const width = 640
    const height = 360
    return nodes.map((node, i) => {
      const angle = (2 * Math.PI * i) / Math.max(nodes.length, 1)
      return {
        ...node,
        x: width / 2 + Math.cos(angle) * 140,
        y: height / 2 + Math.sin(angle) * 110,
      }
    })
  }, [network.data])

  const nodeMap = useMemo(() => Object.fromEntries(layout.map((n) => [n.id, n])), [layout])

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end gap-3">
        <label className="text-sm">
          Scenario
          <select
            className="mt-1 block rounded-lg border border-[var(--border)] bg-transparent px-3 py-2"
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
          >
            {(scenarios.data || []).map((s) => (
              <option key={s.id} value={s.id}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        <p className="m-0 text-sm text-[var(--muted)]">
          Researcher-defined theoretical relations (not observed model outputs).
        </p>
      </div>

      <svg viewBox="0 0 640 360" className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)]">
        {(network.data?.network.edges || []).map((edge, idx) => {
          const from = nodeMap[edge.from]
          const to = nodeMap[edge.to]
          if (!from || !to) return null
          return (
            <g key={idx}>
              <line
                x1={from.x}
                y1={from.y}
                x2={to.x}
                y2={to.y}
                stroke={RELATION_COLORS[edge.relation] || '#888'}
                strokeWidth={2}
                strokeDasharray={edge.relation === 'non_entailing' ? '4 4' : undefined}
              />
            </g>
          )
        })}
        {layout.map((node) => (
          <g key={node.id}>
            <circle cx={node.x} cy={node.y} r={18} fill="var(--accent-soft)" stroke="var(--accent)" />
            <text
              x={node.x}
              y={node.y + 32}
              textAnchor="middle"
              fontSize="10"
              fill="currentColor"
            >
              {node.label.length > 28 ? `${node.label.slice(0, 28)}…` : node.label}
            </text>
          </g>
        ))}
      </svg>

      <ul className="m-0 grid gap-2 text-sm md:grid-cols-2">
        <li>
          <span style={{ color: RELATION_COLORS.commitment_preserving }}>■</span> Commitment-preserving
        </li>
        <li>
          <span style={{ color: RELATION_COLORS.entitlement_preserving_defeasible }}>■</span>{' '}
          Defeasible entitlement-preserving
        </li>
        <li>
          <span style={{ color: RELATION_COLORS.incompatibility }}>■</span> Incompatibility
        </li>
        <li>
          <span style={{ color: RELATION_COLORS.non_entailing }}>■</span> Non-entailing / unsupported
        </li>
      </ul>

      <div className="space-y-2">
        {(network.data?.network.edges || []).map((edge, idx) => (
          <p key={idx} className="m-0 rounded-lg border border-[var(--border)] px-3 py-2 text-sm">
            <code>{edge.from}</code> → <code>{edge.to}</code> · {edge.relation}
            {edge.note ? <span className="text-[var(--muted)]"> — {edge.note}</span> : null}
          </p>
        ))}
      </div>
    </div>
  )
}
