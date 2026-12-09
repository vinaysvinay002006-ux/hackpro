import React, { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle, MapPin, PhoneCall, ShieldAlert, UserPlus } from 'lucide-react'
import { apiRequest } from '../../api/client'

export function SafetyPanel() {
  const [contacts, setContacts] = useState<any[]>([])
  const [journeys, setJourneys] = useState<any[]>([])
  const [incidents, setIncidents] = useState<any[]>([])
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')

  const [contactForm, setContactForm] = useState({ name: '', relationship_label: 'Parent', phone: '', email: '' })
  const [journeyForm, setJourneyForm] = useState({
    origin: 'Academy Hostel',
    destination: 'District Stadium',
    eta_minutes: 30,
    check_in_interval_minutes: 15,
    consent_location_shared: true,
    last_lat: 18.5204,
    last_lng: 73.8567,
  })
  const [incForm, setIncForm] = useState({
    category: 'Harassment',
    title: '',
    description: '',
    location: '',
    is_anonymous: false,
  })

  const loadAll = async () => {
    try {
      const [c, j, i] = await Promise.all([
        apiRequest('/safety/trusted-contacts'),
        apiRequest('/safety/journeys/mine'),
        apiRequest('/safety/incidents/mine'),
      ])
      setContacts(c.contacts || [])
      setJourneys(j.journeys || [])
      setIncidents(i.incidents || [])
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const triggerSimulatedSos = async () => {
    setError('')
    try {
      const res = await apiRequest('/safety/sos?location=Training+Complex+Gate&note=Simulated+SOS+demo+check', {
        method: 'POST',
      })
      setNotice(res.message)
      loadAll()
    } catch (err: any) {
      setError(err.message)
    }
  }

  const addContact = async (e: React.FormEvent) => {
    e.preventDefault()
    await apiRequest('/safety/trusted-contacts', { method: 'POST', body: JSON.stringify(contactForm) })
    setContactForm({ name: '', relationship_label: 'Parent', phone: '', email: '' })
    loadAll()
  }

  const startJourney = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await apiRequest('/safety/journeys', { method: 'POST', body: JSON.stringify(journeyForm) })
    setNotice(res.notice)
    loadAll()
  }

  const checkInJourney = async (id: string, action: string) => {
    await apiRequest(`/safety/journeys/${id}/checkin?action=${action}`, { method: 'POST' })
    loadAll()
  }

  const submitIncident = async (e: React.FormEvent) => {
    e.preventDefault()
    const res = await apiRequest('/safety/incidents', { method: 'POST', body: JSON.stringify(incForm) })
    setNotice(res.message)
    setIncForm({ category: 'Harassment', title: '', description: '', location: '', is_anonymous: false })
    loadAll()
  }

  return (
    <div className="space-y-6">
      <div className="card-surface p-5 border-amber-500/40 bg-amber-500/5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-amber-300 font-semibold text-sm">
            <ShieldAlert className="h-4 w-4" /> Women Athlete Safety Centre (Confidential)
          </div>
          <p className="text-xs text-slate-300">
            Reports are strictly isolated to you and authorized Women Athlete Safety Officers. SOS below is a{' '}
            <strong>simulated demonstration</strong> and does not contact real 112/police services.
          </p>
        </div>
        <button
          onClick={triggerSimulatedSos}
          className="inline-flex items-center gap-2 rounded-lg bg-red-600 hover:bg-red-700 px-4 py-2.5 text-sm font-bold text-white shrink-0 transition"
        >
          <AlertTriangle className="h-4 w-4" /> Trigger Simulated SOS (Demo)
        </button>
      </div>

      {notice && <div className="rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{notice}</div>}
      {error && <div className="rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Safe Journey Tracker */}
        <div className="card-surface p-5 space-y-4">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <MapPin className="h-4 w-4 text-electric-400" /> Safe Journey Tracking (Consent-Based)
          </h3>
          <form onSubmit={startJourney} className="grid gap-3 sm:grid-cols-2">
            <input
              required
              placeholder="Origin"
              value={journeyForm.origin}
              onChange={(e) => setJourneyForm({ ...journeyForm, origin: e.target.value })}
              className="input-field"
            />
            <input
              required
              placeholder="Destination"
              value={journeyForm.destination}
              onChange={(e) => setJourneyForm({ ...journeyForm, destination: e.target.value })}
              className="input-field"
            />
            <input
              type="number"
              min={5}
              value={journeyForm.eta_minutes}
              onChange={(e) => setJourneyForm({ ...journeyForm, eta_minutes: Number(e.target.value) })}
              className="input-field"
              placeholder="ETA (mins)"
            />
            <label className="flex items-center gap-2 text-xs text-slate-300">
              <input
                type="checkbox"
                checked={journeyForm.consent_location_shared}
                onChange={(e) => setJourneyForm({ ...journeyForm, consent_location_shared: e.target.checked })}
              />
              Consent to share coordinates with Safety Officer
            </label>
            <button type="submit" className="btn-primary sm:col-span-2">
              Start Safe Journey
            </button>
          </form>

          <div className="space-y-2">
            {journeys.map((j) => (
              <div key={j.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex flex-col gap-2">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-white">{j.origin} → {j.destination}</span>
                  <span className="rounded-full bg-electric-500/15 px-2.5 py-0.5 text-electric-400 font-semibold">
                    {j.status}
                  </span>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button onClick={() => checkInJourney(j.id, 'safe')} className="btn-teal py-1 px-2.5 text-xs">
                    <CheckCircle className="h-3.5 w-3.5" /> Check-In Safe
                  </button>
                  <button onClick={() => checkInJourney(j.id, 'missed')} className="btn-secondary py-1 px-2.5 text-xs text-amber-300">
                    Simulate Missed Check-In
                  </button>
                  <button onClick={() => checkInJourney(j.id, 'complete')} className="btn-secondary py-1 px-2.5 text-xs">
                    Complete Journey
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Trusted Contacts */}
        <div className="card-surface p-5 space-y-4">
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <PhoneCall className="h-4 w-4 text-tealaccent-400" /> Trusted Emergency Contacts
          </h3>
          <form onSubmit={addContact} className="grid gap-3 sm:grid-cols-2">
            <input
              required
              placeholder="Contact Name"
              value={contactForm.name}
              onChange={(e) => setContactForm({ ...contactForm, name: e.target.value })}
              className="input-field"
            />
            <input
              required
              placeholder="Relationship"
              value={contactForm.relationship_label}
              onChange={(e) => setContactForm({ ...contactForm, relationship_label: e.target.value })}
              className="input-field"
            />
            <input
              required
              placeholder="Phone Number"
              value={contactForm.phone}
              onChange={(e) => setContactForm({ ...contactForm, phone: e.target.value })}
              className="input-field"
            />
            <button type="submit" className="btn-secondary">
              <UserPlus className="h-4 w-4" /> Add Contact
            </button>
          </form>
          <div className="space-y-2">
            {contacts.map((c) => (
              <div key={c.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex justify-between">
                <div>
                  <div className="font-semibold text-white">{c.name} ({c.relationship_label})</div>
                  <div className="text-slate-400">{c.phone}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Confidential Incident Reporting */}
      <div className="card-surface p-5 space-y-4">
        <h3 className="text-base font-semibold text-white">Confidential Safety Incident Report</h3>
        <form onSubmit={submitIncident} className="grid gap-3 sm:grid-cols-2">
          <select
            value={incForm.category}
            onChange={(e) => setIncForm({ ...incForm, category: e.target.value })}
            className="input-field"
          >
            {[
              'Harassment',
              'Discrimination',
              'Unsafe transport',
              'Unsafe accommodation',
              'Coach misconduct',
              'Academy misconduct',
              'Bullying',
              'Other safety concerns',
            ].map((cat) => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
          <input
            required
            placeholder="Report Title"
            value={incForm.title}
            onChange={(e) => setIncForm({ ...incForm, title: e.target.value })}
            className="input-field"
          />
          <input
            placeholder="Location / Venue"
            value={incForm.location}
            onChange={(e) => setIncForm({ ...incForm, location: e.target.value })}
            className="input-field"
          />
          <label className="flex items-center gap-2 text-xs text-slate-300">
            <input
              type="checkbox"
              checked={incForm.is_anonymous}
              onChange={(e) => setIncForm({ ...incForm, is_anonymous: e.target.checked })}
            />
            Submit anonymously to Safety Officer
          </label>
          <textarea
            required
            rows={3}
            placeholder="Describe concern confidentially..."
            value={incForm.description}
            onChange={(e) => setIncForm({ ...incForm, description: e.target.value })}
            className="input-field sm:col-span-2"
          />
          <button type="submit" className="btn-primary sm:col-span-2">Submit Confidential Report</button>
        </form>

        <div className="space-y-2 pt-2">
          <div className="text-xs font-semibold uppercase text-slate-400">Your Submitted Reports</div>
          {incidents.map((inc) => (
            <div key={inc.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs space-y-1">
              <div className="flex justify-between">
                <span className="font-semibold text-white">{inc.title}</span>
                <span className="text-tealaccent-400 font-semibold">{inc.status}</span>
              </div>
              <div className="text-slate-400">{inc.category} • {inc.location}</div>
              {inc.officer_notes && <div className="text-electric-400">Safety Officer Follow-Up: {inc.officer_notes}</div>}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
