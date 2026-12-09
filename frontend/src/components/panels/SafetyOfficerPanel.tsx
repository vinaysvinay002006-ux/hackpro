import { useEffect, useState } from 'react'
import { MapPin, ShieldAlert } from 'lucide-react'
import { apiRequest } from '../../api/client'

export function SafetyOfficerPanel() {
  const [incidents, setIncidents] = useState<any[]>([])
  const [journeys, setJourneys] = useState<any[]>([])
  const [notesMap, setNotesMap] = useState<Record<string, string>>({})
  const [statusMap, setStatusMap] = useState<Record<string, string>>({})
  const [error, setError] = useState('')

  const loadQueue = async () => {
    try {
      const data = await apiRequest('/safety/officer/dashboard')
      setIncidents(data.incidents || [])
      setJourneys(data.active_journeys || [])
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadQueue()
  }, [])

  const updateIncident = async (id: string) => {
    await apiRequest(`/safety/officer/incidents/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({
        status: statusMap[id] || 'under_review',
        officer_notes: notesMap[id] || 'Reviewed by Safety Officer',
      }),
    })
    loadQueue()
  }

  return (
    <div className="space-y-6">
      <div className="card-surface p-5 border-tealaccent-500/30">
        <div className="flex items-center gap-2 text-tealaccent-400 font-semibold text-sm">
          <ShieldAlert className="h-4 w-4" /> Authorized Women Athlete Safety Officer Console
        </div>
        <p className="text-xs text-slate-400 mt-1">
          Restricted confidential access. Reports here are hidden from coaches, sponsors, academies, and government roles.
        </p>
      </div>

      {error && <div className="rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}

      <div className="card-surface p-5 space-y-4">
        <h3 className="text-base font-semibold text-white flex items-center gap-2">
          <MapPin className="h-4 w-4 text-electric-400" /> Active &amp; Missed Safe Journeys
        </h3>
        {journeys.length === 0 ? (
          <p className="text-xs text-slate-400">No active or missed journeys.</p>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {journeys.map((j) => (
              <div key={j.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
                <div className="flex justify-between font-semibold text-white">
                  <span>{j.athlete_name}</span>
                  <span className={j.status === 'missed_checkin' ? 'text-red-400' : 'text-tealaccent-400'}>
                    {j.status}
                  </span>
                </div>
                <div className="text-slate-400">{j.origin} → {j.destination}</div>
                <div className="text-slate-500">
                  {j.consent_location_shared && j.last_lat
                    ? `Consent Coordinates: ${j.last_lat}, ${j.last_lng}`
                    : 'Location sharing not consented'}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card-surface p-5 space-y-4">
        <h3 className="text-base font-semibold text-white">Confidential Incident Queue</h3>
        <div className="space-y-4">
          {incidents.map((inc) => (
            <div key={inc.id} className="rounded-lg bg-navy-900 border border-slate-800 p-4 space-y-3 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="font-semibold text-white text-sm">{inc.title}</span>
                  <div className="text-slate-400">
                    Reporter: {inc.reporter_name} • Category: {inc.category} • Location: {inc.location || 'N/A'}
                  </div>
                </div>
                <span className="rounded-full bg-electric-500/15 px-3 py-1 text-electric-400 font-semibold">
                  {inc.status}
                </span>
              </div>
              <p className="text-slate-300">{inc.description}</p>
              <div className="grid gap-2 sm:grid-cols-3">
                <select
                  value={statusMap[inc.id] || inc.status}
                  onChange={(e) => setStatusMap({ ...statusMap, [inc.id]: e.target.value })}
                  className="input-field py-2 text-xs"
                >
                  <option value="submitted">Submitted</option>
                  <option value="under_review">Under Review</option>
                  <option value="action_taken">Action Taken</option>
                  <option value="resolved">Resolved</option>
                </select>
                <input
                  placeholder="Officer follow-up notes..."
                  value={notesMap[inc.id] ?? inc.officer_notes}
                  onChange={(e) => setNotesMap({ ...notesMap, [inc.id]: e.target.value })}
                  className="input-field py-2 text-xs sm:col-span-2"
                />
              </div>
              <button onClick={() => updateIncident(inc.id)} className="btn-primary py-1.5 px-3 text-xs">
                Save Follow-Up
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
