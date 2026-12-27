import { LayoutDashboard, PenLine, Library, Share2, FileText, CalendarDays, ChartColumn, Lightbulb, Settings } from 'lucide-react'

export const navigation = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/generate', label: 'Studio', icon: PenLine },
  { path: '/knowledge', label: 'Knowledge base', icon: Library },
  { path: '/content', label: 'Content', icon: FileText },
  { path: '/calendar', label: 'Calendar', icon: CalendarDays },
  { path: '/analytics', label: 'Analytics', icon: ChartColumn },
  { path: '/insights', label: 'AI insights', icon: Lightbulb },
  { path: '/accounts', label: 'Accounts', icon: Share2 },
  { path: '/settings', label: 'Settings', icon: Settings },
]