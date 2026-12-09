import { useEffect, useState } from 'react'
import { BarChart3, Download, Map } from 'lucide-react'
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiRequest, getStoredToken } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'

export function GovernmentDashboard() {
  const [tab, setTab] = useState('analytics')
  const [data, setData] = useState<any>(null)
  const [districtFilter, setDistrictFilter] = useState('')
  const [error, setError] = useState('')

  const loadAnalytics = async (district = '') => {
    try {
      const qs = district ? `?district=${encodeURIComponent(district)}` : ''
      const res = await apiRequest(`/government/analytics${qs}`)
      setData(res)
    } catch (err: any) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadAnalytics()
  }, [])

  const downloadCsv = async () => {
    const token = getStoredToken()
    const base = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1'
    const res = await fetch(`${base}/government/export`, {
      headers: { Authorization: `Bearer ${token}` },
    })
    const csv = await res.text()
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'athletix_gap_report.csv'
    a.click()
  }

  const tabs: NavTab[] = [
    { key: 'analytics', label: 'Participation Analytics', icon: <BarChart3 className="h-4 w-4" /> },
    { key: 'gapmap', label: 'Sports Development Gap Map', icon: <Map className="h-4 w-4" /> },
  ]

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {error && <div className="mb-4 rounded-lg bg-red-500/10 border border-red-500/30 p-3 text-xs text-red-300">{error}</div>}
      {!data ? (
        <div className="card-surface p-8 text-center text-slate-400">Loading government analytics...</div>
      ) : (
        <div className="space-y-6">
          <div className="card-surface p-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="text-xs font-semibold text-tealaccent-400">{data.jurisdiction}</div>
              <div className="text-[11px] text-slate-400">{data.privacy_notice}</div>
            </div>
            <div className="flex gap-2">
              <input
                placeholder="Filter district..."
                value={districtFilter}
                onChange={(e) => setDistrictFilter(e.target.value)}
                className="input-field py-1.5 text-xs w-40"
              />
              <button onClick={() => loadAnalytics(districtFilter)} className="btn-secondary py-1.5 px-3 text-xs">
                Filter
              </button>
              <button onClick={downloadCsv} className="btn-primary py-1.5 px-3 text-xs">
                <Download className="h-3.5 w-3.5" /> Export CSV
              </button>
            </div>
          </div>

          {tab === 'analytics' && (
            <>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Registered Athletes</div>
                  <div className="text-2xl font-bold text-white mt-1">{data.summary.registered_athletes}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Verified Athletes</div>
                  <div className="text-2xl font-bold text-tealaccent-400 mt-1">{data.summary.verified_athletes}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Female Participation</div>
                  <div className="text-2xl font-bold text-electric-400 mt-1">{data.summary.female_athletes}</div>
                </div>
                <div className="card-surface p-4">
                  <div className="text-xs text-slate-400">Rural vs Urban</div>
                  <div className="text-base font-bold text-white mt-1">
                    {data.summary.rural_athletes} Rural / {data.summary.urban_athletes} Urban
                  </div>
                </div>
              </div>

              <div className="grid gap-6 lg:grid-cols-2">
                <div className="card-surface p-5 h-72">
                  <h3 className="text-sm font-semibold text-white mb-4">Sport-Wise Participation</h3>
                  <ResponsiveContainer width="100%" height="85%">
                    <BarChart data={data.sport_participation}>
                      <XAxis dataKey="sport" stroke="#94A3B8" fontSize={11} />
                      <YAxis stroke="#94A3B8" fontSize={11} allowDecimals={false} />
                      <Tooltip contentStyle={{ backgroundColor: '#0F192E', borderColor: '#334155' }} />
                      <Bar dataKey="count" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="card-surface p-5 h-72">
                  <h3 className="text-sm font-semibold text-white mb-4">District-Wise Participation</h3>
                  <ResponsiveContainer width="100%" height="85%">
                    <BarChart data={data.district_participation}>
                      <XAxis dataKey="district" stroke="#94A3B8" fontSize={11} />
                      <YAxis stroke="#94A3B8" fontSize={11} allowDecimals={false} />
                      <Tooltip contentStyle={{ backgroundColor: '#0F192E', borderColor: '#334155' }} />
                      <Bar dataKey="count" fill="#14B8A6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="card-surface p-4 text-xs text-slate-400">
                Treasury Utilization Status: <strong className="text-amber-300">{data.summary.official_budget_utilization}</strong>
              </div>
            </>
          )}

          {tab === 'gapmap' && (
            <div className="card-surface p-5 overflow-x-auto">
              <h3 className="text-base font-semibold text-white mb-4">Sports Development Gap Map (Underserved District Flags)</h3>
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 text-slate-400">
                  <tr>
                    <th className="py-2 pr-4">District</th>
                    <th className="py-2 pr-4">Athletes</th>
                    <th className="py-2 pr-4">Coaches</th>
                    <th className="py-2 pr-4">Academies</th>
                    <th className="py-2 pr-4">Facilities</th>
                    <th className="py-2 pr-4">Identified Infrastructure Gaps</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {data.gap_map.map((row: any) => (
                    <tr key={row.district}>
                      <td className="py-2.5 pr-4 font-semibold text-white">{row.district}</td>
                      <td className="py-2.5 pr-4">{row.athletes}</td>
                      <td className="py-2.5 pr-4">{row.coaches}</td>
                      <td className="py-2.5 pr-4">{row.academies}</td>
                      <td className="py-2.5 pr-4">{row.facilities}</td>
                      <td className="py-2.5 pr-4 text-amber-300">
                        {row.identified_gaps.length > 0 ? row.identified_gaps.join('; ') : 'Baseline coverage present'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </DashboardShell>
  )
}
