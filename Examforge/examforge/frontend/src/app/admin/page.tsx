'use client'
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { adminAPI, aiAPI } from '@/lib/api'
import toast from 'react-hot-toast'
import {
  Users, Database, CheckCircle, Clock, Bot, Shield,
  Trash2, Check, RefreshCw, Plus, UserCheck, UserX
} from 'lucide-react'

export default function AdminPage() {
  const [stats, setStats] = useState<any>(null)
  const [users, setUsers] = useState<any[]>([])
  const [pending, setPending] = useState<any[]>([])
  const [activeTab, setActiveTab] = useState<'overview' | 'questions' | 'users' | 'generate'>('overview')
  const [generating, setGenerating] = useState(false)
  const [genForm, setGenForm] = useState({
    exam_type: 'NEET', subject: 'Physics', topic: 'Laws of Motion',
    difficulty_level: 3, count: 5, question_type: 'MCQ',
  })

  const loadData = async () => {
    try {
      const [statsRes, usersRes, pendingRes] = await Promise.all([
        adminAPI.getStats(), adminAPI.getUsers(), adminAPI.getPendingQuestions(),
      ])
      setStats(statsRes.data)
      setUsers(usersRes.data)
      setPending(pendingRes.data)
    } catch { }
  }

  useEffect(() => { loadData() }, [])

  const approveQuestion = async (id: number) => {
    await adminAPI.bulkApprove([id])
    setPending((p) => p.filter((q) => q.id !== id))
    toast.success('Question approved')
  }

  const toggleUser = async (userId: number) => {
    await adminAPI.toggleUser(userId)
    setUsers((u) => u.map((user) => user.id === userId ? { ...user, is_active: !user.is_active } : user))
    toast.success('User status updated')
  }

  const generateQuestions = async () => {
    setGenerating(true)
    try {
      const res = await aiAPI.generateQuestions(genForm)
      toast.success(`${res.data.generated} questions generated for review!`)
      await loadData()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Generation failed')
    } finally {
      setGenerating(false)
    }
  }

  const statCards = [
    { label: 'Total Users', value: stats?.total_users ?? 0, icon: Users, color: 'text-brand-400' },
    { label: 'Active Users', value: stats?.active_users ?? 0, icon: UserCheck, color: 'text-emerald-400' },
    { label: 'Total Questions', value: stats?.total_questions ?? 0, icon: Database, color: 'text-purple-400' },
    { label: 'Approved Qs', value: stats?.approved_questions ?? 0, icon: CheckCircle, color: 'text-emerald-400' },
    { label: 'Pending Review', value: stats?.pending_questions ?? 0, icon: Clock, color: 'text-orange-400' },
    { label: 'AI Generated', value: stats?.ai_generated_questions ?? 0, icon: Bot, color: 'text-pink-400' },
  ]

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'questions', label: `Pending (${pending.length})` },
    { id: 'users', label: 'Users' },
    { id: 'generate', label: '✨ AI Generate' },
  ]

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="mb-6">
        <h1 className="font-display text-3xl font-bold text-slate-100 flex items-center gap-3">
          <Shield className="w-7 h-7 text-orange-400" />
          Admin Dashboard
        </h1>
      </motion.div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 bg-slate-800/50 p-1 rounded-xl w-fit">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              activeTab === tab.id ? 'bg-brand-600 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {statCards.map((card, i) => (
            <motion.div
              key={card.label}
              initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}
              className="card p-5"
            >
              <card.icon className={`w-5 h-5 ${card.color} mb-2`} />
              <p className="font-display text-3xl font-bold text-slate-100">{card.value}</p>
              <p className="text-slate-500 text-sm mt-0.5">{card.label}</p>
            </motion.div>
          ))}
        </div>
      )}

      {activeTab === 'questions' && (
        <div className="space-y-3">
          {pending.length === 0 ? (
            <div className="text-center py-12 text-slate-500">
              <CheckCircle className="w-10 h-10 mx-auto mb-3 opacity-30" />
              <p>No pending questions</p>
            </div>
          ) : (
            pending.map((q) => (
              <div key={q.id} className="card p-4 flex items-start gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="badge bg-brand-500/20 text-brand-300">{q.exam_type}</span>
                    <span className="badge bg-slate-700 text-slate-300">{q.subject}</span>
                    <span className="badge bg-slate-700 text-slate-400">{q.topic}</span>
                    {q.is_ai_generated && <span className="badge bg-pink-500/20 text-pink-300">AI</span>}
                  </div>
                  <p className="text-slate-300 text-sm">{q.question_text}</p>
                  {q.source && <p className="text-xs text-slate-600 mt-1 truncate">Source: {q.source}</p>}
                </div>
                <div className="flex gap-2 flex-shrink-0">
                  <button
                    onClick={() => approveQuestion(q.id)}
                    className="p-2 rounded-lg bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30 transition-colors"
                    title="Approve"
                  >
                    <Check className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'users' && (
        <div className="card overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left p-4 text-xs text-slate-400 font-medium">User</th>
                <th className="text-left p-4 text-xs text-slate-400 font-medium">Email</th>
                <th className="text-left p-4 text-xs text-slate-400 font-medium">Target</th>
                <th className="text-left p-4 text-xs text-slate-400 font-medium">Attempts</th>
                <th className="text-left p-4 text-xs text-slate-400 font-medium">Status</th>
                <th className="text-left p-4 text-xs text-slate-400 font-medium">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {users.map((user) => (
                <tr key={user.id} className="hover:bg-slate-800/30 transition-colors">
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 bg-brand-600/30 rounded-full flex items-center justify-center text-xs font-bold text-brand-300">
                        {user.username?.[0]?.toUpperCase()}
                      </div>
                      <div>
                        <p className="text-sm text-slate-200">{user.username}</p>
                        {user.is_admin && <p className="text-xs text-orange-400">Admin</p>}
                      </div>
                    </div>
                  </td>
                  <td className="p-4 text-sm text-slate-400">{user.email}</td>
                  <td className="p-4"><span className="badge bg-slate-700 text-slate-300">{user.target_exam}</span></td>
                  <td className="p-4 text-sm text-slate-400">{user.total_questions_attempted}</td>
                  <td className="p-4">
                    <span className={`badge ${user.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400'}`}>
                      {user.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="p-4">
                    <button
                      onClick={() => toggleUser(user.id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-700 transition-colors"
                    >
                      {user.is_active ? <UserX className="w-4 h-4" /> : <UserCheck className="w-4 h-4" />}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'generate' && (
        <div className="max-w-lg">
          <div className="card p-6">
            <h3 className="font-semibold text-slate-200 mb-1 flex items-center gap-2">
              <Bot className="w-4 h-4 text-pink-400" />
              AI Question Generator
            </h3>
            <p className="text-slate-500 text-xs mb-5">Generate new questions using Claude AI. They'll need approval before going live.</p>

            <div className="space-y-4">
              {[
                { label: 'Exam Type', key: 'exam_type', type: 'select', options: ['NEET', 'GATE'] },
                { label: 'Subject', key: 'subject', type: 'text', placeholder: 'e.g. Physics' },
                { label: 'Topic', key: 'topic', type: 'text', placeholder: 'e.g. Thermodynamics' },
                { label: 'Question Type', key: 'question_type', type: 'select', options: ['MCQ', 'MSQ', 'NAT'] },
                { label: 'Count', key: 'count', type: 'number', min: 1, max: 20 },
              ].map((field) => (
                <div key={field.key}>
                  <label className="label">{field.label}</label>
                  {field.type === 'select' ? (
                    <select
                      className="input"
                      value={(genForm as any)[field.key]}
                      onChange={(e) => setGenForm({ ...genForm, [field.key]: e.target.value })}
                    >
                      {field.options?.map((o) => <option key={o}>{o}</option>)}
                    </select>
                  ) : (
                    <input
                      type={field.type}
                      className="input"
                      placeholder={field.placeholder}
                      min={field.min} max={field.max}
                      value={(genForm as any)[field.key]}
                      onChange={(e) => setGenForm({ ...genForm, [field.key]: field.type === 'number' ? Number(e.target.value) : e.target.value })}
                    />
                  )}
                </div>
              ))}

              <div>
                <label className="label">Difficulty Level: {genForm.difficulty_level}</label>
                <input
                  type="range" min={1} max={5}
                  value={genForm.difficulty_level}
                  onChange={(e) => setGenForm({ ...genForm, difficulty_level: Number(e.target.value) })}
                  className="w-full accent-brand-500"
                />
                <div className="flex justify-between text-xs text-slate-500">
                  <span>Very Easy</span><span>Moderate</span><span>Hard</span>
                </div>
              </div>

              <button
                onClick={generateQuestions}
                disabled={generating}
                className="btn-primary w-full flex items-center justify-center gap-2"
              >
                {generating ? (
                  <><div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />Generating...</>
                ) : (
                  <><Plus className="w-4 h-4" />Generate {genForm.count} Questions</>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
