import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import Cookies from 'js-cookie'

interface User {
  id: number
  email: string
  username: string
  full_name?: string
  is_admin: boolean
  target_exam: string
  current_difficulty_level: number
  overall_accuracy: number
  total_questions_attempted: number
}

interface AuthStore {
  user: User | null
  token: string | null
  setAuth: (user: User, token: string) => void
  clearAuth: () => void
  updateUser: (user: Partial<User>) => void
}

export const useAuthStore = create<AuthStore>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      setAuth: (user, token) => {
        Cookies.set('access_token', token, { expires: 1 }) // 1 day
        set({ user, token })
      },
      clearAuth: () => {
        Cookies.remove('access_token')
        set({ user: null, token: null })
      },
      updateUser: (updates) =>
        set((state) => ({ user: state.user ? { ...state.user, ...updates } : null })),
    }),
    { name: 'examforge-auth', partialize: (s) => ({ user: s.user, token: s.token }) }
  )
)

// Exam session store (in-memory, not persisted)
interface ExamStore {
  sessionId: number | null
  examType: string | null
  questions: any[]
  answers: Record<number, string>
  flagged: Set<number>
  timeRemaining: number
  currentIndex: number
  isSubmitted: boolean
  setSession: (id: number, type: string) => void
  setQuestions: (qs: any[]) => void
  saveAnswer: (questionId: number, answer: string) => void
  toggleFlag: (questionId: number) => void
  setTime: (t: number) => void
  setCurrentIndex: (i: number) => void
  setSubmitted: () => void
  reset: () => void
}

export const useExamStore = create<ExamStore>((set) => ({
  sessionId: null,
  examType: null,
  questions: [],
  answers: {},
  flagged: new Set(),
  timeRemaining: 0,
  currentIndex: 0,
  isSubmitted: false,
  setSession: (id, type) => set({ sessionId: id, examType: type }),
  setQuestions: (qs) => set({ questions: qs }),
  saveAnswer: (qId, ans) => set((s) => ({ answers: { ...s.answers, [qId]: ans } })),
  toggleFlag: (qId) =>
    set((s) => {
      const f = new Set(s.flagged)
      f.has(qId) ? f.delete(qId) : f.add(qId)
      return { flagged: f }
    }),
  setTime: (t) => set({ timeRemaining: t }),
  setCurrentIndex: (i) => set({ currentIndex: i }),
  setSubmitted: () => set({ isSubmitted: true }),
  reset: () =>
    set({
      sessionId: null, examType: null, questions: [], answers: {},
      flagged: new Set(), timeRemaining: 0, currentIndex: 0, isSubmitted: false,
    }),
}))
