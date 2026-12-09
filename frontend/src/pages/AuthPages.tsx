import React, { useEffect, useState } from 'react'
import { KeyRound, ShieldCheck, UserPlus } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { apiRequest } from '../api/client'
import { Navbar } from '../components/Navbar'
import { useAuth } from '../context/AuthContext'
import type { SportItem } from '../types'

const DEMO_ACCOUNTS = [
  { role: 'Athlete (Verified Female)', email: 'ananya.demo@athletix.in' },
  { role: 'Athlete (Rural Wrestler)', email: 'rohan.demo@athletix.in' },
  { role: 'Parent / Guardian', email: 'sunita.parent@athletix.in' },
  { role: 'Coach (NIS Level 2)', email: 'vikram.coach@athletix.in' },
  { role: 'Sports Academy', email: 'sahyadri.academy@athletix.in' },
  { role: 'Sponsor (CSR)', email: 'csr.sponsor@athletix.in' },
  { role: 'Government Authority', email: 'director.gov@athletix.in' },
  { role: 'Women Safety Officer', email: 'kavita.safety@athletix.in' },
  { role: 'Verification Officer', email: 'arjun.verify@athletix.in' },
  { role: 'Platform Admin', email: 'admin@athletix.in' },
]

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('ananya.demo@athletix.in')
  const [password, setPassword] = useState('DemoUser@2026')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(email, password)
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.message || 'Login failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-navy-900 text-slate-100">
      <Navbar />
      <div className="mx-auto max-w-5xl px-4 py-12 grid gap-8 lg:grid-cols-12">
        <div className="lg:col-span-6 card-surface p-6 sm:p-8">
          <div className="flex items-center gap-2 text-electric-400 text-sm font-semibold mb-2">
            <KeyRound className="h-4 w-4" /> Secure Role Sign In
          </div>
          <h1 className="text-2xl font-bold text-white mb-6">Sign in to ATHLETIX</h1>

          {error && (
            <div className="mb-4 rounded-lg border border-red-500/40 bg-red-500/10 px-3.5 py-2.5 text-sm text-red-300">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Email Address</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-field"
              />
            </div>
            <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
              {submitting ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div className="mt-5 flex items-center justify-between text-xs text-slate-400">
            <Link to="/reset-password" className="text-electric-400 hover:underline">
              Forgot password?
            </Link>
            <Link to="/register" className="text-tealaccent-400 hover:underline">
              Create new account
            </Link>
          </div>
        </div>

        <div className="lg:col-span-6 card-surface p-6 space-y-4">
          <div className="flex items-center gap-2 text-tealaccent-400 text-sm font-semibold">
            <ShieldCheck className="h-4 w-4" /> Fictional Demo Accounts (All 9 Roles)
          </div>
          <p className="text-xs text-slate-400">
            Click any role below to populate the sign-in form. Demo password:{' '}
            <code className="text-slate-200 bg-navy-900 px-1.5 py-0.5 rounded">DemoUser@2026</code>
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => {
                  setEmail(acc.email)
                  setPassword('DemoUser@2026')
                }}
                className={`text-left rounded-lg border p-2.5 text-xs transition ${
                  email === acc.email
                    ? 'border-electric-500 bg-electric-500/15 text-white'
                    : 'border-slate-800 bg-navy-900/70 text-slate-300 hover:border-slate-700'
                }`}
              >
                <div className="font-semibold">{acc.role}</div>
                <div className="text-slate-400 truncate">{acc.email}</div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [sports, setSports] = useState<SportItem[]>([])
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    phone: '',
    role: 'athlete',
    state: 'Maharashtra',
    district: 'Satara',
    sport_id: 1,
    gender: 'Female',
    age_category: 'U-19 Junior',
    is_rural: true,
    is_minor: false,
    organization_name: '',
    credentials: '',
  })
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    apiRequest<{ sports: SportItem[] }>('/meta/sports')
      .then((d) => setSports(d.sports))
      .catch(() => {})
  }, [])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await register(form)
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.message || 'Registration failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-navy-900 text-slate-100">
      <Navbar />
      <div className="mx-auto max-w-2xl px-4 py-10">
        <div className="card-surface p-6 sm:p-8">
          <div className="flex items-center gap-2 text-electric-400 text-sm font-semibold mb-1">
            <UserPlus className="h-4 w-4" /> Join the National Network
          </div>
          <h1 className="text-2xl font-bold text-white mb-6">Create ATHLETIX Account</h1>

          {error && (
            <div className="mb-4 rounded-lg border border-red-500/40 bg-red-500/10 px-3.5 py-2.5 text-sm text-red-300">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium text-slate-300 mb-1">Role</label>
              <select
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
                className="input-field"
              >
                <option value="athlete">Athlete</option>
                <option value="parent">Parent / Guardian</option>
                <option value="coach">Coach</option>
                <option value="academy">Sports Academy</option>
                <option value="sponsor">Sponsor (CSR / Institutional)</option>
                <option value="government">Government Authority</option>
                <option value="safety_officer">Women Athlete Safety Officer</option>
                <option value="verification_officer">Verification Officer</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Full Name</label>
              <input
                required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="input-field"
                placeholder="Priya Sharma"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Email</label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="input-field"
                placeholder="priya@example.in"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Password (min 8 chars)</label>
              <input
                type="password"
                minLength={8}
                required
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                className="input-field"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Phone</label>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="input-field"
                placeholder="+91-98000-00000"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">State</label>
              <input
                value={form.state}
                onChange={(e) => setForm({ ...form, state: e.target.value })}
                className="input-field"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">District</label>
              <input
                value={form.district}
                onChange={(e) => setForm({ ...form, district: e.target.value })}
                className="input-field"
              />
            </div>

            {(form.role === 'athlete' || form.role === 'coach') && (
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">Primary Sport</label>
                <select
                  value={form.sport_id}
                  onChange={(e) => setForm({ ...form, sport_id: Number(e.target.value) })}
                  className="input-field"
                >
                  {sports.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
            )}

            {form.role === 'athlete' && (
              <>
                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">Gender</label>
                  <select
                    value={form.gender}
                    onChange={(e) => setForm({ ...form, gender: e.target.value })}
                    className="input-field"
                  >
                    <option value="Female">Female</option>
                    <option value="Male">Male</option>
                    <option value="Non-binary">Non-binary</option>
                    <option value="Prefer not to say">Prefer not to say</option>
                  </select>
                </div>
                <div className="flex items-center gap-4 sm:col-span-2 text-xs text-slate-300">
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={form.is_rural}
                      onChange={(e) => setForm({ ...form, is_rural: e.target.checked })}
                    />
                    Rural / Semi-Urban Region
                  </label>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={form.is_minor}
                      onChange={(e) => setForm({ ...form, is_minor: e.target.checked })}
                    />
                    Athlete is a Minor (Requires Guardian Consent)
                  </label>
                </div>
              </>
            )}

            {(form.role === 'academy' || form.role === 'sponsor') && (
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-slate-300 mb-1">Organization Name</label>
                <input
                  value={form.organization_name}
                  onChange={(e) => setForm({ ...form, organization_name: e.target.value })}
                  className="input-field"
                />
              </div>
            )}

            <div className="sm:col-span-2 pt-2">
              <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
                {submitting ? 'Creating Account...' : 'Create Account'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export function ResetPasswordPage() {
  const [email, setEmail] = useState('')
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      const res = await apiRequest<{ message: string; demo_reset_token?: string }>(
        '/auth/password-reset/request',
        { method: 'POST', body: JSON.stringify({ email }) },
      )
      setMessage(res.message)
      if (res.demo_reset_token) setToken(res.demo_reset_token)
    } catch (err: any) {
      setError(err.message)
    }
  }

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      const res = await apiRequest<{ message: string }>('/auth/password-reset/confirm', {
        method: 'POST',
        body: JSON.stringify({ token, new_password: newPassword }),
      })
      setMessage(res.message)
    } catch (err: any) {
      setError(err.message)
    }
  }

  return (
    <div className="min-h-screen bg-navy-900 text-slate-100">
      <Navbar />
      <div className="mx-auto max-w-lg px-4 py-12 space-y-6">
        <div className="card-surface p-6 space-y-4">
          <h1 className="text-xl font-bold text-white">Password Reset</h1>
          {message && <div className="rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/40 p-3 text-xs text-tealaccent-400">{message}</div>}
          {error && <div className="rounded-lg bg-red-500/10 border border-red-500/40 p-3 text-xs text-red-300">{error}</div>}

          <form onSubmit={requestReset} className="space-y-3">
            <input
              type="email"
              required
              placeholder="Account email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
            />
            <button type="submit" className="btn-secondary w-full">Request Reset Token</button>
          </form>

          <form onSubmit={confirmReset} className="space-y-3 pt-4 border-t border-slate-800">
            <input
              required
              placeholder="Reset token"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              className="input-field"
            />
            <input
              type="password"
              required
              minLength={8}
              placeholder="New password (min 8 chars)"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="input-field"
            />
            <button type="submit" className="btn-primary w-full">Confirm Password Reset</button>
          </form>
        </div>
      </div>
    </div>
  )
}
