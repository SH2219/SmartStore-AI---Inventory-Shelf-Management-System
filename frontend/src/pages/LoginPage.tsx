import { motion } from 'framer-motion'
import { type FormEvent, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'
import { useAppDispatch, useAppSelector } from '../app/hooks'
import { setCredentials } from '../features/auth/authSlice'
import { useLoginMutation, useRegisterMutation } from '../features/auth/authApi'
import { Button } from '../components/ui/Button'
import { FieldLabel, TextInput } from '../components/ui/Field'
import { SurfaceCard } from '../components/ui/SurfaceCard'
import { getErrorMessage } from '../lib/errors'

export function LoginPage() {
  const token = useAppSelector((state) => state.auth.accessToken)
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('rag-tester@smartstore.local')
  const [password, setPassword] = useState('TestPass123!')
  const [fullName, setFullName] = useState('RAG Tester')
  const [login, { isLoading: loggingIn }] = useLoginMutation()
  const [register, { isLoading: registering }] = useRegisterMutation()

  if (token) return <Navigate to="/" replace />

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    try {
      if (mode === 'register') {
        await register({
          email,
          password,
          full_name: fullName,
          role: 'admin',
        }).unwrap()
        toast.success('Account created. Signing you in…')
      }
      const tokens = await login({ email, password }).unwrap()
      dispatch(
        setCredentials({
          accessToken: tokens.access_token,
          refreshToken: tokens.refresh_token,
        }),
      )
      toast.success('Welcome back')
      navigate('/')
    } catch (error) {
      toast.error(getErrorMessage(error, 'Authentication failed'))
    }
  }

  return (
    <div className="relative grid min-h-screen overflow-hidden lg:grid-cols-2">
      <div className="relative hidden flex-col justify-between bg-[var(--color-sidebar)] px-10 py-12 text-white lg:flex">
        <div
          className="pointer-events-none absolute inset-0"
          style={{
            background:
              'radial-gradient(ellipse 70% 50% at 20% 20%, rgba(176,141,87,0.22), transparent 55%), radial-gradient(ellipse 50% 40% at 90% 80%, rgba(255,255,255,0.05), transparent 50%)',
          }}
        />
        <div className="relative">
          <p className="brand-mark text-[11px] font-semibold uppercase">SmartStore AI</p>
          <h1 className="mt-8 max-w-md text-4xl font-semibold leading-[1.15] tracking-[-0.04em]">
            Inventory command, refined for modern retail.
          </h1>
          <p className="mt-4 max-w-sm text-sm leading-relaxed text-[var(--color-sidebar-text)]">
            Manage stores, shelves, and grounded AI guidance from one calm operations console.
          </p>
        </div>
        <div className="relative space-y-3 text-sm text-[var(--color-sidebar-text)]">
          <p className="flex items-center gap-2">
            <span className="h-px w-8 bg-[var(--color-brass)]" />
            Shelf placement with policy-aware AI
          </p>
          <p className="flex items-center gap-2">
            <span className="h-px w-8 bg-[var(--color-brass)]" />
            Unified stock, vendors, and compartments
          </p>
        </div>
      </div>

      <div className="relative grid place-items-center px-4 py-10 sm:px-8">
        <motion.div
          className="w-full max-w-md"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.28, ease: 'easeOut' }}
        >
          <SurfaceCard className="p-6 shadow-[var(--shadow-elevated)] sm:p-8">
            <p className="brand-mark text-[10px] font-semibold uppercase lg:hidden">SmartStore AI</p>
            <h1 className="mt-2 text-2xl font-semibold tracking-[-0.03em]">
              {mode === 'login' ? 'Sign in' : 'Create account'}
            </h1>
            <p className="mt-1.5 text-sm text-[var(--color-muted)]">
              Access your premium inventory workspace.
            </p>

            <form className="mt-7 space-y-4" onSubmit={onSubmit}>
              {mode === 'register' ? (
                <div>
                  <FieldLabel>Full name</FieldLabel>
                  <TextInput
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    required
                  />
                </div>
              ) : null}
              <div>
                <FieldLabel>Email</FieldLabel>
                <TextInput
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
              <div>
                <FieldLabel>Password</FieldLabel>
                <TextInput
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  minLength={6}
                />
              </div>
              <Button className="w-full" disabled={loggingIn || registering}>
                {loggingIn || registering
                  ? 'Please wait…'
                  : mode === 'login'
                    ? 'Sign in'
                    : 'Register & sign in'}
              </Button>
            </form>

            <button
              type="button"
              className="mt-5 text-sm font-medium text-[var(--color-brass)] transition hover:text-[var(--color-ink)]"
              onClick={() => setMode((value) => (value === 'login' ? 'register' : 'login'))}
            >
              {mode === 'login' ? 'Need an account? Register' : 'Already registered? Sign in'}
            </button>
          </SurfaceCard>
        </motion.div>
      </div>
    </div>
  )
}
