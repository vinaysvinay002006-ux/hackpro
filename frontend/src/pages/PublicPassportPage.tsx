import { useEffect, useState } from 'react'
import { Award, Building2, CheckCircle2, QrCode, ShieldCheck } from 'lucide-react'
import { useParams } from 'react-router-dom'
import { apiRequest, getPublicPassportQrUrl } from '../api/client'
import { Navbar } from '../components/Navbar'

export function PublicPassportPage() {
  const { code } = useParams<{ code: string }>()
  const [data, setData] = useState<any>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!code) return
    apiRequest(`/passports/public/${encodeURIComponent(code)}`)
      .then(setData)
      .catch((err) => setError(err.message || 'Passport not found'))
  }, [code])

  return (
    <div className="min-h-screen bg-navy-900 text-slate-100">
      <Navbar />
      <div className="mx-auto max-w-4xl px-4 py-10">
        {error ? (
          <div className="card-surface p-8 text-center text-red-300">{error}</div>
        ) : !data ? (
          <div className="card-surface p-8 text-center text-slate-400">Loading verified Digital Athlete Passport...</div>
        ) : (
          <div className="card-surface p-6 sm:p-8 space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6 border-b border-slate-800 pb-6">
              <div className="space-y-2">
                <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-tealaccent-400">
                  <ShieldCheck className="h-4 w-4" /> ATHLETIX Verified Public Passport
                </div>
                <h1 className="text-3xl font-bold text-white">{data.full_name}</h1>
                <div className="text-sm text-slate-300">
                  {data.sport} • {data.age_category} • {data.location}
                </div>
                <div className="inline-flex items-center gap-2 rounded-full bg-electric-500/15 border border-electric-500/30 px-3 py-1 text-xs font-semibold text-electric-400">
                  <CheckCircle2 className="h-3.5 w-3.5" /> {data.verification_stage}
                </div>
              </div>

              <div className="flex flex-col items-center rounded-xl bg-white p-3 shrink-0">
                <img
                  src={getPublicPassportQrUrl(data.passport_code)}
                  alt={`QR for ${data.passport_code}`}
                  className="h-28 w-28"
                />
                <span className="mt-1 text-[11px] font-bold text-navy-900 flex items-center gap-1">
                  <QrCode className="h-3 w-3" /> {data.passport_code}
                </span>
              </div>
            </div>

            <p className="text-sm text-slate-300">{data.bio}</p>

            {data.academy && (
              <div className="rounded-lg bg-navy-900/80 border border-slate-800 p-4 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Building2 className="h-5 w-5 text-electric-400" />
                  <div>
                    <div className="text-sm font-semibold text-white">{data.academy.name}</div>
                    <div className="text-xs text-slate-400">Academy Affiliation</div>
                  </div>
                </div>
                <span className="text-xs text-tealaccent-400 font-semibold">{data.academy.verification_status}</span>
              </div>
            )}

            <div className="grid gap-6 sm:grid-cols-2">
              <div className="space-y-3">
                <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                  <Award className="h-4 w-4 text-electric-400" /> Verified Achievements
                </h2>
                {data.achievements.length === 0 ? (
                  <p className="text-xs text-slate-500">Hidden by athlete or none listed.</p>
                ) : (
                  data.achievements.map((a: any, idx: number) => (
                    <div key={idx} className="rounded-lg bg-navy-900/70 border border-slate-800 p-3 text-xs">
                      <div className="font-semibold text-white">{a.title}</div>
                      <div className="text-slate-400">{a.event_name} ({a.level})</div>
                      <div className="text-tealaccent-400 mt-1">{a.medal_or_rank} • {a.verification_status}</div>
                    </div>
                  ))
                )}
              </div>

              <div className="space-y-3">
                <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
                  Coach Endorsements &amp; Competitions
                </h2>
                {data.endorsements.map((e: string, i: number) => (
                  <div key={i} className="rounded-lg bg-navy-900/70 border border-slate-800 p-3 text-xs text-slate-200 italic">
                    &ldquo;{e}&rdquo;
                  </div>
                ))}
                {data.competitions.map((c: any, i: number) => (
                  <div key={i} className="rounded-lg bg-navy-900/70 border border-slate-800 p-3 text-xs">
                    <div className="font-semibold text-white">{c.title}</div>
                    <div className="text-slate-400">{c.level} • {c.selection_stage}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-lg bg-navy-950 border border-slate-800 p-3 text-xs text-slate-400">
              Certificates verified on record: <strong className="text-white">{data.certificates_count}</strong> •
              Information displayed respects the athlete&apos;s Digital Passport privacy settings.
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
