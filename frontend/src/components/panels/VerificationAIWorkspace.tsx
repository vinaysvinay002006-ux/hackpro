import React, { useEffect, useState } from 'react'
import { Brain, CheckCircle2, FileUp, ShieldCheck, Video } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { useAuth } from '../../context/AuthContext'

export function VerificationAIWorkspace() {
  const { user } = useAuth()
  const [verifs, setVerifs] = useState<any[]>([])
  const [reports, setReports] = useState<any[]>([])
  const [movements, setMovements] = useState<Record<string, any>>({})
  const [docFile, setDocFile] = useState<File | null>(null)
  const [verifForm, setVerifForm] = useState({ target_type: 'certificate', title: '' })
  const [videoFile, setVideoFile] = useState<File | null>(null)
  const [sportKey, setSportKey] = useState('sprint_stride')
  const [statusMsg, setStatusMsg] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const loadAll = async () => {
    try {
      const v = await apiRequest('/verifications/mine')
      setVerifs(v.verifications || [])
      if (user?.role === 'athlete' || user?.role === 'coach') {
        const [m, r] = await Promise.all([apiRequest('/ai/supported-movements'), apiRequest('/ai/reports')])
        setMovements(m.movements || {})
        setReports(r.reports || [])
      }
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const submitVerification = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      let documentId: string | undefined
      if (docFile) {
        const fd = new FormData()
        fd.append('document_type', verifForm.target_type)
        fd.append('file', docFile)
        const up = await apiRequest('/documents/upload', { method: 'POST', body: fd })
        documentId = up.document_id
      }
      const res = await apiRequest('/verifications', {
        method: 'POST',
        body: JSON.stringify({ ...verifForm, document_id: documentId }),
      })
      setStatusMsg(`Verification submitted (${res.status}). AI advisory check: ${res.ai_flag_status}.`)
      setVerifForm({ target_type: 'certificate', title: '' })
      setDocFile(null)
      loadAll()
    } catch (err: any) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const analyzeVideo = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!videoFile) return
    setError('')
    setBusy(true)
    try {
      const fd = new FormData()
      fd.append('sport_key', sportKey)
      fd.append('file', videoFile)
      await apiRequest('/ai/analyze-video', { method: 'POST', body: fd })
      setStatusMsg('AI movement analysis report generated.')
      setVideoFile(null)
      loadAll()
    } catch (err: any) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="space-y-6">
      {statusMsg && <div className="rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{statusMsg}</div>}
      {error && <div className="rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}

      {/* Verification Submission */}
      <div className="card-surface p-5 space-y-4">
        <h3 className="text-base font-semibold text-white flex items-center gap-2">
          <ShieldCheck className="h-4 w-4 text-tealaccent-400" /> Authenticity &amp; Document Verification
        </h3>
        <form onSubmit={submitVerification} className="grid gap-3 sm:grid-cols-3">
          <select
            value={verifForm.target_type}
            onChange={(e) => setVerifForm({ ...verifForm, target_type: e.target.value })}
            className="input-field"
          >
            <option value="athlete_identity">Athlete Identity</option>
            <option value="certificate">Sports Certificate</option>
            <option value="achievement">Competition Achievement</option>
            <option value="coach_credential">Coach Credentials</option>
            <option value="academy_registration">Academy Registration</option>
            <option value="sponsor_org">Sponsor Organization</option>
          </select>
          <input
            required
            placeholder="Document / Credential Title"
            value={verifForm.title}
            onChange={(e) => setVerifForm({ ...verifForm, title: e.target.value })}
            className="input-field"
          />
          <input
            type="file"
            accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
            onChange={(e) => setDocFile(e.target.files?.[0] || null)}
            className="input-field py-2 text-xs"
          />
          <button type="submit" disabled={busy} className="btn-primary sm:col-span-3">
            <FileUp className="h-4 w-4" /> Submit to Verification Officer Queue
          </button>
        </form>

        <div className="space-y-2">
          {verifs.map((v) => (
            <div key={v.id} className="rounded-lg bg-navy-900 border border-slate-800 p-3 text-xs flex flex-wrap justify-between gap-2">
              <div>
                <div className="font-semibold text-white">{v.title}</div>
                <div className="text-slate-400">{v.target_type} • AI Flag: {v.ai_flag_status}</div>
                {v.review_notes && <div className="text-electric-400 mt-0.5">Officer Note: {v.review_notes}</div>}
              </div>
              <span className="self-start rounded-full bg-electric-500/15 px-3 py-1 text-electric-400 font-semibold">
                {v.status}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* AI Video Intelligence */}
      {(user?.role === 'athlete' || user?.role === 'coach') && (
        <div className="card-surface p-5 space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h3 className="text-base font-semibold text-white flex items-center gap-2">
              <Brain className="h-4 w-4 text-electric-400" /> AI Athlete Intelligence (OpenCV + MediaPipe Modular CV)
            </h3>
            <span className="text-[11px] text-slate-400">Supports human coaching — never replaces certified coaches</span>
          </div>

          <form onSubmit={analyzeVideo} className="grid gap-3 sm:grid-cols-3">
            <select value={sportKey} onChange={(e) => setSportKey(e.target.value)} className="input-field">
              {Object.entries(movements).map(([key, val]: [string, any]) => (
                <option key={key} value={key}>{val.label}</option>
              ))}
            </select>
            <input
              type="file"
              required
              accept=".mp4,.mov,.avi,.webm"
              onChange={(e) => setVideoFile(e.target.files?.[0] || null)}
              className="input-field py-2 text-xs"
            />
            <button type="submit" disabled={busy || !videoFile} className="btn-teal">
              <Video className="h-4 w-4" /> Analyze Training Video
            </button>
          </form>

          <div className="space-y-4">
            {reports.map((rep) => (
              <div key={rep.id} className="rounded-lg bg-navy-900 border border-slate-800 p-4 space-y-3 text-xs">
                <div className="flex flex-wrap justify-between gap-2">
                  <span className="font-semibold text-white text-sm">{rep.metrics?.sport_label || rep.sport_key}</span>
                  <span className="rounded-full bg-tealaccent-500/15 px-2.5 py-0.5 text-tealaccent-400 font-semibold">
                    Mode: {rep.analysis_mode}
                  </span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  <div className="rounded bg-navy-800 p-2">
                    <div className="text-slate-400">Frames</div>
                    <div className="font-bold text-white">{rep.metrics?.frames_analyzed} ({rep.metrics?.duration_seconds}s)</div>
                  </div>
                  <div className="rounded bg-navy-800 p-2">
                    <div className="text-slate-400">L/R Symmetry</div>
                    <div className="font-bold text-tealaccent-400">{rep.metrics?.left_right_symmetry_pct}%</div>
                  </div>
                  <div className="rounded bg-navy-800 p-2">
                    <div className="text-slate-400">Mean Motion</div>
                    <div className="font-bold text-white">{rep.metrics?.avg_motion_intensity}</div>
                  </div>
                  <div className="rounded bg-navy-800 p-2">
                    <div className="text-slate-400">Lateral Drift</div>
                    <div className="font-bold text-white">{rep.metrics?.lateral_drift_index}</div>
                  </div>
                </div>
                <div className="grid gap-3 sm:grid-cols-3">
                  <div>
                    <div className="font-semibold text-tealaccent-400 mb-1">Strengths</div>
                    {rep.strengths?.map((s: string, i: number) => (
                      <div key={i} className="flex items-start gap-1 text-slate-300"><CheckCircle2 className="h-3.5 w-3.5 mt-0.5 shrink-0 text-tealaccent-400" /> {s}</div>
                    ))}
                  </div>
                  <div>
                    <div className="font-semibold text-amber-300 mb-1">Improvement Areas</div>
                    {rep.improvements?.map((s: string, i: number) => <div key={i} className="text-slate-300">• {s}</div>)}
                  </div>
                  <div>
                    <div className="font-semibold text-electric-400 mb-1">Practice Goals</div>
                    {rep.practice_goals?.map((s: string, i: number) => <div key={i} className="text-slate-300">• {s}</div>)}
                  </div>
                </div>
                <div className="rounded bg-navy-950 p-2 text-[11px] text-slate-400 border border-slate-800">
                  <strong>Transparency Note:</strong> {rep.limitations_note}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
