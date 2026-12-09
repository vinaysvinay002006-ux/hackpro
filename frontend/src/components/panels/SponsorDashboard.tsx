import React, { useEffect, useState } from 'react'
import { Award, CheckCircle2, Search, ShieldCheck } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'
import { VerificationAIWorkspace } from './VerificationAIWorkspace'

export function SponsorDashboard() {
  const [tab, setTab] = useState('discover')
  const [sponsorData, setSponsorData] = useState<any>(null)
  const [athletes, setAthletes] = useState<any[]>([])
  const [offerForm, setOfferForm] = useState({
    athlete_id: '',
    sponsorship_type: 'equipment',
    title: '',
    description: '',
    amount_inr: 25000,
  })
  const [msg, setMsg] = useState('')

  const loadAll = async () => {
    const [sp, ath] = await Promise.all([apiRequest('/sponsors/me'), apiRequest('/athletes/discover?verified_only=true')])
    setSponsorData(sp)
    setAthletes(ath.athletes || [])
    if (ath.athletes?.[0]?.id && !offerForm.athlete_id) {
      setOfferForm((p) => ({ ...p, athlete_id: ath.athletes[0].id }))
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const tabs: NavTab[] = [
    { key: 'discover', label: 'Discover & Sponsor', icon: <Search className="h-4 w-4" /> },
    { key: 'impact', label: 'Impact & Milestones', icon: <Award className="h-4 w-4" /> },
    { key: 'verify', label: 'Organization Verification', icon: <ShieldCheck className="h-4 w-4" /> },
  ]

  const sendOffer = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/sponsors/offers', { method: 'POST', body: JSON.stringify(offerForm) })
    setOfferForm({ ...offerForm, title: '', description: '' })
    setMsg('Demo sponsorship offer sent to verified athlete.')
    loadAll()
  }

  const completeMilestone = async (offerId: string) => {
    await apiRequest(`/sponsors/offers/${offerId}/milestone?milestone_index=1&status_value=completed&evidence=Verified+Impact+Report`, {
      method: 'PATCH',
    })
    setMsg('Milestone evidence updated.')
    loadAll()
  }

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {!sponsorData ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading sponsor ecosystem...</div>
      ) : (
        <>
          {tab === 'discover' && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">Verified Athletes Seeking Support</h3>
                {athletes.map((a) => (
                  <div key={a.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3.5 text-xs flex justify-between gap-3">
                    <div>
                      <div className="font-semibold text-white">{a.full_name} • {a.sport_name}</div>
                      <div className="text-slate-400">{a.district}, {a.state} • {a.verification_stage}</div>
                      <div className="text-tealaccent-400 mt-0.5">Passport: {a.passport_code} • Achievements: {a.achievements_count}</div>
                    </div>
                    <button
                      onClick={() => setOfferForm({ ...offerForm, athlete_id: a.id })}
                      className="btn-secondary py-1 px-3 text-xs self-center shrink-0"
                    >
                      Select
                    </button>
                  </div>
                ))}
              </div>

              <div className="card-surface p-5 space-y-4">
                <h3 className="text-base font-semibold text-white">Send Sponsorship Offer (Demo Commitment)</h3>
                <p className="text-[11px] text-amber-300">{sponsorData.impact_summary.note}</p>
                <form onSubmit={sendOffer} className="space-y-3">
                  <select
                    required
                    value={offerForm.athlete_id}
                    onChange={(e) => setOfferForm({ ...offerForm, athlete_id: e.target.value })}
                    className="input-field"
                  >
                    {athletes.map((a) => (
                      <option key={a.id} value={a.id}>{a.full_name} ({a.sport_name})</option>
                    ))}
                  </select>
                  <select
                    value={offerForm.sponsorship_type}
                    onChange={(e) => setOfferForm({ ...offerForm, sponsorship_type: e.target.value })}
                    className="input-field"
                  >
                    <option value="individual">Individual Sponsorship</option>
                    <option value="equipment">Equipment Support</option>
                    <option value="travel">Travel Support</option>
                    <option value="training">Training Support</option>
                    <option value="tournament">Tournament Sponsorship</option>
                  </select>
                  <input
                    required
                    placeholder="Support Offer Title"
                    value={offerForm.title}
                    onChange={(e) => setOfferForm({ ...offerForm, title: e.target.value })}
                    className="input-field"
                  />
                  <input
                    type="number"
                    min={500}
                    value={offerForm.amount_inr}
                    onChange={(e) => setOfferForm({ ...offerForm, amount_inr: Number(e.target.value) })}
                    className="input-field"
                  />
                  <textarea
                    rows={2}
                    placeholder="Commitment terms & milestone goals..."
                    value={offerForm.description}
                    onChange={(e) => setOfferForm({ ...offerForm, description: e.target.value })}
                    className="input-field"
                  />
                  <button type="submit" className="btn-primary w-full">Send Demo Sponsorship Offer</button>
                </form>
              </div>
            </div>
          )}

          {tab === 'impact' && (
            <div className="space-y-6">
              <div className="grid gap-4 sm:grid-cols-3">
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Demo Commitments (INR)</div>
                  <div className="text-2xl font-bold text-tealaccent-400 mt-1">
                    ₹{sponsorData.impact_summary.total_demo_committed_inr.toLocaleString()}
                  </div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Active Beneficiaries</div>
                  <div className="text-2xl font-bold text-white mt-1">{sponsorData.impact_summary.active_beneficiaries}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Total Offers Sent</div>
                  <div className="text-2xl font-bold text-electric-400 mt-1">{sponsorData.impact_summary.offers_total}</div>
                </div>
              </div>

              <div className="card-surface p-5 space-y-3">
                <h3 className="text-base font-semibold text-white">Sponsorship Milestone Tracker</h3>
                {sponsorData.offers.map((o: any) => (
                  <div key={o.id} className="rounded-lg bg-navy-900 border border-slate-800 p-4 text-xs space-y-2">
                    <div className="flex justify-between">
                      <span className="font-semibold text-white text-sm">{o.title} — {o.athlete_name}</span>
                      <span className="text-tealaccent-400 font-semibold">{o.status}</span>
                    </div>
                    <div className="text-slate-400">{o.impact_summary}</div>
                    <div className="flex flex-wrap gap-2">
                      {o.milestones?.map((m: any, idx: number) => (
                        <span key={idx} className="inline-flex items-center gap-1 rounded bg-navy-800 border border-slate-700 px-2.5 py-1">
                          <CheckCircle2 className="h-3 w-3 text-tealaccent-400" /> {m.title}: {m.status}
                        </span>
                      ))}
                    </div>
                    {o.status === 'accepted' && (
                      <button onClick={() => completeMilestone(o.id)} className="btn-teal py-1 px-3 text-xs">
                        Verify &amp; Complete Next Milestone
                      </button>
                    )}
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
