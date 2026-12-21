import { cn } from '../../lib/cn'

export function StatusBadge({
  label,
  tone = 'neutral',
}: {
  label: string
  tone?: 'neutral' | 'success' | 'warning'
}) {
  return (
    <span
      className={cn(
        'inline-flex rounded-full px-2.5 py-1 text-[11px] font-semibold tracking-wide',
        tone === 'success' &&
          'bg-[var(--color-success-soft)] text-[var(--color-success)]',
        tone === 'warning' &&
          'bg-[var(--color-warning-soft)] text-[var(--color-warning)]',
        tone === 'neutral' && 'bg-[#f0f1f4] text-[#4b5160]',
      )}
    >
      {label}
    </span>
  )
}
