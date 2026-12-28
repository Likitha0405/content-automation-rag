import { useEffect } from 'react'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const loadingScreen = <p role="status" className="p-8">Checking your session...</p>

export function ProtectedRoute() {
  const { user, loading, refresh } = useAuth()
  const { pathname } = useLocation()

  // Re-check the session on each page change, to pick up expiry and role changes
  useEffect(() => {
    refresh()
  }, [pathname])

  if (loading) return loadingScreen
  return user ? <Outlet /> : <Navigate to="/login" replace />
}

export function GuestRoute() {
  const { user, loading } = useAuth()
  if (loading) return loadingScreen
  return user ? <Navigate to="/" replace /> : <Outlet />
}

export function RequirePermission({ permission, children }) {
  const { user } = useAuth()
  if (permission && !user.permissions.includes(permission)) {
    return (
      <>
        <h1 className="font-serif text-4xl">Access denied</h1>
        <p className="mt-3 text-olive-dark">Your role does not allow this page. Ask your admin if you need it.</p>
      </>
    )
  }
  return children
}