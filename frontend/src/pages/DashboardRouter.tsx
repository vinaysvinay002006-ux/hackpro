import { useState } from 'react'
import { ShieldAlert } from 'lucide-react'
import { Navigate } from 'react-router-dom'
import { DashboardShell, type NavTab } from '../components/DashboardShell'
import { AthleteDashboard } from '../components/panels/AthleteDashboard'
import { AcademyDashboard, CoachDashboard } from '../components/panels/CoachAcademyDashboard'
import { GovernmentDashboard } from '../components/panels/GovernmentDashboard'
import { AdminDashboard, VerificationOfficerDashboard } from '../components/panels/OfficerAdminDashboard'
import { ParentDashboard } from '../components/panels/ParentDashboard'
import { SafetyOfficerPanel } from '../components/panels/SafetyOfficerPanel'
import { SponsorDashboard } from '../components/panels/SponsorDashboard'
import { useAuth } from '../context/AuthContext'

function SafetyOfficerDashboard() {
  const [tab, setTab] = useState('safety_queue')
  const tabs: NavTab[] = [{ key: 'safety_queue', label: 'Safety Incident & Journey Queue', icon: <ShieldAlert className="h-4 w-4" /> }]
  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      <SafetyOfficerPanel />
    </DashboardShell>
  )
}

export function DashboardRouter() {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen bg-navy-900 flex items-center justify-center text-slate-300 text-sm">
        Verifying session...
      </div>
    )
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  switch (user.role) {
    case 'athlete':
      return <AthleteDashboard />
    case 'parent':
      return <ParentDashboard />
    case 'coach':
      return <CoachDashboard />
    case 'academy':
      return <AcademyDashboard />
    case 'sponsor':
      return <SponsorDashboard />
    case 'government':
      return <GovernmentDashboard />
    case 'safety_officer':
      return <SafetyOfficerDashboard />
    case 'verification_officer':
      return <VerificationOfficerDashboard />
    case 'admin':
      return <AdminDashboard />
    default:
      return <Navigate to="/login" replace />
  }
}
