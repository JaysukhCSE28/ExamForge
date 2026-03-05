'use client'
import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { Trophy, Target, XCircle, Circle, TrendingUp, Home, RotateCcw, Brain } from 'lucide-react'
import { examAPI, aiAPI } from '@/lib/api'
import { useExamStore } from '@/lib/store'
import { cn } from '@/lib/utils'
import ReactMarkdown from 'react-markdown'
import { RadialBarChart, RadialBar, ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts'

export default function ResultsPage() {
  const params = useParams()
  const router = useRouter()
  const sessionId = Number(params.sessionId)
  const { reset } = useExamStore()

  const [result, setResult] = useState<any>(null)
  const [aiAnalysis, setAiAnalysis] = useState<string>('')
  const [loadingAI, setLoadingAI] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Try to get result from session storage or re-fetch
    const stored = sessionStorage.getItem(`result-${sessionId}`)
    if (stored) {
      setResult(JSON.parse(stored))
      setLoading(false)
    } else {
      setLoading(false)
    }
  }, [sessionId])

  const getAIAnalysis = async () => {
    setLoadingAI(true)
    try {
      const res = await aiAPI.performanceAnalysis()
      setAiAnalysis(res.data.analysis)
    } catch {
      setAiAnalysis('Could not load AI analysis. Please check your API configuration.')
    } finally {
      setLoadingAI(false)
    }
  }

  // Store result when navigated from submit
  useEffect(() => {
    const handleStorage = (e: any) => {
      if (e.key === `exam-result-${sessionId}`) {
        setResult(JSON.parse(e.newValue))
        setLoading(false)
      }
    }
    window.addEventListener('storage', handleStorage)
    return () => window.removeEventListener('storage', handleStorage)
  }, [sessionId])

  if (loading || !result) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <div className="text-center">
          <div className="w-10 h-10 border-2 border-brand-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-slate-400">Loading results...</p>
          <Link href="/dashboard" className="btn-secondary mt-4 inline-block">Go to Dashboard</Link>
        </div>
      </div>
    )
  }

  const pieData = [
    { name: 'Correct', value: result.correct_count, color: '#10d07a' },
    { name: 'Wrong', value: result.wrong_count, color: '#f87171' },
    { name: 'Unattempted', value: result.unattempted_count, color: '#475569' },
  ]

  const percentage = result.percentage || 0
  const isPassing = percentage >= 50

  return (
    <div className="min-h-screen bg-slate-950 bg-dots py-8 px-4">
      <div className="max-w-4xl mx-auto">
        <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-8">
          <div className={cn(
            'inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4',
            isPassing ? 'bg-emerald-500/20' : 'bg-orange-500/20'
          )}>
            <Trophy className={cn('w-8 h-8', isPassing ? 'text-emerald-400' : 'text-orange-400')} />
          </div>
          <h1 className="font-display text-4xl font-bold text-slate-100 mb-1">
            {isPassing ? 'Great Work!' : 'Keep Practicing!'}
          </h1>
          <p className="text-slate-400">{result.exam_type} Mock Test Results</p>
        </motion.div>

        {/* Score Hero */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.1 }}
          className="card p-8 text-center mb-6"
        >
          <div className="flex items-center justify-center gap-2 mb-1">
            <span className="font-display text-6xl font-bold text-gradient">{result.score}</span>
            <span className="text-slate-500 text-2xl font-display">/ {result.max_score}</span>
          </div>
          <p className="text-slate-400 mb-4">{percentage.toFixed(1)}% Score</p>
          <div className="h-3 bg-slate-700 rounded-full max-w-xs mx-auto overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.min(100, percentage)}%` }}
              transition={{ duration: 1.5, ease: 'easeOut', delay: 0.3 }}
              className={cn('h-full rounded-full', isPassing ? 'bg-gradient-to-r from-emerald-500 to-green-400' : 'bg-gradient-to-r from-orange-500 to-red-400')}
            />
          </div>
        </motion.div>

        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          {[
            { label: 'Correct', value: result.correct_count, color: 'text-emerald-400', bg: 'bg-emerald-400/10', icon: Target },
            { label: 'Wrong', value: result.wrong_count, color: 'text-red-400', bg: 'bg-red-400/10', icon: XCircle },
            { label: 'Unattempted', value: result.unattempted_count, color: 'text-slate-400', bg: 'bg-slate-400/10', icon: Circle },
            { label: 'Negative Marks', value: `-${result.negative_marks_total}`, color: 'text-orange-400', bg: 'bg-orange-400/10', icon: TrendingUp },
          ].map((item, i) => (
            <motion.div
              key={item.label}
              initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 + i * 0.05 }}
              className="card p-4 text-center"
            >
              <div className={`w-8 h-8 ${item.bg} rounded-xl flex items-center justify-center mx-auto mb-2`}>
                <item.icon className={`w-4 h-4 ${item.color}`} />
              </div>
              <p className={`text-2xl font-bold font-display ${item.color}`}>{item.value}</p>
              <p className="text-slate-500 text-xs mt-0.5">{item.label}</p>
            </motion.div>
          ))}
        </div>

        <div className="grid md:grid-cols-2 gap-6 mb-6">
          {/* Pie Chart */}
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }}
            className="card p-5"
          >
            <h3 className="font-semibold text-slate-200 mb-4">Answer Distribution</h3>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={55} outerRadius={80} dataKey="value">
                  {pieData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                </Pie>
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }} />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex justify-center gap-4 mt-2">
              {pieData.map((item) => (
                <div key={item.name} className="flex items-center gap-1.5 text-xs">
                  <div className="w-2.5 h-2.5 rounded-full" style={{ background: item.color }} />
                  <span className="text-slate-400">{item.name}</span>
                </div>
              ))}
            </div>
          </motion.div>

          {/* Section Analysis */}
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.45 }}
            className="card p-5"
          >
            <h3 className="font-semibold text-slate-200 mb-4">Section-wise Analysis</h3>
            {result.section_analysis && Object.entries(result.section_analysis).map(([section, data]: any) => {
              const total = (data.correct || 0) + (data.wrong || 0) + (data.unattempted || 0)
              const acc = total > 0 ? ((data.correct || 0) / total * 100) : 0
              return (
                <div key={section} className="mb-3">
                  <div className="flex justify-between items-center mb-1">
                    <span className="text-sm text-slate-300">{section}</span>
                    <span className={cn('text-sm font-bold', data.score >= 0 ? 'text-emerald-400' : 'text-red-400')}>
                      {data.score >= 0 ? '+' : ''}{data.score}
                    </span>
                  </div>
                  <div className="flex gap-1 text-xs text-slate-500">
                    <span className="text-emerald-400">✓{data.correct || 0}</span>
                    <span className="text-red-400">✗{data.wrong || 0}</span>
                    <span>○{data.unattempted || 0}</span>
                    <span className="ml-auto">{acc.toFixed(0)}% acc</span>
                  </div>
                  <div className="h-1.5 bg-slate-700 rounded-full mt-1 overflow-hidden">
                    <div className="h-full bg-brand-500 rounded-full" style={{ width: `${acc}%` }} />
                  </div>
                </div>
              )
            })}
          </motion.div>
        </div>

        {/* AI Analysis */}
        <motion.div
          initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.5 }}
          className="card p-5 mb-6"
        >
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-slate-200 flex items-center gap-2">
              <Brain className="w-4 h-4 text-purple-400" />
              AI Performance Analysis
            </h3>
            {!aiAnalysis && (
              <button onClick={getAIAnalysis} disabled={loadingAI} className="btn-secondary py-1.5 px-3 text-xs flex items-center gap-1.5">
                {loadingAI ? <div className="w-3 h-3 border-2 border-slate-400/30 border-t-slate-400 rounded-full animate-spin" /> : '✨ Get AI Analysis'}
              </button>
            )}
          </div>
          {aiAnalysis ? (
            <div className="prose prose-sm prose-invert max-w-none">
              <ReactMarkdown>{aiAnalysis}</ReactMarkdown>
            </div>
          ) : (
            <p className="text-slate-500 text-sm">Click above to get personalized AI-powered feedback on your performance.</p>
          )}
        </motion.div>

        {/* Actions */}
        <div className="flex items-center gap-4">
          <Link href="/dashboard" className="btn-secondary flex items-center gap-2" onClick={reset}>
            <Home className="w-4 h-4" />
            Dashboard
          </Link>
          <Link href="/exam" className="btn-primary flex items-center gap-2 ml-auto" onClick={reset}>
            <RotateCcw className="w-4 h-4" />
            Practice Again
          </Link>
        </div>
      </div>
    </div>
  )
}
