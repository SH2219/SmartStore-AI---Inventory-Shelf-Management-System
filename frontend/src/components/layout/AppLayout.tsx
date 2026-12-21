import { AnimatePresence, motion } from 'framer-motion'
import {
  Boxes,
  LayoutDashboard,
  Lightbulb,
  LogOut,
  Menu,
  Package,
  Receipt,
  ShoppingCart,
  Sparkles,
  Store,
  Tags,
  Truck,
  Warehouse,
  X,
} from 'lucide-react'
import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '../../app/hooks'
import { logout } from '../../features/auth/authSlice'
import { useLogoutMutation, useMeQuery } from '../../features/auth/authApi'
import { cn } from '../../lib/cn'
import { Button } from '../ui/Button'

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/stores', label: 'Stores', icon: Store },
  { to: '/categories', label: 'Categories', icon: Tags },
  { to: '/product-types', label: 'Product types', icon: Tags },
  { to: '/products', label: 'Products', icon: Package },
  { to: '/vendors', label: 'Vendors', icon: Truck },
  { to: '/compartments', label: 'Compartments', icon: Warehouse },
  { to: '/inventory', label: 'Inventory', icon: Boxes },
  { to: '/purchases', label: 'Purchases', icon: ShoppingCart },
  { to: '/bills', label: 'Bills', icon: Receipt },
  { to: '/suggestions', label: 'Suggestions', icon: Lightbulb },
  { to: '/ai', label: 'AI Ask', icon: Sparkles },
]

export function AppLayout() {
  const [open, setOpen] = useState(false)
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const refreshToken = useAppSelector((state) => state.auth.refreshToken)
  const { data: user } = useMeQuery()
  const [logoutRequest] = useLogoutMutation()

  async function handleLogout() {
    try {
      if (refreshToken) await logoutRequest({ refresh_token: refreshToken })
    } catch {
      // Local logout still proceeds if the API call fails.
    }
    dispatch(logout())
    navigate('/login')
  }

  const nav = (
    <nav className="flex flex-1 flex-col gap-0.5 p-3">
      {navItems.map((item) => {
        const Icon = item.icon
        return (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            onClick={() => setOpen(false)}
            className={({ isActive }) =>
              cn(
                'group flex cursor-pointer items-center gap-3 rounded-[var(--radius-control)] px-3 py-2.5 text-sm font-medium transition duration-200',
                isActive
                  ? 'bg-[var(--color-sidebar-elevated)] text-[var(--color-sidebar-active)] shadow-[inset_0_0_0_1px_rgba(255,255,255,0.06)]'
                  : 'text-[var(--color-sidebar-text)] hover:bg-white/[0.04] hover:text-white',
              )
            }
          >
            {({ isActive }) => (
              <>
                <Icon
                  size={18}
                  className={cn(
                    'shrink-0 transition',
                    isActive ? 'text-[var(--color-brass)]' : 'opacity-80 group-hover:opacity-100',
                  )}
                />
                {item.label}
              </>
            )}
          </NavLink>
        )
      })}
    </nav>
  )

  const brandBlock = (
    <div className="border-b border-white/[0.06] px-5 py-5">
      <p className="brand-mark text-[10px] font-semibold uppercase">SmartStore</p>
      <h1 className="mt-1.5 text-lg font-semibold tracking-tight text-white">
        Operations Console
      </h1>
      <p className="mt-1 text-xs text-[var(--color-sidebar-text)]">Inventory & shelf intelligence</p>
    </div>
  )

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[268px_1fr]">
      <aside className="hidden bg-[var(--color-sidebar)] lg:flex lg:flex-col">
        {brandBlock}
        {nav}
        <div className="border-t border-white/[0.06] p-4">
          <div className="rounded-[var(--radius-control)] bg-[var(--color-sidebar-elevated)] p-3">
            <p className="truncate text-sm font-medium text-white">
              {user?.full_name ?? 'Signed in'}
            </p>
            <p className="mt-0.5 truncate text-xs text-[var(--color-sidebar-text)]">
              {user?.email}
            </p>
            <Button
              variant="secondary"
              className="mt-3 w-full border-white/10 bg-transparent text-white hover:bg-white/10"
              onClick={handleLogout}
            >
              <LogOut size={16} />
              Logout
            </Button>
          </div>
        </div>
      </aside>

      <div className="min-w-0">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-[var(--color-line)] bg-white/80 px-4 py-3 backdrop-blur-md lg:hidden">
          <div>
            <p className="brand-mark text-[10px] font-semibold uppercase">SmartStore</p>
            <p className="text-sm font-semibold tracking-tight">Operations</p>
          </div>
          <Button variant="secondary" onClick={() => setOpen((value) => !value)}>
            {open ? <X size={18} /> : <Menu size={18} />}
          </Button>
        </header>

        <AnimatePresence>
          {open ? (
            <motion.div
              className="fixed inset-0 z-30 bg-[#0a0b0d]/55 backdrop-blur-[2px] lg:hidden"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setOpen(false)}
            >
              <motion.aside
                className="flex h-full w-[84%] max-w-xs flex-col bg-[var(--color-sidebar)]"
                initial={{ x: -24, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                exit={{ x: -16, opacity: 0 }}
                transition={{ duration: 0.2 }}
                onClick={(event) => event.stopPropagation()}
              >
                {brandBlock}
                {nav}
              </motion.aside>
            </motion.div>
          ) : null}
        </AnimatePresence>

        <main className="px-4 py-5 sm:px-6 lg:px-8 lg:py-8">
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.22, ease: 'easeOut' }}
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  )
}
