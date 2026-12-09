import React, { useEffect, useState } from 'react'
import { Building2, ClipboardList, MessageSquare, Package, ShieldCheck, Users } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'
import { VerificationAIWorkspace } from './VerificationAIWorkspace'

export function CoachDashboard() {
  const [tab, setTab] = useState('athletes')
  const [data, setData] = useState<any>(null)
  const [comms, setComms] = useState<any[]>([])
  const [planForm, setPlanForm] = useState({ athlete_id: '', title: '', plan_details: '', duration_minutes: 60, coach_feedback: '' })
  const [endorseMap, setEndorseMap] = useState<Record<string, string>>({})
  const [replyMap, setReplyMap] = useState<Record<string, string>>({})
  const [msg, setMsg] = useState('')

  const loadAll = async () => {
    const [d, c] = await Promise.all([apiRequest('/coaches/me'), apiRequest('/parents/communications/coach')])
    setData(d)
    setComms(c.communications || [])
    const activeAth = d.athletes?.find((a: any) => a.status === 'active')
    if (activeAth && !planForm.athlete_id) {
      setPlanForm((p) => ({ ...p, athlete_id: activeAth.athlete_id }))
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const tabs: NavTab[] = [
    { key: 'athletes', label: 'Athletes & Training Plans', icon: <Users className="h-4 w-4" /> },
    { key: 'parents', label: 'Parent Messages', icon: <MessageSquare className="h-4 w-4" /> },
    { key: 'verify_ai', label: 'Credentials & AI Video', icon: <ShieldCheck className="h-4 w-4" /> },
  ]

  const approveLink = async (linkId: string, statusVal: string) => {
    await apiRequest(`/coaches/connections/${linkId}?status_value=${statusVal}&endorsement_text=${encodeURIComponent(endorseMap[linkId] || '')}`, {
      method: 'PATCH',
    })
    setMsg(`Athlete connection ${statusVal}.`)
    loadAll()
  }

  const createPlan = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/athletes/training', { method: 'POST', body: JSON.stringify(planForm) })
    setPlanForm({ ...planForm, title: '', plan_details: '', coach_feedback: '' })
    setMsg('Training plan assigned to athlete.')
  }

  const replyParent = async (commId: string) => {
    await apiRequest(`/parents/communications/${commId}/reply?reply_text=${encodeURIComponent(replyMap[commId] || '')}`, {
      method: 'PATCH',
    })
    setMsg('Reply sent to parent.')
    loadAll()
  }

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {!data ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading coach console...</div>
      ) : (
        <>
          {tab === 'athletes' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-4">
                <div className="flex justify-between">
                  <h3 className="text-base font-semibold text-white">Connected Athletes &amp; Endorsements</h3>
                  <span className="text-xs text-tealaccent-400 font-semibold">{data.coach.verification_status}</span>
                </div>
                {data.athletes.map((a: any) => (
                  <div key={a.link_id} className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 text-xs space-y-2">
                    <div className="flex justify-between">
                      <span className="font-semibold text-white">{a.athlete_name} ({a.sport})</span>
                      <span className="text-electric-400">{a.status}</span>
                    </div>
                    <input
                      placeholder="Write coach endorsement..."
                      value={endorseMap[a.link_id] ?? a.endorsement_text}
                      onChange={(e) => setEndorseMap({ ...endorseMap, [a.link_id]: e.target.value })}
                      className="input-field py-1.5 text-xs"
                    />
                    <div className="flex gap-2">
                      <button onClick={() => approveLink(a.link_id, 'active')} className="btn-teal py-1 px-3 text-xs">
                        Approve / Save Endorsement
                      </button>
                      {a.status === 'pending' && (
                        <button onClick={() => approveLink(a.link_id, 'rejected')} className="btn-secondary py-1 px-3 text-xs">
                          Decline
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              <div className="card-surface p-5 space-y-4">
                <h3 className="text-base font-semibold text-white flex items-center gap-2">
                  <ClipboardList className="h-4 w-4 text-electric-400" /> Assign Training Plan
                </h3>
                <form onSubmit={createPlan} className="space-y-3">
                  <select
                    required
                    value={planForm.athlete_id}
                    onChange={(e) => setPlanForm({ ...planForm, athlete_id: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select active athlete</option>
                    {data.athletes
                      .filter((a: any) => a.status === 'active')
                      .map((a: any) => (
                        <option key={a.athlete_id} value={a.athlete_id}>{a.athlete_name}</option>
                      ))}
                  </select>
                  <input
                    required
                    placeholder="Plan title"
                    value={planForm.title}
                    onChange={(e) => setPlanForm({ ...planForm, title: e.target.value })}
                    className="input-field"
                  />
                  <textarea
                    required
                    rows={3}
                    placeholder="Drills, reps, recovery targets..."
                    value={planForm.plan_details}
                    onChange={(e) => setPlanForm({ ...planForm, plan_details: e.target.value })}
                    className="input-field"
                  />
                  <input
                    placeholder="Initial coach note"
                    value={planForm.coach_feedback}
                    onChange={(e) => setPlanForm({ ...planForm, coach_feedback: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary w-full">Assign Plan</button>
                </form>
              </div>
            </div>
          )}

          {tab === 'parents' && (
            <div className="card-surface p-5 space-y-4">
              <h3 className="text-base font-semibold text-white">Parent Inquiries &amp; Meeting Requests</h3>
              {comms.map((c) => (
                <div key={c.id} className="rounded-lg bg-navy-900 border border-slate-800 p-4 text-xs space-y-2">
                  <div className="flex justify-between font-semibold text-white">
                    <span>{c.parent_name}: {c.subject}</span>
                    <span className="text-tealaccent-400">{c.status}</span>
                  </div>
                  <p className="text-slate-300">{c.message}</p>
                  {c.proposed_meeting_at && <div className="text-electric-400">Proposed slot: {c.proposed_meeting_at}</div>}
                  <div className="flex gap-2">
                    <input
                      placeholder="Reply to parent..."
                      value={replyMap[c.id] ?? c.coach_reply}
                      onChange={(e) => setReplyMap({ ...replyMap, [c.id]: e.target.value })}
                      className="input-field py-1.5 text-xs"
                    />
                    <button onClick={() => replyParent(c.id)} className="btn-primary py-1.5 px-3 text-xs shrink-0">Reply</button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {tab === 'verify_ai' && <VerificationAIWorkspace />}
        </>
      )}
    </DashboardShell>
  )
}

export function AcademyDashboard() {
  const [tab, setTab] = useState('facilities')
  const [data, setData] = useState<any>(null)
  const [resources, setResources] = useState<any>({ resources: [], requests: [] })
  const [facForm, setFacForm] = useState({ name: '', capacity: 25, day: 'Friday', slot: '15:00 - 17:00', open_spots: 10 })
  const [resForm, setResForm] = useState({ title: '', category: 'Shoes', condition: 'Good', quantity: 2, location: 'Pune, Maharashtra' })
  const [msg, setMsg] = useState('')

  const loadAll = async () => {
    const [d, r] = await Promise.all([apiRequest('/academies/me'), apiRequest('/resources')])
    setData(d)
    setResources(r)
  }

  useEffect(() => {
    loadAll()
  }, [])

  const tabs: NavTab[] = [
    { key: 'facilities', label: 'Facilities & Smart Slots', icon: <Building2 className="h-4 w-4" /> },
    { key: 'exchange', label: 'Resource Exchange', icon: <Package className="h-4 w-4" /> },
    { key: 'verify', label: 'Academy Verification', icon: <ShieldCheck className="h-4 w-4" /> },
  ]

  const addFacility = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest(
      `/academies/facilities?name=${encodeURIComponent(facForm.name)}&capacity=${facForm.capacity}&day=${encodeURIComponent(facForm.day)}&slot=${encodeURIComponent(facForm.slot)}&open_spots=${facForm.open_spots}`,
      { method: 'POST' },
    )
    setFacForm({ ...facForm, name: '' })
    setMsg('Facility and unused training slot published.')
    loadAll()
  }

  const addResource = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/resources', { method: 'POST', body: JSON.stringify(resForm) })
    setResForm({ ...resForm, title: '' })
    setMsg('Equipment listed in Sports Resource Exchange.')
    loadAll()
  }

  const updateRequest = async (id: string, statusVal: string) => {
    await apiRequest(`/resources/requests/${id}?status_value=${statusVal}&handover_notes=Updated+by+academy`, {
      method: 'PATCH',
    })
    setMsg(`Resource request marked ${statusVal}.`)
    loadAll()
  }

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {!data ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading academy workspace...</div>
      ) : (
        <>
          {tab === 'facilities' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-3">
                <div className="flex justify-between">
                  <h3 className="text-base font-semibold text-white">{data.academy.name}</h3>
                  <span className="text-xs text-tealaccent-400 font-semibold">{data.academy.verification_status}</span>
                </div>
                <p className="text-xs text-slate-300">{data.academy.facilities_summary}</p>
                <p className="text-xs text-electric-400">Safety: {data.academy.safety_notes}</p>
                <div className="space-y-2 pt-2">
                  {data.facilities.map((f: any) => (
                    <div key={f.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs">
                      <div className="font-semibold text-white">{f.name} (Capacity: {f.capacity})</div>
                      {f.unused_slots?.map((s: any, idx: number) => (
                        <div key={idx} className="text-tealaccent-400 mt-1">
                          Unused Slot: {s.day} {s.slot} ({s.open_spots} open spots)
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              </div>

              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">Publish Facility &amp; Unused Community Slot</h3>
                <form onSubmit={addFacility} className="space-y-3">
                  <input
                    required
                    placeholder="Facility name (e.g. Indoor Weightlifting Hall)"
                    value={facForm.name}
                    onChange={(e) => setFacForm({ ...facForm, name: e.target.value })}
                    className="input-field"
                  />
                  <div className="grid grid-cols-2 gap-2">
                    <input
                      placeholder="Day"
                      value={facForm.day}
                      onChange={(e) => setFacForm({ ...facForm, day: e.target.value })}
                      className="input-field"
                    />
                    <input
                      placeholder="Time slot"
                      value={facForm.slot}
                      onChange={(e) => setFacForm({ ...facForm, slot: e.target.value })}
                      className="input-field"
                    />
                  </div>
                  <button type="submit" className="btn-primary w-full">Publish Facility Slot</button>
                </form>
              </div>
            </div>
          )}

          {tab === 'exchange' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">List Unused Sports Equipment</h3>
                <form onSubmit={addResource} className="space-y-3">
                  <input
                    required
                    placeholder="Equipment title (e.g. Sprint Spikes UK 7)"
                    value={resForm.title}
                    onChange={(e) => setResForm({ ...resForm, title: e.target.value })}
                    className="input-field"
                  />
                  <select value={resForm.category} onChange={(e) => setResForm({ ...resForm, category: e.target.value })} className="input-field">
                    <option>Shoes</option>
                    <option>Sports Kit</option>
                    <option>Training Equipment</option>
                    <option>Protective Gear</option>
                    <option>Training Materials</option>
                  </select>
                  <input
                    required
                    placeholder="Location"
                    value={resForm.location}
                    onChange={(e) => setResForm({ ...resForm, location: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-teal w-full">Publish Equipment</button>
                </form>
              </div>
              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">Athlete Equipment Requests</h3>
                {resources.requests.map((req: any) => (
                  <div key={req.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-2">
                    <div className="flex justify-between">
                      <span className="text-white font-semibold">Request #{req.id.slice(0, 8)}</span>
                      <span className="text-tealaccent-400">{req.status}</span>
                    </div>
                    <div className="flex gap-2">
                      <button onClick={() => updateRequest(req.id, 'approved')} className="btn-primary py-1 px-2.5 text-xs">
                        Approve
                      </button>
                      <button onClick={() => updateRequest(req.id, 'handed_over')} className="btn-teal py-1 px-2.5 text-xs">
                        Mark Handed Over
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === 'verify' && <VerificationAIWorkspace />}
        </>
      )}
    </DashboardShell>
  )
}
