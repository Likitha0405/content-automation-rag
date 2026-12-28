import { NavLink } from 'react-router-dom'
import { X } from 'lucide-react'
import { navigation } from '../routes/navigation'
import { useAuth } from '../context/AuthContext'

export default function Sidebar({ open, onClose }) {
  const { user } = useAuth()
  const visible = navigation.filter((item) => !item.permission || user.permissions.includes(item.permission))

  return (
    <aside className={`fixed inset-y-0 left-0 z-20 w-56 overflow-y-auto border-r border-line bg-parchment p-4 transition-all md:visible md:translate-x-0 ${open ? 'translate-x-0' : 'invisible -translate-x-full'}`}>
      <div className="mb-8 flex items-center justify-between">
        <span className="font-serif text-2xl">Content Desk</span>
        <button className="md:hidden" onClick={onClose} aria-label="Close menu">
          <X size={20} />
        </button>
      </div>
      <nav className="space-y-1">
        {visible.map(({ path, label, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 border-l-2 px-3 py-2 transition-colors ${isActive ? 'border-orange bg-paper font-semibold' : 'border-transparent hover:bg-paper'}`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}