"use client";
import { useEffect, useRef, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  ChevronLeft, ChevronRight, Flag, Maximize2, Minimize2,
  AlertTriangle, Send, Clock, Menu, X, Bookmark
} from "lucide-react";
import toast from "react-hot-toast";
import { examApi } from "@/lib/api";
import { useExamStore } from "@/store/examStore";
import QuestionPalette from "@/components/exam/QuestionPalette";
import Timer from "@/components/exam/Timer";
import SubmitModal from "@/components/exam/SubmitModal";
import TabSwitchWarning from "@/components/exam/TabSwitchWarning";

export default function ExamPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const {
    sessionId, questions, questionStates, currentIndex,
    timeRemaining, isSubmitted, tabSwitches,
    setCurrentIndex, setAnswer, toggleReview, decrementTimer,
    incrementTabSwitch, submitExam, isFullscreen, setFullscreen,
  } = useExamStore();

  const [showPalette, setShowPalette] = useState(false);
  const [showSubmitModal, setShowSubmitModal] = useState(false);
  const [showTabWarning, setShowTabWarning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const questionStartTime = useRef(Date.now());

  const currentQuestion = questions[currentIndex];
  const currentState = questionStates[currentIndex];

  // ─── Timer ────────────────────────────────────────────────────────────────
  useEffect(() => {
    if (isSubmitted) return;
    timerRef.current = setInterval(decrementTimer, 1000);
    return () => { if (timerRef.current) clearInterval(timerRef.current); };
  }, [isSubmitted]);

  // Auto submit when timer reaches 0
  useEffect(() => {
    if (timeRemaining === 0 && !isSubmitted) {
      toast("⏰ Time's up! Submitting exam...", { duration: 3000 });
      handleSubmit();
    }
  }, [timeRemaining]);

  // ─── Tab Switch Detection ─────────────────────────────────────────────────
  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.hidden && !isSubmitted) {
        incrementTabSwitch();
        setShowTabWarning(true);
      }
    };
    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => document.removeEventListener("visibilitychange", handleVisibilityChange);
  }, [isSubmitted]);

  // ─── Fullscreen ───────────────────────────────────────────────────────────
  const toggleFullscreen = useCallback(async () => {
    if (!document.fullscreenElement) {
      await containerRef.current?.requestFullscreen();
      setFullscreen(true);
    } else {
      await document.exitFullscreen();
      setFullscreen(false);
    }
  }, []);

  useEffect(() => {
    const handler = () => setFullscreen(!!document.fullscreenElement);
    document.addEventListener("fullscreenchange", handler);
    return () => document.removeEventListener("fullscreenchange", handler);
  }, []);

  // ─── Navigation ───────────────────────────────────────────────────────────
  const goTo = (index: number) => {
    if (index >= 0 && index < questions.length) {
      setCurrentIndex(index);
      questionStartTime.current = Date.now();
    }
  };

  const handleAnswerSelect = (option: string) => {
    const current = currentState?.answer;
    if (current === option) {
      setAnswer(currentIndex, null); // Deselect
    } else {
      setAnswer(currentIndex, option);
    }
  };

  // ─── Submit ───────────────────────────────────────────────────────────────
  const handleSubmit = async () => {
    if (submitting) return;
    setSubmitting(true);
    if (timerRef.current) clearInterval(timerRef.current);

    const answers = questions.map((q, i) => ({
      question_id: q.id,
      given_answer: questionStates[i]?.answer || null,
      time_spent_seconds: questionStates[i]?.timeSpent || 0,
      is_marked_review: questionStates[i]?.isReview || false,
    }));

    try {
      const res = await examApi.submitExam({
        session_id: sessionId,
        answers,
        time_spent_seconds: useExamStore.getState().totalDuration - timeRemaining,
        tab_switches: tabSwitches,
      });
      submitExam();
      router.push(`/exam/result/${sessionId}`);
    } catch {
      toast.error("Failed to submit. Please try again.");
      setSubmitting(false);
    }
  };

  if (!currentQuestion || !sessionId) {
    return (
      <div className="min-h-screen bg-surface-900 flex items-center justify-center">
        <div className="text-center">
          <p className="text-white/50">No active exam session.</p>
          <button onClick={() => router.push("/exam/start")} className="btn-primary mt-4">
            Start New Exam
          </button>
        </div>
      </div>
    );
  }

  const attempted = Object.values(questionStates).filter(s => s.answer !== null).length;
  const reviewed = Object.values(questionStates).filter(s => s.isReview).length;
  const unattempted = questions.length - attempted;

  const OPTIONS = ["A", "B", "C", "D"];
  const optionTexts: Record<string, string | undefined> = {
    A: currentQuestion.option_a,
    B: currentQuestion.option_b,
    C: currentQuestion.option_c,
    D: currentQuestion.option_d,
  };

  return (
    <div ref={containerRef} className="h-screen bg-surface-900 flex flex-col overflow-hidden">
      {/* ─── Header ─────────────────────────────────────────────────────── */}
      <header className="flex items-center justify-between px-4 py-3 border-b border-white/[0.06] bg-surface-800/90 backdrop-blur shrink-0">
        <div className="flex items-center gap-4">
          <button onClick={() => setShowPalette(!showPalette)} className="lg:hidden p-2 rounded-lg hover:bg-white/10 text-white/60">
            {showPalette ? <X size={18} /> : <Menu size={18} />}
          </button>
          <div>
            <p className="font-display font-semibold text-white text-sm">
              {useExamStore.getState().examType} Mock Exam
            </p>
            <p className="text-xs text-white/40 font-mono">
              Q{currentIndex + 1} / {questions.length} · {currentQuestion.subject}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* Timer */}
          <Timer timeRemaining={timeRemaining} totalDuration={useExamStore.getState().totalDuration} />

          {/* Tab switches */}
          {tabSwitches > 0 && (
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-accent-amber/10 border border-accent-amber/30">
              <AlertTriangle size={12} className="text-accent-amber" />
              <span className="text-accent-amber text-xs font-mono">{tabSwitches} switches</span>
            </div>
          )}

          <button onClick={toggleFullscreen} className="p-2 rounded-lg hover:bg-white/10 text-white/50 hover:text-white">
            {isFullscreen ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
          </button>

          <button
            onClick={() => setShowSubmitModal(true)}
            className="btn-primary py-2 px-4 text-sm flex items-center gap-2"
          >
            <Send size={14} />
            Submit
          </button>
        </div>
      </header>

      {/* ─── Main Layout ─────────────────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden">
        {/* Question Area */}
        <div className="flex-1 overflow-y-auto p-4 lg:p-8">
          <div className="max-w-3xl mx-auto">
            {/* Question meta */}
            <div className="flex items-center gap-2 mb-4">
              <span className={`badge ${
                currentQuestion.difficulty <= 2 ? "bg-blue-500/20 text-blue-400 border-blue-500/30" :
                currentQuestion.difficulty === 3 ? "bg-yellow-500/20 text-yellow-400 border-yellow-500/30" :
                "bg-red-500/20 text-red-400 border-red-500/30"
              }`}>
                {["", "Very Easy", "Easy", "Moderate", "Hard", "Expert"][currentQuestion.difficulty]}
              </span>
              <span className="badge bg-surface-600 border-white/10 text-white/50">{currentQuestion.topic}</span>
              <span className="badge bg-brand-500/10 border-brand-500/30 text-brand-400">
                +{currentQuestion.marks} / -{currentQuestion.negative_marks}
              </span>
            </div>

            {/* Question text */}
            <AnimatePresence mode="wait">
              <motion.div
                key={currentIndex}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.2 }}
              >
                <div className="card p-6 mb-6">
                  <p className="text-white/90 text-base leading-relaxed font-body">
                    <span className="font-display font-bold text-white/50 mr-3">Q{currentIndex + 1}.</span>
                    {currentQuestion.question_text}
                  </p>
                  {currentQuestion.question_image && (
                    <img src={currentQuestion.question_image} alt="Question" className="mt-4 max-w-full rounded-lg" />
                  )}
                </div>

                {/* Options */}
                <div className="space-y-3">
                  {OPTIONS.map((opt) => {
                    if (!optionTexts[opt]) return null;
                    const isSelected = currentState?.answer === opt;
                    return (
                      <button
                        key={opt}
                        onClick={() => handleAnswerSelect(opt)}
                        className={`w-full text-left p-4 rounded-xl border-2 transition-all duration-200 group ${
                          isSelected
                            ? "border-brand-500 bg-brand-500/15 shadow-glow-brand"
                            : "border-white/[0.08] bg-surface-700/40 hover:border-white/20 hover:bg-surface-700"
                        }`}
                      >
                        <div className="flex items-start gap-4">
                          <span className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold font-mono shrink-0 transition-colors ${
                            isSelected
                              ? "bg-brand-500 text-white"
                              : "bg-surface-600 text-white/50 group-hover:bg-surface-500"
                          }`}>
                            {opt}
                          </span>
                          <span className={`text-sm leading-relaxed pt-0.5 transition-colors ${
                            isSelected ? "text-white" : "text-white/70"
                          }`}>
                            {optionTexts[opt]}
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </motion.div>
            </AnimatePresence>
          </div>
        </div>

        {/* Question Palette (desktop) */}
        <div className="hidden lg:block w-72 border-l border-white/[0.06] bg-surface-800/50 overflow-y-auto shrink-0">
          <QuestionPalette
            questions={questions}
            questionStates={questionStates}
            currentIndex={currentIndex}
            onNavigate={goTo}
            attempted={attempted}
            unattempted={unattempted}
            reviewed={reviewed}
          />
        </div>
      </div>

      {/* ─── Footer Navigation ────────────────────────────────────────────── */}
      <footer className="border-t border-white/[0.06] bg-surface-800/90 px-4 py-3 flex items-center justify-between shrink-0">
        <button
          onClick={() => toggleReview(currentIndex)}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium border transition-all ${
            currentState?.isReview
              ? "border-accent-amber/50 bg-accent-amber/10 text-accent-amber"
              : "border-white/10 text-white/50 hover:border-white/20 hover:text-white"
          }`}
        >
          <Bookmark size={14} />
          {currentState?.isReview ? "Marked" : "Mark Review"}
        </button>

        <div className="flex items-center gap-2">
          <button
            onClick={() => goTo(currentIndex - 1)}
            disabled={currentIndex === 0}
            className="btn-secondary py-2 px-4 text-sm flex items-center gap-1 disabled:opacity-30"
          >
            <ChevronLeft size={16} /> Prev
          </button>
          <button
            onClick={() => goTo(currentIndex + 1)}
            disabled={currentIndex === questions.length - 1}
            className="btn-primary py-2 px-4 text-sm flex items-center gap-1 disabled:opacity-50"
          >
            Next <ChevronRight size={16} />
          </button>
        </div>
      </footer>

      {/* Modals */}
      {showSubmitModal && (
        <SubmitModal
          attempted={attempted}
          unattempted={unattempted}
          reviewed={reviewed}
          total={questions.length}
          onConfirm={handleSubmit}
          onCancel={() => setShowSubmitModal(false)}
          submitting={submitting}
        />
      )}

      {showTabWarning && (
        <TabSwitchWarning
          count={tabSwitches}
          onDismiss={() => setShowTabWarning(false)}
        />
      )}

      {/* Mobile Palette Overlay */}
      <AnimatePresence>
        {showPalette && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 z-40 lg:hidden"
            onClick={() => setShowPalette(false)}
          >
            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              className="absolute right-0 top-0 bottom-0 w-72 bg-surface-800 border-l border-white/[0.06]"
              onClick={(e) => e.stopPropagation()}
            >
              <QuestionPalette
                questions={questions}
                questionStates={questionStates}
                currentIndex={currentIndex}
                onNavigate={(i) => { goTo(i); setShowPalette(false); }}
                attempted={attempted}
                unattempted={unattempted}
                reviewed={reviewed}
              />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
