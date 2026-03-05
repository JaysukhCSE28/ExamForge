'use client'
import { useEffect, useRef, useState, useCallback } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import toast from 'react-hot-toast'
import { examAPI } from '@/lib/api'
import { useExamStore } from '@/lib/store'
import { formatTime, cn } from '@/lib/utils'
import {
  Flag, ChevronLeft, ChevronRight, Maximize2, Minimize2,
  AlertTriangle, Send, BookOpen, CheckCircle2, Circle,
  Bookmark, BookmarkCheck, LayoutGrid
} from 'lucide-react'

type QuestionStatus = 'unattempted' | 'answered' | 'flagged' | 'answered_flagged'

export default function ExamPage() {
  const params = useParams()
  const sessionId = Number(params.sessionId)
  const router = useRouter()

  const {
    questions, answers, flagged, timeRemaining,
    currentIndex, setCurrentIndex, saveAnswer, toggleFlag,
    setTime, setSubmitted, reset
  } = useExamStore()

  const [isFullscreen, setIsFullscreen] = useState(false)
  const [showPalette, setShowPalette] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [showSubmitConfirm, setShowSubmitConfirm] = useState(false)
  const [violations, setViolations] = useState(0)
  const [answerStartTime, setAnswerStartTime] = useState(Date.now())
  const timerRef = useRef<NodeJS.Timeout>()
  const questionTimeRef = useRef<Record<number, number>>({})

  const currentQ = questions[currentIndex]

  // Timer
  useEffect(() => {
    timerRef.current = setInterval(() => {
      setTime((prev: number) => {
        if (prev <= 1) {
          clearInterval(timerRef.current)
          handleAutoSubmit()
          return 0
        }
        return prev - 1
      })
    }, 1000)
    return () => clearInterval(timerRef.current)
  }, [])

  // Tab visibility detection
  useEffect(() => {
    const handleVisibility = () => {
      if (document.hidden) {
        setViolations((v) => v + 1)
        examAPI.reportViolation(sessionId, 'tab_switch').catch(() => {})
        toast('⚠️ Tab switch detected!', { icon: '🚨', style: { background: '#991b1b', color: '#fff' } })
      }
    }
    document.addEventListener('visibilitychange', handleVisibility)
    return () => document.removeEventListener('visibilitychange', handleVisibility)
  }, [sessionId])

  // Fullscreen change
  useEffect(() => {
    const handleFS = () => {
      if (!document.fullscreenElement) {
        setIsFullscreen(false)
        examAPI.reportViolation(sessionId, 'fullscreen_exit').catch(() => {})
      }
    }
    document.addEventListener('fullscreenchange', handleFS)
    return () => document.removeEventListener('fullscreenchange', handleFS)
  }, [sessionId])

  const toggleFullscreen = async () => {
    if (!document.fullscreenElement) {
      await document.documentElement.requestFullscreen()
      setIsFullscreen(true)
    } else {
      await document.exitFullscreen()
      setIsFullscreen(false)
    }
  }

  const handleAnswer = async (option: string) => {
    if (!currentQ) return
    const timeSpent = Math.floor((Date.now() - answerStartTime) / 1000)
    saveAnswer(currentQ.id, option)
    await examAPI.saveAnswer(sessionId, {
      question_id: currentQ.id,
      answer: option,
      time_spent_seconds: timeSpent,
    }).catch(() => {})
  }

  const handleNav = (dir: number) => {
    setAnswerStartTime(Date.now())
    setCurrentIndex(Math.max(0, Math.min(questions.length - 1, currentIndex + dir)))
  }

  const handleAutoSubmit = async () => {
    toast('⏰ Time up! Auto-submitting...', { duration: 3000 })
    await doSubmit()
  }

  const doSubmit = async () => {
    setSubmitting(true)
    try {
      const res = await examAPI.submit(sessionId, timeRemaining)
      setSubmitted()
      router.push(`/exam/${sessionId}/results`)
    } catch (err) {
      toast.error('Submission failed. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const getStatus = (qId: number): QuestionStatus => {
    const ans = answers[qId]
    const flag = flagged.has(qId)
    if (ans && flag) return 'answered_flagged'
    if (ans) return 'answered'
    if (flag) return 'flagged'
    return 'unattempted'
  }

  const statusCounts = questions.reduce((acc, q) => {
    const s = getStatus(q.id)
    acc[s] = (acc[s] || 0) + 1
    return acc
  }, {} as Record<string, number>)

  const timeColor = timeRemaining < 300 ? 'text-red-400' : timeRemaining < 600 ? 'text-orange-400' : 'text-emerald-400'

  if (!currentQ) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <div className="text-center">
          <div className="w-10 h-10 border-2 border-brand-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-slate-400">Loading exam...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col">
      {/* Top Bar */}
      <header className="bg-slate-900 border-b border-slate-800 px-4 py-2.5 flex items-center gap-4">
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-brand-400" />
          <span className="font-semibold text-slate-200 text-sm">{useExamStore.getState().examType} Mock Test</span>
        </div>

        <div className="flex-1" />

        {/* Violations warning */}
        {violations > 0 && (
          <div className="flex items-center gap-1.5 bg-red-500/20 border border-red-500/30 rounded-lg px-2.5 py-1">
            <AlertTriangle className="w-3.5 h-3.5 text-red-400" />
            <span className="text-red-400 text-xs font-medium">{violations} violation{violations > 1 ? 's' : ''}</span>
          </div>
        )}

        {/* Timer */}
        <div className={`font-mono text-xl font-bold ${timeColor} bg-slate-800 px-4 py-1.5 rounded-xl border border-slate-700`}>
          {formatTime(timeRemaining)}
        </div>

        {/* Question counter */}
        <span className="text-slate-400 text-sm">{currentIndex + 1} / {questions.length}</span>

        {/* Fullscreen */}
        <button onClick={toggleFullscreen} className="p-2 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800">
          {isFullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
        </button>

        {/* Palette toggle */}
        <button
          onClick={() => setShowPalette(!showPalette)}
          className="p-2 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800"
        >
          <LayoutGrid className="w-4 h-4" />
        </button>

        {/* Submit */}
        <button
          onClick={() => setShowSubmitConfirm(true)}
          className="btn-primary py-1.5 px-4 text-sm flex items-center gap-1.5"
        >
          <Send className="w-3.5 h-3.5" />
          Submit
        </button>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Main Question Area */}
        <div className="flex-1 overflow-auto p-6">
          <AnimatePresence mode="wait">
            <motion.div
              key={currentQ.id}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              transition={{ duration: 0.2 }}
            >
              {/* Question header */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-2.5">
                  <span className="text-slate-400 text-sm font-medium">Q.{currentIndex + 1}</span>
                  <span className="badge bg-slate-700 text-slate-300">{currentQ.subject}</span>
                  <span className="badge bg-slate-700 text-slate-300 text-xs">{currentQ.topic}</span>
                  <span className={`badge text-xs font-semibold ${
                    currentQ.marks === 4 ? 'bg-emerald-400/10 text-emerald-400' : 'bg-blue-400/10 text-blue-400'
                  }`}>
                    +{currentQ.marks}/-{currentQ.negative_marks}
                  </span>
                </div>

                <button
                  onClick={() => { toggleFlag(currentQ.id); examAPI.flagQuestion(sessionId, { question_id: currentQ.id, flagged: !flagged.has(currentQ.id) }).catch(() => {}) }}
                  className={cn(
                    'p-2 rounded-xl transition-all',
                    flagged.has(currentQ.id) ? 'text-orange-400 bg-orange-400/10' : 'text-slate-500 hover:text-orange-400 hover:bg-orange-400/10'
                  )}
                >
                  {flagged.has(currentQ.id) ? <BookmarkCheck className="w-4 h-4" /> : <Bookmark className="w-4 h-4" />}
                </button>
              </div>

              {/* Question text */}
              <div className="card p-6 mb-5">
                <p className="text-slate-100 text-base leading-relaxed font-medium">{currentQ.question_text}</p>
              </div>

              {/* Options */}
              {currentQ.question_type !== 'NAT' && (
                <div className="space-y-3">
                  {(['A', 'B', 'C', 'D'] as const).map((opt) => {
                    const optText = currentQ[`option_${opt.toLowerCase()}`]
                    if (!optText) return null
                    const selected = answers[currentQ.id] === opt
                    return (
                      <motion.button
                        key={opt}
                        onClick={() => handleAnswer(opt)}
                        whileHover={{ scale: 1.005 }}
                        whileTap={{ scale: 0.998 }}
                        className={cn(
                          'w-full text-left p-4 rounded-xl border transition-all duration-150 flex items-start gap-3',
                          selected
                            ? 'border-brand-500 bg-brand-600/20 text-brand-200'
                            : 'border-slate-700 bg-slate-800/50 text-slate-300 hover:border-slate-500 hover:bg-slate-800'
                        )}
                      >
                        <div className={cn(
                          'w-7 h-7 rounded-lg flex items-center justify-center text-sm font-bold flex-shrink-0 mt-0.5',
                          selected ? 'bg-brand-600 text-white' : 'bg-slate-700 text-slate-400'
                        )}>
                          {opt}
                        </div>
                        <span className="flex-1 text-sm leading-relaxed pt-0.5">{optText}</span>
                        {selected && <CheckCircle2 className="w-4 h-4 text-brand-400 flex-shrink-0 mt-0.5" />}
                      </motion.button>
                    )
                  })}
                </div>
              )}

              {/* NAT input */}
              {currentQ.question_type === 'NAT' && (
                <div className="card p-5">
                  <label className="label">Enter your numerical answer:</label>
                  <input
                    type="number"
                    step="any"
                    value={answers[currentQ.id] || ''}
                    onChange={(e) => handleAnswer(e.target.value)}
                    className="input font-mono text-lg"
                    placeholder="Type your answer..."
                  />
                </div>
              )}

              {/* Navigation */}
              <div className="flex items-center justify-between mt-6">
                <button
                  onClick={() => handleNav(-1)}
                  disabled={currentIndex === 0}
                  className="btn-secondary flex items-center gap-2 disabled:opacity-40"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Previous
                </button>

                <button
                  onClick={() => { saveAnswer(currentQ.id, ''); }}
                  className="text-sm text-red-400 hover:text-red-300 transition-colors"
                >
                  Clear Answer
                </button>

                <button
                  onClick={() => handleNav(1)}
                  disabled={currentIndex === questions.length - 1}
                  className="btn-primary flex items-center gap-2 disabled:opacity-40"
                >
                  Next
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Question Palette */}
        <AnimatePresence>
          {showPalette && (
            <motion.aside
              initial={{ width: 0, opacity: 0 }}
              animate={{ width: 280, opacity: 1 }}
              exit={{ width: 0, opacity: 0 }}
              className="bg-slate-900 border-l border-slate-800 overflow-hidden"
            >
              <div className="p-4 w-[280px]">
                <h3 className="font-semibold text-slate-200 text-sm mb-3">Question Palette</h3>

                {/* Legend */}
                <div className="grid grid-cols-2 gap-1.5 mb-4 text-xs">
                  {[
                    { label: 'Answered', color: 'bg-emerald-500' },
                    { label: 'Unattempted', color: 'bg-slate-600' },
                    { label: 'Flagged', color: 'bg-orange-500' },
                    { label: 'Ans + Flag', color: 'bg-purple-500' },
                  ].map((item) => (
                    <div key={item.label} className="flex items-center gap-1.5">
                      <div className={`w-3 h-3 rounded ${item.color}`} />
                      <span className="text-slate-500">{item.label}</span>
                    </div>
                  ))}
                </div>

                {/* Summary */}
                <div className="grid grid-cols-2 gap-2 mb-4 text-xs">
                  <div className="bg-slate-800 rounded-lg p-2 text-center">
                    <p className="text-emerald-400 font-bold text-lg">{statusCounts.answered || 0}</p>
                    <p className="text-slate-500">Answered</p>
                  </div>
                  <div className="bg-slate-800 rounded-lg p-2 text-center">
                    <p className="text-slate-400 font-bold text-lg">{statusCounts.unattempted || 0}</p>
                    <p className="text-slate-500">Unattempted</p>
                  </div>
                </div>

                {/* Grid */}
                <div className="grid grid-cols-6 gap-1.5">
                  {questions.map((q, idx) => {
                    const status = getStatus(q.id)
                    return (
                      <button
                        key={q.id}
                        onClick={() => { setCurrentIndex(idx); setAnswerStartTime(Date.now()) }}
                        className={cn(
                          'w-8 h-8 rounded-lg text-xs font-bold transition-all',
                          idx === currentIndex ? 'ring-2 ring-brand-400 ring-offset-1 ring-offset-slate-900' : '',
                          status === 'answered' ? 'bg-emerald-500 text-white' :
                          status === 'flagged' ? 'bg-orange-500 text-white' :
                          status === 'answered_flagged' ? 'bg-purple-500 text-white' :
                          'bg-slate-700 text-slate-400 hover:bg-slate-600'
                        )}
                      >
                        {idx + 1}
                      </button>
                    )
                  })}
                </div>
              </div>
            </motion.aside>
          )}
        </AnimatePresence>
      </div>

      {/* Submit Confirmation Modal */}
      <AnimatePresence>
        {showSubmitConfirm && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50"
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
              className="card p-6 w-full max-w-sm mx-4"
            >
              <h3 className="font-display text-xl font-bold mb-2">Submit Exam?</h3>
              <div className="space-y-1.5 mb-5 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-400">Answered</span>
                  <span className="text-emerald-400 font-semibold">{Object.keys(answers).filter(k => answers[Number(k)]).length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Unattempted</span>
                  <span className="text-red-400 font-semibold">{questions.length - Object.keys(answers).filter(k => answers[Number(k)]).length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Time Remaining</span>
                  <span className={`font-semibold ${timeColor}`}>{formatTime(timeRemaining)}</span>
                </div>
              </div>
              <div className="flex gap-3">
                <button onClick={() => setShowSubmitConfirm(false)} className="btn-secondary flex-1">
                  Continue
                </button>
                <button onClick={doSubmit} disabled={submitting} className="btn-primary flex-1 flex items-center justify-center gap-2">
                  {submitting ? <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : 'Submit →'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
