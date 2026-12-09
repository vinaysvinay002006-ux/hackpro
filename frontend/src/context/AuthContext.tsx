import React, { createContext, useContext, useEffect, useState } from 'react'
import { apiRequest, clearStoredSession, getStoredToken, setStoredSession } from '../api/client'
import type { UserSummary } from '../types'

interface AuthContextValue {
  user: UserSummary | null
  loading: boolean
  login: (email: string, password: string) => Promise<UserSummary>
  register: (payload: Record<string, unknown>) => Promise<UserSummary>
  logout: () => Promise<void>
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserSummary | null>(() => {
    const raw = localStorage.getItem('athletix_user')
    return raw ? (JSON.parse(raw) as UserSummary) : null
  })
  const [loading, setLoading] = useState<boolean>(Boolean(getStoredToken()))

  const refreshUser = async () => {
    if (!getStoredToken()) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      const me = await apiRequest<UserSummary>('/auth/me')
      setUser(me)
      localStorage.setItem('athletix_user', JSON.stringify(me))
    } catch {
      clearStoredSession()
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refreshUser()
  }, [])

  const login = async (email: string, password: string) => {
    const res = await apiRequest<{ access_token: string; user: UserSummary }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    setStoredSession(res.access_token, res.user)
    setUser(res.user)
    return res.user
  }

  const register = async (payload: Record<string, unknown>) => {
    const res = await apiRequest<{ access_token: string; user: UserSummary }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
    setStoredSession(res.access_token, res.user)
    setUser(res.user)
    return res.user
  }

  const logout = async () => {
    try {
      await apiRequest('/auth/logout', { method: 'POST' })
    } catch {
      // ignore if token already expired
    } finally {
      clearStoredSession()
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
