'use client'
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { analyticsAPI } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { getDifficultyLabel, formatTime } from '@/lib/utils'
import Link from 'next/link'
import {
  Trophy, Target, TrendingUp, BookOpen, Clock, Flame,
  ArrowRight, AlertTriangle, Brain, Zap
} from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, BarChart, Bar, Cell
} from 'recharts'

export default function DashboardPage() {
  const { user } = useAuthStore()
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    analyticsAPI.getDashboard()
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const cards = [
    {
      label: 'Total Exams', value: data?.overall?.total_exams ?? 0,
      icon: Trophy, color: 'text-yellow-400', bg: 'bg-yellow-400/10',
    },
    {
      label: 'Questions Done', value: data?.overall?.total_questions ?? 0,
      icon: BookOpen, color: 'text-brand-400', bg: 'bg-brand-400/10',
    },
    {
      label: 'Overall Accuracy', value: `${data?.overall?.overall_accuracy ?? 0}%`,
      icon: Target, color: 'text-emerald-400', bg: 'bg-emerald-400/10',
    },
    {
      label: 'Difficulty Level', value: getDifficultyLabel(data?.overall?.difficulty_level ?? 1),
      icon: Brain, color: 'text-purple-400', bg: 'bg-purple-400/10',
    },
  ]

  const DIFFICULTY_COLORS = ['#10d07a', '#34d399', '#fbbf24', '#fb923c', '#f87171']

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
        <h1 className="font-display text-3xl font-bold text-slate-100">
          Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 17 ? 'afternoon' : 'evening'},{' '}
          <span className="text-gradient">{user?.full_name?.split(' ')[0] || user?.username}</span> 👋
        </h1>
        <p className="text-slate-400 mt-1">
          Target: <span className="text-slate-300 font-medium">{user?.target_exam}</span> · Keep pushing!
        </p>
      </motion.div>

      {/* Quick Action */}
      <motion.div
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
        className="mb-6"
      >
        <Link href="/exam">
          <div className="relative overflow-hidden bg-gradient-to-r from-brand-700 to-purple-700 rounded-2xl p-6 flex items-center justify-between cursor-pointer hover:from-brand-600 hover:to-purple-600 transition-all glow-brand group">
            <div className="absolute inset-0 bg-dot-pattern opacity-20" />
            <div className="relative">
              <p className="text-brand-200 text-sm font-medium mb-1">Ready to practice?</p>
              <h2 className="text-white text-xl font-bold font-display">Start a Mock {user?.target_exam} Exam</h2>
              <p className="text-brand-300 text-sm mt-1">Adaptive difficulty · Real exam pattern</p>
            </div>
            <div className="relative flex items-center gap-3">
              <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center group-hover:scale-110 transition-transform">
                <Zap className="w-6 h-6 text-white" />
              </div>
              <ArrowRight className="w-5 h-5 text-white/70 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </Link>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {cards.map((card, i) => (
          <motion.div
            key={card.label}
            initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 + i * 0.05 }}
            className="card p-5"
          >
            <div className={`w-9 h-9 ${card.bg} rounded-xl flex items-center justify-center mb-3`}>
              <card.icon className={`w-4 h-4 ${card.color}`} />
            </div>
            <p className="text-2xl font-bold text-slate-100 font-display">{loading ? '—' : card.value}</p>
            <p className="text-slate-500 text-xs mt-0.5">{card.label}</p>
          </motion.div>
        ))}
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Score Trend */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
          className="card p-5 lg:col-span-2"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-brand-400" /> Score Trend
          </h3>
          {data?.score_trend?.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={data.score_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 11 }} />
                <YAxis tick={{ fill: '#64748b', fontSize: 11 }} domain={[0, 100]} unit="%" />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                  labelStyle={{ color: '#94a3b8' }}
                />
                <Line type="monotone" dataKey="percentage" stroke="#6270f3" strokeWidth={2}
                  dot={{ fill: '#6270f3', r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[200px] flex items-center justify-center text-slate-500">
              Complete exams to see your trend
            </div>
          )}
        </motion.div>

        {/* Weak Topics */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}
          className="card p-5"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-orange-400" /> Weak Areas
          </h3>
          {data?.weak_topics?.length > 0 ? (
            <div className="space-y-3">
              {data.weak_topics.map((t: any, i: number) => (
                <div key={i}>
                  <div className="flex items-center justify-between mb-1">
                    <div>
                      <p className="text-xs font-medium text-slate-300">{t.topic}</p>
                      <p className="text-xs text-slate-500">{t.subject}</p>
                    </div>
                    <span className="text-xs font-bold text-red-400">{t.accuracy}%</span>
                  </div>
                  <div className="h-1.5 bg-slate-700 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-red-500 to-orange-400 rounded-full transition-all"
                      style={{ width: `${t.accuracy}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-slate-500 text-sm text-center pt-4">No data yet. Take an exam!</p>
          )}
        </motion.div>

        {/* Difficulty Chart */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}
          className="card p-5 lg:col-span-2"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <Flame className="w-4 h-4 text-orange-400" /> Performance by Difficulty
          </h3>
          {data?.difficulty_chart?.length > 0 ? (
            <ResponsiveContainer width="100%" height={180}>
              <BarChart data={data.difficulty_chart}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 10 }} />
                <YAxis tick={{ fill: '#64748b', fontSize: 11 }} unit="%" domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                />
                <Bar dataKey="accuracy" radius={[4, 4, 0, 0]}>
                  {data.difficulty_chart.map((_: any, idx: number) => (
                    <Cell key={idx} fill={DIFFICULTY_COLORS[idx]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[180px] flex items-center justify-center text-slate-500">No data yet</div>
          )}
        </motion.div>

        {/* Predicted Score */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.45 }}
          className="card p-5"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <Target className="w-4 h-4 text-emerald-400" /> Predicted Score
          </h3>
          {data?.prediction ? (
            <div className="space-y-4">
              <div className="text-center py-3">
                <p className="font-display text-4xl font-bold text-gradient">{data.prediction.predicted_score}</p>
                <p className="text-slate-500 text-sm">out of {data.prediction.max_score}</p>
              </div>
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Percentile</span>
                  <span className="text-emerald-400 font-semibold">{data.prediction.percentile}%</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Accuracy</span>
                  <span className="text-brand-400 font-semibold">{data.prediction.accuracy_percent}%</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">Difficulty Level</span>
                  <span className="text-purple-400 font-semibold">
                    {getDifficultyLabel(data.prediction.difficulty_level)}
                  </span>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-slate-500 text-sm text-center pt-4">Take exams to get prediction</p>
          )}
        </motion.div>
      </div>
    </div>
  )
}
