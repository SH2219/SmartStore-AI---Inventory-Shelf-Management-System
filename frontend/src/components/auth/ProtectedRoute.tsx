import { Navigate, Outlet } from 'react-router-dom'
import { useAppSelector } from '../../app/hooks'
import { useMeQuery } from '../../features/auth/authApi'

export function ProtectedRoute() {
  const token = useAppSelector((state) => state.auth.accessToken)
  const { isLoading, isError } = useMeQuery(undefined, { skip: !token })

  if (!token) return <Navigate to="/login" replace />
  if (isLoading) {
    return (
      <div className="grid min-h-screen place-items-center text-sm text-[var(--color-muted)]">
        Checking session…
      </div>
    )
  }
  if (isError) return <Navigate to="/login" replace />
  return <Outlet />
}
