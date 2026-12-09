import React, { useEffect, useState } from 'react'
import {
  Activity,
  Award,
  Brain,
  Calendar,
  CheckCircle2,
  Compass,
  HeartPulse,
  QrCode,
  ShieldAlert,
  Users,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { apiRequest, getPublicPassportQrUrl } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'
import { OpportunitiesPanel } from './OpportunitiesPanel'
import { SafetyPanel } from './SafetyPanel'
import { VerificationAIWorkspace } from './VerificationAIWorkspace'

export function AthleteDashboard() {
  const [tab, setTab] = useState('overview')
  const [bundle, setBundle] = useState<any>(null)
  const [coaches, setCoaches] = useState<any[]>([])
  const [academies, setAcademies] = useState<any[]>([])
  const [wellness, setWellness] = useState<any>({ logs: [], disclaimer: '' })
  const [balance, setBalance] = useState<any>({ entries: [], proposals: [] })
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  const [achForm, setAchForm] = useState({ title: '', event_name: '', level: 'State', medal_or_rank: '' })
  const [trainForm, setTrainForm] = useState({ title: '', plan_details: '', duration_minutes: 60, intensity: 'Moderate' })
  const [wellForm, setWellForm] = useState({ training_hours: 2, sleep_hours: 8, fatigue_score: 3, rest_notes: '' })
  const [balForm, setBalForm] = useState({ day_of_week: 'Tuesday', category: 'study', title: '', time_slot: '18:00 - 20:00', hours: 2 })
  const [propForm, setPropForm] = useState({
    title: 'Academic & Training Balance Proposal',
    education_plan: '',
    estimated_monthly_expense_inr: 3500,
    scholarship_options: '',
    safety_arrangements: '',
    alternative_careers: 'Sports Science, NIS Coaching, Sports Management',
    athlete_note: '',
  })
  const [parentEmail, setParentEmail] = useState('')

  const loadAll = async () => {
    try {
      const [me, ch, ac, wl, bl] = await Promise.all([
        apiRequest('/athletes/me'),
        apiRequest('/coaches'),
        apiRequest('/academies'),
        apiRequest('/wellness/logs'),
        apiRequest('/parents/balance-plan'),
      ])
      setBundle(me)
      setCoaches(ch.coaches || [])
      setAcademies(ac.academies || [])
      setWellness(wl)
      setBalance(bl)
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const tabs: NavTab[] = [
    { key: 'overview', label: 'Athlete Overview', icon: <Activity className="h-4 w-4" /> },
    { key: 'passport', label: 'Digital Passport & QR', icon: <QrCode className="h-4 w-4" /> },
    { key: 'training', label: 'Training & Coaches', icon: <Users className="h-4 w-4" /> },
    { key: 'opportunities', label: 'Hub, Gear & Careers', icon: <Compass className="h-4 w-4" /> },
    { key: 'parent_prep', label: 'Balance & Parent Invite', icon: <Calendar className="h-4 w-4" /> },
    { key: 'ai_verify', label: 'AI Video & Verification', icon: <Brain className="h-4 w-4" /> },
    { key: 'wellness', label: 'Private Wellness', icon: <HeartPulse className="h-4 w-4" /> },
    { key: 'safety', label: 'Women Safety & SOS', icon: <ShieldAlert className="h-4 w-4" /> },
  ]

  const togglePrivacy = async (field: string) => {
    const p = bundle.passport
    const updated = {
      share_achievements: p.share_achievements,
      share_certificates: p.share_certificates,
      share_competitions: p.share_competitions,
      share_endorsements: p.share_endorsements,
      share_academy: p.share_academy,
      share_location: p.share_location,
      share_training_progress: p.share_training_progress,
      [field]: !p[field],
    }
    await apiRequest('/passports/me/privacy', { method: 'PUT', body: JSON.stringify(updated) })
    setMsg('Passport QR privacy preferences updated.')
    loadAll()
  }

  const addAchievement = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/athletes/achievements', { method: 'POST', body: JSON.stringify(achForm) })
    setAchForm({ title: '', event_name: '', level: 'State', medal_or_rank: '' })
    setMsg('Achievement logged.')
    loadAll()
  }

  const addTraining = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/athletes/training', { method: 'POST', body: JSON.stringify(trainForm) })
    setTrainForm({ title: '', plan_details: '', duration_minutes: 60, intensity: 'Moderate' })
    setMsg('Training session recorded.')
    loadAll()
  }

  const toggleComplete = async (id: string) => {
    await apiRequest(`/athletes/training/${id}/complete`, { method: 'PATCH' })
    loadAll()
  }

  const connectCoach = async (coachId: string) => {
    await apiRequest(`/coaches/connect/${coachId}`, { method: 'POST' })
    setMsg('Coach connection request sent.')
    loadAll()
  }

  const respondSponsorship = async (id: string, decision: string) => {
    await apiRequest(`/sponsors/offers/${id}/respond?decision=${decision}`, { method: 'PATCH' })
    setMsg(`Sponsorship offer ${decision}.`)
    loadAll()
  }

  const addWellness = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/wellness/logs', { method: 'POST', body: JSON.stringify(wellForm) })
    setWellForm({ training_hours: 2, sleep_hours: 8, fatigue_score: 3, rest_notes: '' })
    setMsg('Private wellness check-in saved.')
    loadAll()
  }

  const addBalance = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/parents/balance-plan', { method: 'POST', body: JSON.stringify(balForm) })
    setBalForm({ day_of_week: 'Tuesday', category: 'study', title: '', time_slot: '18:00 - 20:00', hours: 2 })
    loadAll()
  }

  const sendProposal = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/parents/proposal', { method: 'POST', body: JSON.stringify(propForm) })
    setMsg('Convince with Confidence proposal shared with linked parents.')
    loadAll()
  }

  const inviteParent = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/parents/link-athlete', {
      method: 'POST',
      body: JSON.stringify({ athlete_email: parentEmail, relationship_type: 'Parent', guardian_consent_given: true }),
    })
    setParentEmail('')
    setMsg('Parent linked to Parent Connect.')
  }

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {error && <div className="mb-4 rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}

      {!bundle ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading athlete ecosystem...</div>
      ) : (
        <>
          {tab === 'overview' && (
            <div className="space-y-6">
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Verification Stage</div>
                  <div className="text-base font-bold text-tealaccent-400 mt-1">{bundle.verification_stage}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Primary Sport</div>
                  <div className="text-base font-bold text-white mt-1">{bundle.sport_name}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Achievements</div>
                  <div className="text-2xl font-bold text-electric-400 mt-1">{bundle.achievements.length}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Passport Code</div>
                  <div className="text-base font-bold text-white mt-1">{bundle.passport?.passport_code}</div>
                </div>
              </div>

              <div className="grid gap-6 lg:grid-cols-2">
                <div className="card-surface p-5 space-y-4">
                  <h3 className="text-base font-semibold text-white flex items-center gap-2">
                    <Award className="h-4 w-4 text-electric-400" /> Achievements &amp; Medals
                  </h3>
                  <form onSubmit={addAchievement} className="grid gap-2 sm:grid-cols-2">
                    <input
                      required
                      placeholder="Achievement title"
                      value={achForm.title}
                      onChange={(e) => setAchForm({ ...achForm, title: e.target.value })}
                      className="input-field"
                    />
                    <input
                      required
                      placeholder="Event / Championship"
                      value={achForm.event_name}
                      onChange={(e) => setAchForm({ ...achForm, event_name: e.target.value })}
                      className="input-field"
                    />
                    <input
                      placeholder="Medal / Timing"
                      value={achForm.medal_or_rank}
                      onChange={(e) => setAchForm({ ...achForm, medal_or_rank: e.target.value })}
                      className="input-field"
                    />
                    <button type="submit" className="btn-primary">Add Achievement</button>
                  </form>
                  <div className="space-y-2">
                    {bundle.achievements.map((a: any) => (
                      <div key={a.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex justify-between">
                        <div>
                          <div className="font-semibold text-white">{a.title}</div>
                          <div className="text-slate-400">{a.event_name} • {a.medal_or_rank}</div>
                        </div>
                        <span className="text-tealaccent-400 font-semibold">{a.verification_status}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="card-surface p-5 space-y-4">
                  <h3 className="text-base font-semibold text-white">Sponsorship Offers &amp; Support</h3>
                  {bundle.sponsorships.length === 0 ? (
                    <p className="text-xs text-slate-400">No sponsorship offers yet.</p>
                  ) : (
                    bundle.sponsorships.map((s: any) => (
                      <div key={s.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 text-xs space-y-2">
                        <div className="flex justify-between">
                          <span className="font-semibold text-white">{s.title}</span>
                          <span className="text-tealaccent-400 font-bold">₹{s.amount_inr.toLocaleString()} (Demo)</span>
                        </div>
                        <div className="text-slate-400">Type: {s.sponsorship_type} • Status: {s.status}</div>
                        {s.status === 'offered' && (
                          <div className="flex gap-2">
                            <button onClick={() => respondSponsorship(s.id, 'accepted')} className="btn-teal py-1 px-3 text-xs">
                              Accept Offer
                            </button>
                            <button onClick={() => respondSponsorship(s.id, 'declined')} className="btn-secondary py-1 px-3 text-xs">
                              Decline
                            </button>
                          </div>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          )}

          {tab === 'passport' && bundle.passport && (
            <div className="grid gap-6 lg:grid-cols-12">
              <div className="lg:col-span-5 card-surface p-6 flex flex-col items-center text-center space-y-4">
                <div className="text-xs font-semibold uppercase tracking-wider text-tealaccent-400">
                  Public QR Verification
                </div>
                <div className="rounded-xl bg-white p-4">
                  <img
                    src={getPublicPassportQrUrl(bundle.passport.passport_code)}
                    alt="Digital Passport QR"
                    className="h-44 w-44"
                  />
                </div>
                <div className="text-lg font-bold text-white">{bundle.passport.passport_code}</div>
                <Link to={`/passport/${bundle.passport.passport_code}`} className="btn-primary">
                  Open Public Verification View
                </Link>
              </div>

              <div className="lg:col-span-7 card-surface p-6 space-y-4">
                <h3 className="text-base font-semibold text-white">Athlete-Controlled Sharing Privacy</h3>
                <p className="text-xs text-slate-400">
                  Toggle exactly what appears when scouts, sponsors, or institutions scan your public QR passport.
                </p>
                <div className="grid gap-3 sm:grid-cols-2">
                  {[
                    ['share_achievements', 'Verified Achievements'],
                    ['share_certificates', 'Certificates Count'],
                    ['share_competitions', 'Competition History'],
                    ['share_endorsements', 'Coach Endorsements'],
                    ['share_academy', 'Academy Affiliation'],
                    ['share_location', 'District & State'],
                    ['share_training_progress', 'Training Session Progress'],
                  ].map(([key, label]) => (
                    <label
                      key={key}
                      className="flex items-center justify-between rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs cursor-pointer"
                    >
                      <span className="text-slate-200 font-medium">{label}</span>
                      <input
                        type="checkbox"
                        checked={Boolean(bundle.passport[key])}
                        onChange={() => togglePrivacy(key)}
                      />
                    </label>
                  ))}
                </div>
              </div>
            </div>
          )}

          {tab === 'training' && (
            <div className="space-y-6">
              <div className="grid gap-6 lg:grid-cols-2">
                <div className="card-surface p-5 space-y-4">
                  <h3 className="text-base font-semibold text-white">Training Log &amp; Coach Plans</h3>
                  <form onSubmit={addTraining} className="grid gap-2 sm:grid-cols-2">
                    <input
                      required
                      placeholder="Session title"
                      value={trainForm.title}
                      onChange={(e) => setTrainForm({ ...trainForm, title: e.target.value })}
                      className="input-field"
                    />
                    <input
                      type="number"
                      min={10}
                      value={trainForm.duration_minutes}
                      onChange={(e) => setTrainForm({ ...trainForm, duration_minutes: Number(e.target.value) })}
                      className="input-field"
                    />
                    <input
                      placeholder="Plan details / drills"
                      value={trainForm.plan_details}
                      onChange={(e) => setTrainForm({ ...trainForm, plan_details: e.target.value })}
                      className="input-field sm:col-span-2"
                    />
                    <button type="submit" className="btn-primary sm:col-span-2">Log Training Session</button>
                  </form>
                  <div className="space-y-2">
                    {bundle.training_records.map((t: any) => (
                      <div key={t.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
                        <div className="flex justify-between">
                          <span className="font-semibold text-white">{t.title}</span>
                          <button onClick={() => toggleComplete(t.id)} className="text-tealaccent-400 flex items-center gap-1">
                            <CheckCircle2 className="h-3.5 w-3.5" /> {t.completed ? 'Completed' : 'Mark Complete'}
                          </button>
                        </div>
                        <div className="text-slate-400">{t.session_date} • {t.duration_minutes} mins • {t.intensity}</div>
                        {t.coach_feedback && <div className="text-electric-400">Coach Feedback: {t.coach_feedback}</div>}
                      </div>
                    ))}
                  </div>
                </div>

                <div className="card-surface p-5 space-y-4">
                  <h3 className="text-base font-semibold text-white">Discover Verified Coaches &amp; Academies</h3>
                  <div className="space-y-2">
                    {coaches.map((c) => (
                      <div key={c.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex justify-between gap-3">
                        <div>
                          <div className="font-semibold text-white">{c.name}</div>
                          <div className="text-slate-400">{c.sport_name} • {c.certification_level} • {c.state}</div>
                        </div>
                        <button onClick={() => connectCoach(c.id)} className="btn-secondary py-1 px-3 text-xs shrink-0">
                          Connect
                        </button>
                      </div>
                    ))}
                  </div>
                  <div className="pt-2 space-y-2">
                    <div className="text-xs font-semibold uppercase text-slate-400">Verified Academies &amp; Free Slots</div>
                    {academies.map((a) => (
                      <div key={a.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
                        <div className="font-semibold text-white">{a.name} ({a.verification_status})</div>
                        <div className="text-slate-400">{a.district}, {a.state} • {a.facilities_summary}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {tab === 'opportunities' && <OpportunitiesPanel />}

          {tab === 'parent_prep' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-4">
                <h3 className="text-base font-semibold text-white">Education &amp; Sports Balance Planner</h3>
                <form onSubmit={inviteParent} className="flex gap-2">
                  <input
                    type="email"
                    required
                    placeholder="Invite Parent by email (e.g. sunita.parent@athletix.in)"
                    value={parentEmail}
                    onChange={(e) => setParentEmail(e.target.value)}
                    className="input-field"
                  />
                  <button type="submit" className="btn-teal shrink-0">Invite Parent</button>
                </form>

                <form onSubmit={addBalance} className="grid gap-2 sm:grid-cols-2">
                  <select value={balForm.day_of_week} onChange={(e) => setBalForm({ ...balForm, day_of_week: e.target.value })} className="input-field">
                    {['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].map((d) => (
                      <option key={d}>{d}</option>
                    ))}
                  </select>
                  <select value={balForm.category} onChange={(e) => setBalForm({ ...balForm, category: e.target.value })} className="input-field">
                    <option value="academic">Academic</option>
                    <option value="study">Study Hours</option>
                    <option value="training">Training</option>
                    <option value="rest">Rest &amp; Recovery</option>
                  </select>
                  <input
                    required
                    placeholder="Schedule block title"
                    value={balForm.title}
                    onChange={(e) => setBalForm({ ...balForm, title: e.target.value })}
                    className="input-field"
                  />
                  <input
                    required
                    placeholder="Time slot (e.g. 18:00 - 20:00)"
                    value={balForm.time_slot}
                    onChange={(e) => setBalForm({ ...balForm, time_slot: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary sm:col-span-2">Add Balance Block</button>
                </form>

                <div className="space-y-2">
                  {balance.entries?.map((b: any) => (
                    <div key={b.id} className="rounded-lg bg-navy-900 border border-slate-800 p-2.5 text-xs flex justify-between">
                      <span><strong className="text-white">{b.day_of_week}</strong>: {b.title} ({b.category})</span>
                      <span className="text-tealaccent-400">{b.time_slot}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card-surface p-5 space-y-4">
                <h3 className="text-base font-semibold text-white">Convince with Confidence — Structured Family Proposal</h3>
                <form onSubmit={sendProposal} className="space-y-3">
                  <input
                    required
                    value={propForm.title}
                    onChange={(e) => setPropForm({ ...propForm, title: e.target.value })}
                    className="input-field"
                  />
                  <textarea
                    required
                    rows={2}
                    placeholder="How academics & exams stay protected..."
                    value={propForm.education_plan}
                    onChange={(e) => setPropForm({ ...propForm, education_plan: e.target.value })}
                    className="input-field"
                  />
                  <input
                    type="number"
                    placeholder="Estimated monthly expenses (INR)"
                    value={propForm.estimated_monthly_expense_inr}
                    onChange={(e) => setPropForm({ ...propForm, estimated_monthly_expense_inr: Number(e.target.value) })}
                    className="input-field"
                  />
                  <input
                    placeholder="Scholarship / Resource Exchange options"
                    value={propForm.scholarship_options}
                    onChange={(e) => setPropForm({ ...propForm, scholarship_options: e.target.value })}
                    className="input-field"
                  />
                  <input
                    placeholder="Safety arrangements"
                    value={propForm.safety_arrangements}
                    onChange={(e) => setPropForm({ ...propForm, safety_arrangements: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary w-full">Share Proposal with Parents</button>
                </form>
              </div>
            </div>
          )}

          {tab === 'ai_verify' && <VerificationAIWorkspace />}

          {tab === 'wellness' && (
            <div className="card-surface p-5 space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <h3 className="text-base font-semibold text-white">Private Athlete Health &amp; Recovery Logs</h3>
                <span className="text-[11px] text-amber-300">{wellness.disclaimer}</span>
              </div>
              <form onSubmit={addWellness} className="grid gap-3 sm:grid-cols-4">
                <input
                  type="number"
                  step="0.5"
                  value={wellForm.training_hours}
                  onChange={(e) => setWellForm({ ...wellForm, training_hours: Number(e.target.value) })}
                  className="input-field"
                  placeholder="Training hrs"
                />
                <input
                  type="number"
                  step="0.5"
                  value={wellForm.sleep_hours}
                  onChange={(e) => setWellForm({ ...wellForm, sleep_hours: Number(e.target.value) })}
                  className="input-field"
                  placeholder="Sleep hrs"
                />
                <input
                  type="number"
                  min={1}
                  max={10}
                  value={wellForm.fatigue_score}
                  onChange={(e) => setWellForm({ ...wellForm, fatigue_score: Number(e.target.value) })}
                  className="input-field"
                  placeholder="Fatigue 1-10"
                />
                <button type="submit" className="btn-teal">Save Check-In</button>
              </form>
              <div className="space-y-2">
                {wellness.logs?.map((l: any) => (
                  <div key={l.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex justify-between">
                    <span>{l.record_date} • Train: {l.training_hours}h • Sleep: {l.sleep_hours}h</span>
                    <span className="text-electric-400">Fatigue: {l.fatigue_score}/10</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === 'safety' && <SafetyPanel />}
        </>
      )}
    </DashboardShell>
  )
}
