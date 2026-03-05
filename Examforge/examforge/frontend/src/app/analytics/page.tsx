'use client'
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { analyticsAPI } from '@/lib/api'
import { getAccuracyColor, getDifficultyLabel } from '@/lib/utils'
import { BarChart2, Target, Brain, TrendingDown } from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  ScatterChart, Scatter, LineChart, Line, Cell
} from 'recharts'

export default function AnalyticsPage() {
  const [data, setData] = useState<any>(null)

  useEffect(() => {
    analyticsAPI.getDashboard().then((r) => setData(r.data)).catch(() => {})
  }, [])

  const topicsBySubject = data?.topic_performance?.reduce((acc: any, t: any) => {
    if (!acc[t.subject]) acc[t.subject] = []
    acc[t.subject].push(t)
    return acc
  }, {}) || {}

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto">
      <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
        <h1 className="font-display text-3xl font-bold text-slate-100 flex items-center gap-3">
          <BarChart2 className="w-7 h-7 text-brand-400" />
          Analytics Dashboard
        </h1>
        <p className="text-slate-400 mt-1">Deep dive into your performance metrics</p>
      </motion.div>

      {/* Prediction Banner */}
      {data?.prediction && (
        <motion.div
          initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.1 }}
          className="card p-5 mb-6 bg-gradient-to-r from-brand-900/40 to-purple-900/40 border-brand-700/50"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-brand-300 text-sm font-medium mb-1">AI Score Prediction</p>
              <div className="flex items-baseline gap-2">
                <span className="font-display text-4xl font-bold text-white">{data.prediction.predicted_score}</span>
                <span className="text-slate-400">/ {data.prediction.max_score}</span>
              </div>
              <p className="text-slate-400 text-xs mt-1">
                Est. Percentile: <span className="text-emerald-400 font-semibold">{data.prediction.percentile}%</span>
              </p>
            </div>
            <div className="text-right">
              <div className="flex items-center gap-2 mb-2">
                <Brain className="w-4 h-4 text-purple-400" />
                <span className="text-slate-400 text-sm">Difficulty Level</span>
              </div>
              <p className="text-xl font-bold text-purple-300">{getDifficultyLabel(data.prediction.difficulty_level)}</p>
            </div>
          </div>
        </motion.div>
      )}

      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        {/* Difficulty Heatmap */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="card p-5"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <Target className="w-4 h-4 text-brand-400" />
            Accuracy by Difficulty
          </h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={data?.difficulty_chart || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 10 }} />
              <YAxis tick={{ fill: '#64748b', fontSize: 11 }} unit="%" domain={[0, 100]} />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }} />
              <Bar dataKey="accuracy" radius={[4, 4, 0, 0]} fill="#6270f3" />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Score Trend */}
        <motion.div
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25 }}
          className="card p-5"
        >
          <h3 className="font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <TrendingDown className="w-4 h-4 text-emerald-400" />
            Score Progression
          </h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={data?.score_trend || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 11 }} />
              <YAxis tick={{ fill: '#64748b', fontSize: 11 }} unit="%" />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }} />
              <Line type="monotone" dataKey="percentage" stroke="#10d07a" strokeWidth={2} dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Topic Breakdown per Subject */}
      {Object.entries(topicsBySubject).map(([subject, topics]: any, si) => (
        <motion.div
          key={subject}
          initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 + si * 0.1 }}
          className="card p-5 mb-4"
        >
          <h3 className="font-semibold text-slate-200 mb-4">{subject} — Topic Accuracy</h3>
          <div className="space-y-2.5">
            {topics.sort((a: any, b: any) => a.accuracy - b.accuracy).map((t: any) => (
              <div key={t.topic}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm text-slate-300">{t.topic}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-500">{t.total_attempted} attempted</span>
                    <span className={`text-sm font-bold ${getAccuracyColor(t.accuracy)}`}>{t.accuracy}%</span>
                  </div>
                </div>
                <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ${
                      t.accuracy >= 75 ? 'bg-emerald-500' : t.accuracy >= 50 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${t.accuracy}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      ))}

      {!data && (
        <div className="text-center py-16 text-slate-500">
          <BarChart2 className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p>Complete exams to see your analytics</p>
        </div>
      )}
    </div>
  )
}
