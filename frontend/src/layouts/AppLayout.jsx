import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import Sidebar from '../components/Sidebar'
import Navbar from '../components/Navbar'

export default function AppLayout() {
  const [open, setOpen] = useState(false)

  return (
    <div className="min-h-screen">
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="md:pl-56">
        <Navbar onMenu={() => setOpen(true)} />
        <main className="p-5 md:p-10">
          <Outlet />
        </main>
      </div>
    </div>
  )
}