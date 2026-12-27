import { Routes, Route } from 'react-router-dom'
import AppLayout from '../layouts/AppLayout'
import Placeholder from '../pages/Placeholder'
import Dashboard from '../pages/Dashboard'
import Studio from '../pages/Studio'
import Login from '../pages/Login'
import Register from '../pages/Register'
import { navigation } from './navigation'
import Knowledge from '../pages/Knowledge'
import Accounts from '../pages/Accounts'
import Content from '../pages/Content'
import Calendar from '../pages/Calendar'
import Analytics from '../pages/Analytics'
import Insights from '../pages/Insights'
import Settings from '../pages/Settings'
import SystemStatus from '../pages/SystemStatus'
import { ProtectedRoute, GuestRoute } from './Guards'

const pages = {
  '/': <Dashboard />, '/generate': <Studio />, '/knowledge': <Knowledge />,
  '/accounts': <Accounts />, '/content': <Content />,
  '/calendar': <Calendar />, '/analytics': <Analytics />,
  '/insights': <Insights />, '/settings': <Settings />,
}

export default function AppRoutes() {
  return (
        <Routes>
      <Route element={<GuestRoute />}>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
      </Route>
      <Route path="/system-status" element={<SystemStatus />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          {navigation.map(({ path, label }) => (
            <Route key={path} path={path} element={pages[path] ?? <Placeholder title={label} />} />
          ))}
          <Route path="*" element={<Placeholder title="Page not found" />} />
        </Route>
      </Route>
    </Routes>
  )
}