import { create } from "zustand";

export interface ExamQuestion {
  id: number;
  question_text: string;
  question_image?: string;
  option_a?: string;
  option_b?: string;
  option_c?: string;
  option_d?: string;
  subject: string;
  topic: string;
  difficulty: number;
  marks: number;
  negative_marks: number;
  question_type: "MCQ" | "MSQ" | "NAT";
}

export interface QuestionState {
  answer: string | null;    // User's selected answer
  isReview: boolean;        // Marked for review
  timeSpent: number;        // Seconds spent on this question
  visitedAt?: number;       // Timestamp when first visited
}

interface ExamState {
  sessionId: number | null;
  examType: "NEET" | "GATE" | null;
  questions: ExamQuestion[];
  questionStates: Record<number, QuestionState>; // keyed by question index
  currentIndex: number;
  timeRemaining: number;    // Seconds
  totalDuration: number;    // Seconds
  isSubmitted: boolean;
  tabSwitches: number;
  isFullscreen: boolean;
  startTime: number | null;

  // Actions
  initExam: (sessionId: number, examType: string, questions: ExamQuestion[], durationMinutes: number) => void;
  setCurrentIndex: (index: number) => void;
  setAnswer: (questionIndex: number, answer: string | null) => void;
  toggleReview: (questionIndex: number) => void;
  decrementTimer: () => void;
  incrementTabSwitch: () => void;
  setFullscreen: (val: boolean) => void;
  submitExam: () => void;
  resetExam: () => void;
  updateTimeSpent: (questionIndex: number, seconds: number) => void;
}

export const useExamStore = create<ExamState>((set, get) => ({
  sessionId: null,
  examType: null,
  questions: [],
  questionStates: {},
  currentIndex: 0,
  timeRemaining: 0,
  totalDuration: 0,
  isSubmitted: false,
  tabSwitches: 0,
  isFullscreen: false,
  startTime: null,

  initExam: (sessionId, examType, questions, durationMinutes) => {
    const totalSeconds = durationMinutes * 60;
    const initialStates: Record<number, QuestionState> = {};
    questions.forEach((_, i) => {
      initialStates[i] = { answer: null, isReview: false, timeSpent: 0 };
    });
    set({
      sessionId,
      examType: examType as "NEET" | "GATE",
      questions,
      questionStates: initialStates,
      currentIndex: 0,
      timeRemaining: totalSeconds,
      totalDuration: totalSeconds,
      isSubmitted: false,
      tabSwitches: 0,
      startTime: Date.now(),
    });
  },

  setCurrentIndex: (index) => {
    const state = get();
    // Record visit time
    set((s) => ({
      currentIndex: index,
      questionStates: {
        ...s.questionStates,
        [index]: {
          ...s.questionStates[index],
          visitedAt: Date.now(),
        },
      },
    }));
  },

  setAnswer: (questionIndex, answer) =>
    set((s) => ({
      questionStates: {
        ...s.questionStates,
        [questionIndex]: {
          ...s.questionStates[questionIndex],
          answer,
          isReview: answer === null ? s.questionStates[questionIndex]?.isReview : false,
        },
      },
    })),

  toggleReview: (questionIndex) =>
    set((s) => ({
      questionStates: {
        ...s.questionStates,
        [questionIndex]: {
          ...s.questionStates[questionIndex],
          isReview: !s.questionStates[questionIndex]?.isReview,
        },
      },
    })),

  decrementTimer: () =>
    set((s) => ({ timeRemaining: Math.max(0, s.timeRemaining - 1) })),

  incrementTabSwitch: () =>
    set((s) => ({ tabSwitches: s.tabSwitches + 1 })),

  setFullscreen: (val) => set({ isFullscreen: val }),

  submitExam: () => set({ isSubmitted: true }),

  updateTimeSpent: (questionIndex, seconds) =>
    set((s) => ({
      questionStates: {
        ...s.questionStates,
        [questionIndex]: {
          ...s.questionStates[questionIndex],
          timeSpent: (s.questionStates[questionIndex]?.timeSpent || 0) + seconds,
        },
      },
    })),

  resetExam: () =>
    set({
      sessionId: null,
      examType: null,
      questions: [],
      questionStates: {},
      currentIndex: 0,
      timeRemaining: 0,
      isSubmitted: false,
      tabSwitches: 0,
      isFullscreen: false,
      startTime: null,
    }),
}));
