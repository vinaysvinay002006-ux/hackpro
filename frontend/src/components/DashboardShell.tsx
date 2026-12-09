import React, { useEffect, useState } from 'react'
import { Activity, Bell, Check, LogOut, Menu, X } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/AuthContext'
import type { NotificationItem } from '../types'

export interface NavTab {
  key: string
  label: string
  icon: React.ReactNode
}

interface DashboardShellProps {
  tabs: NavTab[]
  activeTab: string
  onSelectTab: (key: string) => void
  children: React.ReactNode
}

export function DashboardShell({ tabs, activeTab, onSelectTab, children }: DashboardShellProps) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const [notifications, setNotifications] = useState<NotificationItem[]>([])
  const [unread, setUnread] = useState(0)

  const loadNotifications = async () => {
    try {
      const data = await apiRequest<{ unread_count: number; notifications: NotificationItem[] }>('/notifications')
      setNotifications(data.notifications)
      setUnread(data.unread_count)
    } catch {
      // ignore background notification error
    }
  }

  useEffect(() => {
    loadNotifications()
  }, [])

  const markRead = async (id: string) => {
    await apiRequest(`/notifications/${id}/read`, { method: 'PATCH' })
    loadNotifications()
  }

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-navy-900 text-slate-100 flex flex-col lg:flex-row">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-68 bg-navy-950 border-r border-slate-800/80 flex flex-col transition-transform lg:static lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800/80">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-electric-500/20 text-electric-400">
              <Activity className="h-4 w-4" />
            </div>
            <div>
              <div className="font-bold text-white tracking-tight">ATHLETIX</div>
              <div className="text-[11px] text-tealaccent-400 font-medium">{user?.role_display}</div>
            </div>
          </Link>
          <button onClick={() => setMobileOpen(false)} className="lg:hidden text-slate-400 hover:text-white">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {tabs.map((tab) => {
            const active = tab.key === activeTab
            return (
              <button
                key={tab.key}
                onClick={() => {
                  onSelectTab(tab.key)
                  setMobileOpen(false)
                }}
                className={`w-full flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium transition ${
                  active
                    ? 'bg-electric-500/15 text-electric-400 border border-electric-500/30'
                    : 'text-slate-300 hover:bg-navy-800 hover:text-white border border-transparent'
                }`}
              >
                {tab.icon}
                <span>{tab.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="border-t border-slate-800/80 p-4 space-y-3">
          <div className="text-xs">
            <div className="font-semibold text-white truncate">{user?.full_name}</div>
            <div className="text-slate-400 truncate">{user?.email}</div>
            <div className="text-slate-500 mt-0.5">
              {user?.district ? `${user.district}, ` : ''}
              {user?.state || 'India'}
            </div>
          </div>
          <button onClick={handleLogout} className="btn-secondary w-full justify-center">
            <LogOut className="h-4 w-4" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-800/80 bg-navy-900/95 backdrop-blur px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <button onClick={() => setMobileOpen(true)} className="lg:hidden text-slate-300 hover:text-white">
              <Menu className="h-5 w-5" />
            </button>
            <h1 className="text-base sm:text-lg font-semibold text-white">
              {tabs.find((t) => t.key === activeTab)?.label || 'Dashboard'}
            </h1>
          </div>

          <div className="relative flex items-center gap-3">
            <button
              onClick={() => {
                setNotifOpen((v) => !v)
                loadNotifications()
              }}
              className="relative rounded-lg border border-slate-700 bg-navy-800 p-2 text-slate-300 hover:text-white"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
              {unread > 0 && (
                <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-electric-500 text-[10px] font-bold text-white">
                  {unread}
                </span>
              )}
            </button>

            {notifOpen && (
              <div className="absolute right-0 top-12 w-80 sm:w-96 card-surface p-3 z-50 max-h-96 overflow-y-auto">
                <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-800">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Notification Centre
                  </span>
                  <button onClick={() => setNotifOpen(false)} className="text-xs text-slate-400 hover:text-white">
                    Close
                  </button>
                </div>
                {notifications.length === 0 ? (
                  <p className="text-xs text-slate-400 py-3">No notifications yet.</p>
                ) : (
                  <div className="space-y-2">
                    {notifications.map((n) => (
                      <div
                        key={n.id}
                        className={`rounded-lg p-2.5 text-xs border ${
                          n.is_read
                            ? 'border-slate-800 bg-navy-900/60 text-slate-400'
                            : 'border-electric-500/30 bg-electric-500/10 text-slate-100'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className="font-semibold">{n.title}</span>
                          {!n.is_read && (
                            <button
                              onClick={() => markRead(n.id)}
                              className="text-tealaccent-400 hover:underline flex items-center gap-0.5 shrink-0"
                            >
                              <Check className="h-3 w-3" /> Read
                            </button>
                          )}
                        </div>
                        <p className="mt-1 text-slate-300">{n.message}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  )
}
