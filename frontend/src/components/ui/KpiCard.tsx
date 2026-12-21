import type { ReactNode } from 'react'
import { SurfaceCard } from './SurfaceCard'

export function KpiCard({
  label,
  value,
  hint,
  icon,
}: {
  label: string
  value: string | number
  hint?: string
  icon?: ReactNode
}) {
  return (
    <SurfaceCard className="p-4 transition duration-200 hover:-translate-y-0.5 hover:shadow-[var(--shadow-elevated)] sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-[0.16em] text-[var(--color-muted)]">
            {label}
          </p>
          <p className="mt-2.5 text-[1.75rem] font-semibold tracking-[-0.03em] text-[var(--color-ink)]">
            {value}
          </p>
          {hint ? <p className="mt-1.5 text-xs text-[var(--color-muted)]">{hint}</p> : null}
        </div>
        {icon ? (
          <div className="rounded-[var(--radius-control)] bg-[var(--color-accent-soft)] p-2.5 text-[var(--color-brass)]">
            {icon}
          </div>
        ) : null}
      </div>
    </SurfaceCard>
  )
}
