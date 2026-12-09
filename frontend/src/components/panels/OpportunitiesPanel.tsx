import { useEffect, useState } from 'react'
import { Award, Briefcase, Calendar, Compass, Package, Sparkles } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { useAuth } from '../../context/AuthContext'

export function OpportunitiesPanel() {
  const { user } = useAuth()
  const [scholarships, setScholarships] = useState<any[]>([])
  const [competitions, setCompetitions] = useState<any[]>([])
  const [matches, setMatches] = useState<any>(null)
  const [resources, setResources] = useState<any[]>([])
  const [careers, setCareers] = useState<any>({ pathways: [], mentorships: [], disclaimer: '' })
  const [msg, setMsg] = useState('')

  const loadData = async () => {
    const [sch, comp, res, car] = await Promise.all([
      apiRequest('/opportunities/scholarships'),
      apiRequest('/opportunities/competitions'),
      apiRequest('/resources'),
      apiRequest('/careers/pathways'),
    ])
    setScholarships(sch.scholarships || [])
    setCompetitions(comp.competitions || [])
    setResources(res.resources || [])
    setCareers(car)

    if (user?.role === 'athlete') {
      const m = await apiRequest('/opportunities/matches')
      setMatches(m)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const trackScholarship = async (id: string) => {
    const r = await apiRequest(`/opportunities/scholarships/${id}/apply`, { method: 'POST' })
    setMsg(`Scholarship tracked (status: ${r.status}). Complete external official portal if linked.`)
  }

  const registerCompetition = async (id: string) => {
    const r = await apiRequest(`/opportunities/competitions/${id}/register`, { method: 'POST' })
    setMsg(`Competition/Trial registered (${r.selection_stage}).`)
  }

  const requestResource = async (id: string) => {
    await apiRequest(`/resources/${id}/request?notes=Needed+for+training`, { method: 'POST' })
    setMsg('Resource request sent to verified academy/donor.')
    loadData()
  }

  const connectMentor = async (id: string) => {
    await apiRequest(`/careers/mentorships/${id}/connect`, { method: 'POST' })
    setMsg('Mentorship connection requested.')
    loadData()
  }

  return (
    <div className="space-y-6">
      {msg && <div className="rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}

      {matches && (
        <div className="card-surface p-5 space-y-3 border-electric-500/30">
          <div className="flex items-center gap-2 text-electric-400 font-semibold text-sm">
            <Sparkles className="h-4 w-4" /> AI Opportunity Matching (Transparent Rules)
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 text-xs">
            <div className="rounded-lg bg-navy-900 border border-slate-800 p-3">
              <div className="text-slate-400">Top Scholarship Match</div>
              <div className="font-semibold text-white mt-1">{matches.scholarships?.[0]?.title || 'None'}</div>
              <div className="text-tealaccent-400 mt-1">Score: {matches.scholarships?.[0]?.match_score || 0}%</div>
            </div>
            <div className="rounded-lg bg-navy-900 border border-slate-800 p-3">
              <div className="text-slate-400">Top Competition Match</div>
              <div className="font-semibold text-white mt-1">{matches.competitions?.[0]?.title || 'None'}</div>
              <div className="text-tealaccent-400 mt-1">Score: {matches.competitions?.[0]?.match_score || 0}%</div>
            </div>
            <div className="rounded-lg bg-navy-900 border border-slate-800 p-3">
              <div className="text-slate-400">Top Coach Match</div>
              <div className="font-semibold text-white mt-1">{matches.coaches?.[0]?.name || 'None'}</div>
              <div className="text-tealaccent-400 mt-1">Score: {matches.coaches?.[0]?.match_score || 0}%</div>
            </div>
            <div className="rounded-lg bg-navy-900 border border-slate-800 p-3">
              <div className="text-slate-400">Top Academy Match</div>
              <div className="font-semibold text-white mt-1">{matches.academies?.[0]?.name || 'None'}</div>
              <div className="text-tealaccent-400 mt-1">Score: {matches.academies?.[0]?.match_score || 0}%</div>
            </div>
          </div>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Award className="h-4 w-4 text-electric-400" /> Scholarships &amp; Grants Hub
          </h3>
          {scholarships.map((s) => (
            <div key={s.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 text-xs space-y-2">
              <div className="flex justify-between gap-2">
                <span className="font-semibold text-white text-sm">{s.title}</span>
                <span className="text-tealaccent-400 font-bold">₹{s.amount_inr.toLocaleString()}</span>
              </div>
              <div className="text-slate-400">{s.provider_name} • Sport: {s.sport_focus} • Deadline: {s.deadline}</div>
              <div className="text-slate-300">{s.eligibility}</div>
              <div className="text-slate-500">Source: {s.source_name} (Updated: {s.last_updated})</div>
              {user?.role === 'athlete' && (
                <button onClick={() => trackScholarship(s.id)} className="btn-primary py-1.5 px-3 text-xs">
                  Track Application Checklist
                </button>
              )}
            </div>
          ))}
        </div>

        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Calendar className="h-4 w-4 text-tealaccent-400" /> Competitions &amp; Transparent Trials
          </h3>
          {competitions.map((c) => (
            <div key={c.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 text-xs space-y-2">
              <div className="flex justify-between gap-2">
                <span className="font-semibold text-white text-sm">{c.title}</span>
                <span className="rounded-full bg-electric-500/15 px-2.5 py-0.5 text-electric-400 font-semibold">
                  {c.is_trial ? 'Trial' : c.level}
                </span>
              </div>
              <div className="text-slate-400">{c.venue} ({c.district}, {c.state}) • Starts {c.start_date}</div>
              <div className="text-slate-300">{c.eligibility}</div>
              <div className="text-slate-500">Source: {c.source_name} (Updated: {c.last_updated})</div>
              {user?.role === 'athlete' && (
                <button onClick={() => registerCompetition(c.id)} className="btn-teal py-1.5 px-3 text-xs">
                  Register &amp; Track Trial Stage
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Resource Exchange & Career Transition */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Package className="h-4 w-4 text-electric-400" /> Sports Resource Exchange (Free Gear Sharing)
          </h3>
          {resources.map((r) => (
            <div key={r.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex items-center justify-between gap-3">
              <div>
                <div className="font-semibold text-white">{r.title}</div>
                <div className="text-slate-400">{r.category} • {r.condition} • Qty: {r.quantity} • {r.location}</div>
              </div>
              {user?.role === 'athlete' && r.status === 'available' && (
                <button onClick={() => requestResource(r.id)} className="btn-secondary py-1.5 px-3 text-xs shrink-0">
                  Request Gear
                </button>
              )}
            </div>
          ))}
        </div>

        <div className="card-surface p-5 space-y-3">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Briefcase className="h-4 w-4 text-tealaccent-400" /> Career Transition &amp; Former Athlete Mentorship
          </h3>
          <p className="text-[11px] text-slate-400">{careers.disclaimer}</p>
          {careers.pathways.map((p: any) => (
            <div key={p.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
              <div className="font-semibold text-white">{p.title} ({p.track})</div>
              <div className="text-slate-300">{p.summary}</div>
            </div>
          ))}
          {careers.mentorships.map((m: any) => (
            <div key={m.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex items-center justify-between gap-3">
              <div>
                <div className="font-semibold text-electric-400 flex items-center gap-1">
                  <Compass className="h-3.5 w-3.5" /> {m.mentor_name}
                </div>
                <div className="text-slate-400">{m.topic} • {m.sport}</div>
              </div>
              {user?.role === 'athlete' && m.status === 'open' && (
                <button onClick={() => connectMentor(m.id)} className="btn-secondary py-1.5 px-3 text-xs shrink-0">
                  Request Mentor
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
