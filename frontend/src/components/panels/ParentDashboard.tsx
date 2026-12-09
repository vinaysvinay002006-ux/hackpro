import React, { useEffect, useState } from 'react'
import { Bot, Calendar, MessageSquare, ShieldCheck, Users } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'

export function ParentDashboard() {
  const [tab, setTab] = useState('overview')
  const [data, setData] = useState<any>(null)
  const [question, setQuestion] = useState('')
  const [aiReply, setAiReply] = useState<any>(null)
  const [linkEmail, setLinkEmail] = useState('')
  const [commForm, setCommForm] = useState({ athlete_id: '', subject: '', message: '', proposed_meeting_at: 'Saturday 11:00 AM', message_type: 'meeting_request' })
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  const loadData = async () => {
    try {
      const res = await apiRequest('/parents/overview')
      setData(res)
      if (res.linked_athletes?.[0]?.athlete_id && !commForm.athlete_id) {
        setCommForm((prev) => ({ ...prev, athlete_id: res.linked_athletes[0].athlete_id }))
      }
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const tabs: NavTab[] = [
    { key: 'overview', label: 'Parent Connect Overview', icon: <Users className="h-4 w-4" /> },
    { key: 'balance', label: 'Education & Sports Balance', icon: <Calendar className="h-4 w-4" /> },
    { key: 'coach', label: 'Coach Meetings & Messages', icon: <MessageSquare className="h-4 w-4" /> },
    { key: 'assistant', label: 'AI Confidence Assistant', icon: <Bot className="h-4 w-4" /> },
  ]

  const askAssistant = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await apiRequest(`/parents/assistant?question=${encodeURIComponent(question)}`, { method: 'POST' })
    setAiReply(res)
  }

  const linkAthlete = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/parents/link-athlete', {
      method: 'POST',
      body: JSON.stringify({ athlete_email: linkEmail, relationship_type: 'Parent', guardian_consent_given: true }),
    })
    setLinkEmail('')
    setMsg('Athlete link request submitted.')
    loadData()
  }

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/parents/communications', { method: 'POST', body: JSON.stringify(commForm) })
    setCommForm({ ...commForm, subject: '', message: '' })
    setMsg('Message / meeting request sent to Coach.')
    loadData()
  }

  const firstAth = data?.linked_athletes?.find((a: any) => a.authorized)

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {error && <div className="mb-4 rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}

      {!data ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading Parent Connect...</div>
      ) : (
        <>
          {tab === 'overview' && (
            <div className="space-y-6">
              <div className="card-surface p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h2 className="text-base font-semibold text-white">Link Athlete Account</h2>
                  <p className="text-xs text-slate-400">Minor athletes require guardian consent; adult athletes authorize shared sections.</p>
                </div>
                <form onSubmit={linkAthlete} className="flex gap-2">
                  <input
                    type="email"
                    required
                    placeholder="Athlete email"
                    value={linkEmail}
                    onChange={(e) => setLinkEmail(e.target.value)}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary shrink-0">Link</button>
                </form>
              </div>

              {data.linked_athletes.map((ath: any) => (
                <div key={ath.link_id} className="card-surface p-5 space-y-4">
                  <div className="flex flex-wrap justify-between gap-2 border-b border-slate-800 pb-3">
                    <div>
                      <h3 className="text-lg font-bold text-white">{ath.athlete_name}</h3>
                      <div className="text-xs text-slate-400">{ath.sport} • {ath.location}</div>
                    </div>
                    <span className="rounded-full bg-tealaccent-500/15 px-3 py-1 text-xs font-semibold text-tealaccent-400">
                      {ath.verification_stage || ath.status}
                    </span>
                  </div>

                  {!ath.authorized ? (
                    <p className="text-xs text-amber-300">Waiting for athlete sharing authorization.</p>
                  ) : (
                    <div className="grid gap-4 md:grid-cols-2 text-xs">
                      {ath.coach && (
                        <div className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 space-y-1">
                          <div className="text-tealaccent-400 font-semibold flex items-center gap-1">
                            <ShieldCheck className="h-4 w-4" /> Verified Coach
                          </div>
                          <div className="text-white font-semibold">{ath.coach.name}</div>
                          <div className="text-slate-400">{ath.coach.credentials} ({ath.coach.verification_status})</div>
                        </div>
                      )}
                      {ath.academy && (
                        <div className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 space-y-1">
                          <div className="text-electric-400 font-semibold">Verified Academy &amp; Safety</div>
                          <div className="text-white font-semibold">{ath.academy.name}</div>
                          <div className="text-slate-400">{ath.academy.safety_notes}</div>
                        </div>
                      )}
                      {ath.proposals?.map((p: any) => (
                        <div key={p.id} className="md:col-span-2 rounded-lg bg-navy-900 border border-electric-500/30 p-4 space-y-2">
                          <div className="font-semibold text-white text-sm">Convince with Confidence: {p.title}</div>
                          <div className="text-slate-300"><strong>Education Plan:</strong> {p.education_plan}</div>
                          <div className="text-slate-300"><strong>Estimated Monthly Expense:</strong> ₹{p.estimated_monthly_expense_inr.toLocaleString()}</div>
                          <div className="text-slate-300"><strong>Scholarships:</strong> {p.scholarship_options}</div>
                          <div className="text-slate-300"><strong>Safety:</strong> {p.safety_arrangements}</div>
                          <div className="text-tealaccent-400"><strong>Alternative Sports Careers:</strong> {p.alternative_careers}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {tab === 'balance' && (
            <div className="card-surface p-5 space-y-4">
              <h3 className="text-base font-semibold text-white">Combined Academic &amp; Training Schedule</h3>
              {!firstAth ? (
                <p className="text-xs text-slate-400">No authorized athlete schedule available.</p>
              ) : (
                <div className="grid gap-3 sm:grid-cols-2">
                  {firstAth.balance_plan.map((b: any) => (
                    <div key={b.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs">
                      <div className="flex justify-between font-semibold text-white">
                        <span>{b.day_of_week} — {b.title}</span>
                        <span className="text-tealaccent-400 uppercase">{b.category}</span>
                      </div>
                      <div className="text-slate-400 mt-1">{b.time_slot} ({b.hours}h) • {b.notes}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {tab === 'coach' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-4">
                <h3 className="text-base font-semibold text-white">Send Coach Message / Meeting Request</h3>
                <form onSubmit={sendMessage} className="space-y-3">
                  <input
                    required
                    placeholder="Subject (e.g. Exam Month Schedule)"
                    value={commForm.subject}
                    onChange={(e) => setCommForm({ ...commForm, subject: e.target.value })}
                    className="input-field"
                  />
                  <input
                    placeholder="Preferred Meeting Time"
                    value={commForm.proposed_meeting_at}
                    onChange={(e) => setCommForm({ ...commForm, proposed_meeting_at: e.target.value })}
                    className="input-field"
                  />
                  <textarea
                    required
                    rows={3}
                    placeholder="Write your question or concern to the coach..."
                    value={commForm.message}
                    onChange={(e) => setCommForm({ ...commForm, message: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary w-full">Send to Coach</button>
                </form>
              </div>
              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">Communication History</h3>
                {data.communications.map((c: any) => (
                  <div key={c.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
                    <div className="flex justify-between font-semibold text-white">
                      <span>{c.subject}</span>
                      <span className="text-tealaccent-400">{c.status}</span>
                    </div>
                    <p className="text-slate-300">{c.message}</p>
                    {c.coach_reply && <p className="text-electric-400 pt-1">Coach Reply: {c.coach_reply}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === 'assistant' && (
            <div className="card-surface p-5 space-y-4">
              <h3 className="text-base font-semibold text-white">AI Parent Confidence Assistant</h3>
              <div className="flex flex-wrap gap-2">
                {[
                  'How can my child balance board exams with training?',
                  'What alternative careers exist if sports does not work out?',
                  'How do we manage equipment expenses and scholarships?',
                  'How do I verify an academy is safe for girls?',
                ].map((q) => (
                  <button key={q} onClick={() => setQuestion(q)} className="btn-secondary py-1.5 px-3 text-xs">
                    {q}
                  </button>
                ))}
              </div>
              <form onSubmit={askAssistant} className="flex gap-2">
                <input
                  required
                  placeholder="Ask about education balance, expenses, safety, or careers..."
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  className="input-field"
                />
                <button type="submit" className="btn-teal shrink-0">Ask Assistant</button>
              </form>
              {aiReply && (
                <div className="rounded-lg bg-navy-900 border border-slate-800 p-4 space-y-2 text-xs">
                  <p className="text-sm text-white leading-relaxed">{aiReply.answer}</p>
                  <ul className="list-disc pl-5 text-slate-300 space-y-1">
                    {aiReply.key_points?.map((kp: string, idx: number) => <li key={idx}>{kp}</li>)}
                  </ul>
                  <p className="text-[11px] text-amber-300 pt-2 border-t border-slate-800">{aiReply.disclaimer}</p>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </DashboardShell>
  )
}
