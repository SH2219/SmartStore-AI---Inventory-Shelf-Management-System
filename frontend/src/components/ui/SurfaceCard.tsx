import type { PropsWithChildren } from 'react'
import { cn } from '../../lib/cn'

type Props = PropsWithChildren<{
  className?: string
}>

export function SurfaceCard({ children, className }: Props) {
  return (
    <div
      className={cn(
        'rounded-[var(--radius-card)] border border-[var(--color-line)] bg-[var(--color-surface)] shadow-[var(--shadow-card)]',
        className,
      )}
    >
      {children}
    </div>
  )
}
