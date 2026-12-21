export function EmptyState({ title, description }: { title: string; description: string }) {
  return (
    <div className="px-4 py-14 text-center">
      <div className="mx-auto mb-4 h-10 w-10 rounded-full bg-[var(--color-accent-soft)] ring-1 ring-[var(--color-line)]" />
      <h3 className="text-base font-semibold tracking-tight text-[var(--color-ink)]">{title}</h3>
      <p className="mx-auto mt-1.5 max-w-md text-sm leading-relaxed text-[var(--color-muted)]">
        {description}
      </p>
    </div>
  )
}
