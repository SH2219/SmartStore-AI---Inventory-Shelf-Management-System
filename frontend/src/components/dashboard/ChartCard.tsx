import type { PropsWithChildren, ReactNode } from 'react'
import { SurfaceCard } from '../ui/SurfaceCard'

type Props = PropsWithChildren<{
  title: string
  subtitle?: string
  action?: ReactNode
  className?: string
}>

export function ChartCard({ title, subtitle, action, className, children }: Props) {
  return (
    <SurfaceCard className={`overflow-hidden ${className ?? ''}`}>
      <div className="flex items-start justify-between gap-3 border-b border-[var(--color-line)] px-4 py-4 sm:px-5">
        <div>
          <h2 className="text-base font-semibold tracking-tight text-[var(--color-ink)]">
            {title}
          </h2>
          {subtitle ? (
            <p className="mt-1 text-sm text-[var(--color-muted)]">{subtitle}</p>
          ) : null}
        </div>
        {action}
      </div>
      <div className="px-2 pb-3 pt-2 sm:px-3 sm:pb-4">{children}</div>
    </SurfaceCard>
  )
}
