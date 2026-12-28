import { LayoutDashboard, PenLine, Library, Share2, FileText, CalendarDays, ChartColumn, Lightbulb, Settings, Users } from 'lucide-react'

export const navigation = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard, permission: 'dashboard:view' },
  { path: '/generate', label: 'Studio', icon: PenLine, permission: 'content:write' },
  { path: '/knowledge', label: 'Knowledge base', icon: Library, permission: 'documents:write' },
  { path: '/content', label: 'Content', icon: FileText, permission: 'content:view_approved' },
  { path: '/calendar', label: 'Calendar', icon: CalendarDays, permission: 'publishing:manage' },
  { path: '/analytics', label: 'Analytics', icon: ChartColumn, permission: 'analytics:view' },
  { path: '/insights', label: 'AI insights', icon: Lightbulb, permission: 'analytics:view' },
  { path: '/accounts', label: 'Accounts', icon: Share2, permission: 'publishing:manage' },
  { path: '/users', label: 'Users', icon: Users, permission: 'users:manage' },
  { path: '/settings', label: 'Settings', icon: Settings },
]