import { useLocation } from 'react-router-dom'
import { Menu } from 'lucide-react'
import { navigation } from '../routes/navigation'

export default function Navbar({ onMenu }) {
  const { pathname } = useLocation()
  const page = navigation.find((item) => item.path === pathname)

  return (
    <header className="flex h-14 items-center gap-3 border-b border-line px-5 md:px-10">
      <button className="md:hidden" onClick={onMenu} aria-label="Open menu">
        <Menu size={22} />
      </button>
      <span className="text-olive-dark">{page?.label ?? 'Page not found'}</span>
    </header>
  )
}