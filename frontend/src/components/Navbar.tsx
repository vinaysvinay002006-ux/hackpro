import { Activity, LogOut, ShieldCheck } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <header className="sticky top-0 z-40 border-b border-slate-800/80 bg-navy-900/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-electric-500/15 border border-electric-500/40 text-electric-400">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <span className="text-lg font-bold tracking-tight text-white">ATHLETIX</span>
            <span className="hidden sm:inline-block ml-2 text-xs text-tealaccent-400 font-medium">
              National Athlete Network
            </span>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-sm text-slate-300">
          <a href="/#mission" className="hover:text-white transition">Mission</a>
          <a href="/#capabilities" className="hover:text-white transition">Capabilities</a>
          <a href="/#safety" className="hover:text-white transition">Safety</a>
          <a href="/#parents" className="hover:text-white transition">Parent Connect</a>
          <Link to="/passport/ATH-IND-MH-0001" className="inline-flex items-center gap-1 text-tealaccent-400 hover:text-tealaccent-400/80 transition">
            <ShieldCheck className="h-4 w-4" /> Sample QR Passport
          </Link>
        </nav>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <Link to="/dashboard" className="btn-primary">
                Open Dashboard
              </Link>
              <button onClick={handleLogout} className="btn-secondary" title="Log out">
                <LogOut className="h-4 w-4" />
                <span className="hidden sm:inline">Logout</span>
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn-secondary">
                Sign In
              </Link>
              <Link to="/register" className="btn-primary">
                Join Network
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
