import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Menu } from 'lucide-react'
import { navigation } from '../routes/navigation'
import { useAuth } from '../context/AuthContext'
import { errorMessage } from '../utils/errors'

export default function Navbar({ onMenu }) {
  const { pathname } = useLocation()
  const { user, logout } = useAuth()
  const [error, setError] = useState('')
  const page = navigation.find((item) => item.path === pathname)

  return (
    <header className="flex min-h-14 flex-wrap items-center gap-3 border-b border-line px-5 py-2 md:px-10">
      <button className="md:hidden" onClick={onMenu} aria-label="Open menu">
        <Menu size={22} />
      </button>
      <span className="text-olive-dark">{page?.label ?? 'Page not found'}</span>
      <div className="ml-auto flex items-center gap-4">
        <span role="status" className="text-orange-dark">{error}</span>
        <span className="font-semibold">{user?.full_name}</span>
        <button
          onClick={() => logout().catch((e) => setError(errorMessage(e)))}
          className="rounded border border-ink px-3 py-1.5 hover:bg-parchment"
        >
          Log out
        </button>
      </div>
    </header>
  )
}