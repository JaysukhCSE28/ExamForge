'use client'
import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import { examAPI } from '@/lib/api'
import { useExamStore, useAuthStore } from '@/lib/store'
import { BookOpen, FlaskConical, Zap, Clock, HelpCircle, AlertCircle } from 'lucide-react'

const EXAM_INFO = {
  NEET: {
    icon: FlaskConical,
    color: 'brand',
    questions: 180,
    duration: '3h 20min',
    marking: '+4 / -1',
    sections: ['Physics (45)', 'Chemistry (45)', 'Biology (90)'],
    description: 'National Eligibility cum Entrance Test for medical colleges',
  },
  GATE: {
    icon: BookOpen,
    color: 'purple',
    questions: 65,
    duration: '3h',
    marking: '+1/+2 / -0.33/-0.67',
    sections: ['General Aptitude (10)', 'Core Subject (55)'],
    description: 'Graduate Aptitude Test in Engineering',
  },
}

export default function ExamStartPage() {
  const router = useRouter()
  const { user } = useAuthStore()
  const { setSession, setQuestions, setTime } = useExamStore()
  const [selected, setSelected] = useState<'NEET' | 'GATE'>((user?.target_exam as any) || 'NEET')
  const [loading, setLoading] = useState(false)

  const startExam = async () => {
    setLoading(true)
    try {
      const sessionRes = await examAPI.start(selected)
      const session = sessionRes.data
      const questionsRes = await examAPI.getQuestions(session.id)

      setSession(session.id, selected)
      setQuestions(questionsRes.data)
      setTime(session.duration_seconds)

      router.push(`/exam/${session.id}`)
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to start exam')
      setLoading(false)
    }
  }

  const info = EXAM_INFO[selected]

  return (
    <div className="min-h-screen bg-slate-950 bg-dots flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-gradient-radial from-brand-950/20 via-transparent to-transparent" />

      <div className="relative w-full max-w-2xl">
        <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="font-display text-4xl font-bold text-center mb-2 text-gradient">
            Start Mock Exam
          </h1>
          <p className="text-slate-400 text-center mb-8">Choose your exam pattern</p>

          {/* Exam selector */}
          <div className="grid grid-cols-2 gap-4 mb-6">
            {(['NEET', 'GATE'] as const).map((type) => {
              const t = EXAM_INFO[type]
              const active = selected === type
              return (
                <button
                  key={type}
                  onClick={() => setSelected(type)}
                  className={`card p-5 text-left transition-all duration-200 ${
                    active ? 'border-brand-500 bg-brand-600/10 glow-brand' : 'hover:border-slate-600'
                  }`}
                >
                  <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-3 ${
                    active ? 'bg-brand-600/30' : 'bg-slate-700'
                  }`}>
                    <t.icon className={`w-5 h-5 ${active ? 'text-brand-400' : 'text-slate-400'}`} />
                  </div>
                  <h3 className="font-bold text-slate-100 mb-0.5">{type}</h3>
                  <p className="text-slate-500 text-xs">{t.description}</p>
                </button>
              )
            })}
          </div>

          {/* Exam details */}
          <motion.div key={selected} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="card p-6 mb-6">
            <h2 className="font-semibold text-slate-200 mb-4">{selected} Pattern</h2>
            <div className="grid grid-cols-3 gap-4 mb-4">
              {[
                { icon: HelpCircle, label: 'Questions', value: info.questions },
                { icon: Clock, label: 'Duration', value: info.duration },
                { icon: Zap, label: 'Marking', value: info.marking },
              ].map((item) => (
                <div key={item.label} className="bg-slate-800/50 rounded-xl p-3 text-center">
                  <item.icon className="w-4 h-4 text-brand-400 mx-auto mb-1" />
                  <p className="text-slate-100 font-bold text-sm">{item.value}</p>
                  <p className="text-slate-500 text-xs">{item.label}</p>
                </div>
              ))}
            </div>
            <div>
              <p className="text-xs text-slate-400 mb-2">Sections:</p>
              <div className="flex flex-wrap gap-2">
                {info.sections.map((s) => (
                  <span key={s} className="badge bg-slate-700 text-slate-300">{s}</span>
                ))}
              </div>
            </div>
          </motion.div>

          {/* Warnings */}
          <div className="bg-orange-500/10 border border-orange-500/30 rounded-xl p-4 mb-6 flex gap-3">
            <AlertCircle className="w-4 h-4 text-orange-400 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-orange-300 space-y-1">
              <p className="font-medium">Before you begin:</p>
              <ul className="space-y-0.5 text-orange-300/80">
                <li>• Do not switch tabs — violations are tracked</li>
                <li>• Exam will auto-submit when time runs out</li>
                <li>• Use fullscreen for best experience</li>
              </ul>
            </div>
          </div>

          <button
            onClick={startExam}
            disabled={loading}
            className="btn-primary w-full text-base py-3.5 flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Generating Exam...
              </>
            ) : (
              <>
                <Zap className="w-4 h-4" />
                Start {selected} Exam →
              </>
            )}
          </button>
        </motion.div>
      </div>
    </div>
  )
}
