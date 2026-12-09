import { useEffect, useState } from 'react'
import { CheckCircle2, FileCheck2, Shield, Users, XCircle } from 'lucide-react'
import { apiRequest } from '../../api/client'
import { DashboardShell, type NavTab } from '../DashboardShell'

export function VerificationOfficerDashboard() {
  const [tab, setTab] = useState('queue')
  const [queue, setQueue] = useState<any[]>([])
  const [notesMap, setNotesMap] = useState<Record<string, string>>({})
  const [msg, setMsg] = useState('')

  const loadQueue = async () => {
    const res = await apiRequest('/verifications/queue')
    setQueue(res.queue || [])
  }

  useEffect(() => {
    loadQueue()
  }, [])

  const review = async (id: string, decision: 'approved' | 'rejected') => {
    const note = notesMap[id] || (decision === 'approved' ? 'Verified against submitted document.' : 'Insufficient documentation.')
    await apiRequest(`/verifications/${id}/review`, {
      method: 'POST',
      body: JSON.stringify({ decision, review_notes: note }),
    })
    setMsg(`Verification request ${decision}.`)
    loadQueue()
  }

  const tabs: NavTab[] = [{ key: 'queue', label: 'Verification Review Queue', icon: <FileCheck2 className="h-4 w-4" /> }]

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      <div className="space-y-4">
        {queue.map((item) => (
          <div key={item.id} className="card-surface p-5 text-xs space-y-3">
            <div className="flex flex-wrap justify-between gap-2">
              <div>
                <div className="text-sm font-bold text-white">{item.title}</div>
                <div className="text-slate-400">
                  Requester: {item.requester_name} ({item.requester_email}) • Type: {item.target_type}
                </div>
              </div>
              <span className="rounded-full bg-electric-500/15 px-3 py-1 text-electric-400 font-semibold">
                {item.status}
              </span>
            </div>

            {item.ai_flag_status === 'flagged_for_review' && (
              <div className="rounded bg-amber-500/10 border border-amber-500/30 p-2.5 text-amber-300">
                Advisory Flag (Human Review Required): {item.ai_flag_reason}
              </div>
            )}

            <div className="flex flex-col sm:flex-row gap-2">
              <input
                placeholder="Officer review notes / reason..."
                value={notesMap[item.id] ?? item.review_notes}
                onChange={(e) => setNotesMap({ ...notesMap, [item.id]: e.target.value })}
                className="input-field py-2 text-xs"
              />
              <button onClick={() => review(item.id, 'approved')} className="btn-teal py-2 px-3 text-xs shrink-0">
                <CheckCircle2 className="h-3.5 w-3.5" /> Approve
              </button>
              <button onClick={() => review(item.id, 'rejected')} className="btn-secondary py-2 px-3 text-xs text-red-300 shrink-0">
                <XCircle className="h-3.5 w-3.5" /> Reject
              </button>
            </div>
          </div>
        ))}
      </div>
    </DashboardShell>
  )
}

export function AdminDashboard() {
  const [tab, setTab] = useState('users')
  const [data, setData] = useState<any>({ users: [], audit_logs: [] })
  const [msg, setMsg] = useState('')

  const loadAll = async () => {
    const res = await apiRequest('/users/admin/list')
    setData(res)
  }

  useEffect(() => {
    loadAll()
  }, [])

  const toggleStatus = async (userId: string, currentStatus: string) => {
    const next = currentStatus === 'active' ? 'suspended' : 'active'
    await apiRequest(`/users/admin/${userId}/status?status_value=${next}`, { method: 'PATCH' })
    setMsg(`User status updated to ${next}.`)
    loadAll()
  }

  const tabs: NavTab[] = [
    { key: 'users', label: 'User & Role Management', icon: <Users className="h-4 w-4" /> },
    { key: 'audit', label: 'System Audit Logs', icon: <Shield className="h-4 w-4" /> },
  ]

  return (
    <DashboardShell tabs={tabs} activeTab={tab} onSelectTab={setTab}>
      {msg && <div className="mb-4 rounded-lg bg-tealaccent-500/10 border border-tealaccent-500/30 p-3 text-xs text-tealaccent-400">{msg}</div>}
      {tab === 'users' && (
        <div className="card-surface p-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Role</th>
                <th className="py-2 pr-4">Location</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.users.map((u: any) => (
                <tr key={u.id}>
                  <td className="py-2.5 pr-4 font-semibold text-white">{u.full_name}</td>
                  <td className="py-2.5 pr-4 text-slate-300">{u.email}</td>
                  <td className="py-2.5 pr-4 text-electric-400">{u.role_display}</td>
                  <td className="py-2.5 pr-4 text-slate-400">{u.district ? `${u.district}, ` : ''}{u.state}</td>
                  <td className="py-2.5 pr-4 text-tealaccent-400">{u.status}</td>
                  <td className="py-2.5">
                    {u.role !== 'admin' && (
                      <button onClick={() => toggleStatus(u.id, u.status)} className="btn-secondary py-1 px-2.5 text-xs">
                        {u.status === 'active' ? 'Suspend' : 'Activate'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {tab === 'audit' && (
        <div className="card-surface p-5 space-y-2 text-xs">
          {data.audit_logs.map((l: any) => (
            <div key={l.id} className="rounded bg-navy-900 border border-slate-800 p-2.5 flex justify-between">
              <span className="text-white font-medium">{l.action} ({l.entity_type})</span>
              <span className="text-slate-400">{new Date(l.created_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      )}
    </DashboardShell>
  )
}
