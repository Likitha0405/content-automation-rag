import { useEffect } from 'react'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { getMe } from '../services/authService'

const loadingScreen = <p role="status" className="p-8">Checking your session...</p>

export function ProtectedRoute() {
  const { user, loading } = useAuth()
  const { pathname } = useLocation()

  // Re-check the session on each page change, so an expired token is noticed
  useEffect(() => {
    getMe().catch(() => {})
  }, [pathname])

  if (loading) return loadingScreen
  return user ? <Outlet /> : <Navigate to="/login" replace />
}

export function GuestRoute() {
  const { user, loading } = useAuth()
  if (loading) return loadingScreen
  return user ? <Navigate to="/" replace /> : <Outlet />
}