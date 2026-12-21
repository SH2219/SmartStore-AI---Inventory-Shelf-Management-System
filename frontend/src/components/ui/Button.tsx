import type { ButtonHTMLAttributes } from 'react'
import { cn } from '../../lib/cn'

type Variant = 'primary' | 'secondary' | 'danger' | 'ghost'

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: Variant
}

const styles: Record<Variant, string> = {
  primary:
    'bg-[var(--color-accent)] text-white shadow-sm hover:bg-[var(--color-accent-hover)] disabled:bg-zinc-400',
  secondary:
    'border border-[var(--color-line)] bg-[var(--color-surface)] text-[var(--color-ink)] hover:bg-[#f5f6f8]',
  danger:
    'bg-[var(--color-danger)] text-white hover:bg-[#912018] disabled:bg-rose-300',
  ghost: 'bg-transparent text-[var(--color-muted)] hover:bg-[#f0f1f4] hover:text-[var(--color-ink)]',
}

export function Button({ className, variant = 'primary', ...props }: Props) {
  return (
    <button
      className={cn(
        'inline-flex cursor-pointer items-center justify-center gap-2 rounded-[var(--radius-control)] px-3.5 py-2.5 text-sm font-semibold tracking-tight transition duration-200 ease-out disabled:cursor-not-allowed',
        styles[variant],
        className,
      )}
      {...props}
    />
  )
}
