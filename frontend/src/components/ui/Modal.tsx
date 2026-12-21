import { AnimatePresence, motion } from 'framer-motion'
import type { PropsWithChildren, ReactNode } from 'react'
import { Button } from './Button'

type Props = PropsWithChildren<{
  open: boolean
  title: string
  onClose: () => void
  footer?: ReactNode
}>

export function Modal({ open, title, onClose, footer, children }: Props) {
  return (
    <AnimatePresence>
      {open ? (
        <div className="fixed inset-0 z-50 flex items-end justify-center p-3 sm:items-center">
          <motion.button
            type="button"
            aria-label="Close dialog backdrop"
            className="absolute inset-0 bg-[#0a0b0d]/50 backdrop-blur-[2px]"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.18 }}
            onClick={onClose}
          />
          <motion.div
            role="dialog"
            aria-modal="true"
            className="relative z-10 w-full max-w-lg rounded-[var(--radius-card)] border border-[var(--color-line)] bg-[var(--color-surface)] shadow-[var(--shadow-elevated)]"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            transition={{ duration: 0.2, ease: 'easeOut' }}
          >
            <div className="flex items-center justify-between border-b border-[var(--color-line)] px-4 py-3.5 sm:px-5">
              <h2 className="text-base font-semibold tracking-tight">{title}</h2>
              <Button variant="ghost" onClick={onClose} type="button">
                Close
              </Button>
            </div>
            <div className="px-4 py-4 sm:px-5">{children}</div>
            {footer ? (
              <div className="flex justify-end gap-2 border-t border-[var(--color-line)] px-4 py-3.5 sm:px-5">
                {footer}
              </div>
            ) : null}
          </motion.div>
        </div>
      ) : null}
    </AnimatePresence>
  )
}
