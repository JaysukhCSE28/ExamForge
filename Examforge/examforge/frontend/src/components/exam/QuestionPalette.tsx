"use client";
import { ExamQuestion, QuestionState } from "@/store/examStore";

interface Props {
  questions: ExamQuestion[];
  questionStates: Record<number, QuestionState>;
  currentIndex: number;
  onNavigate: (index: number) => void;
  attempted: number;
  unattempted: number;
  reviewed: number;
}

const SUBJECTS = (questions: ExamQuestion[]) => {
  const subjects: Record<string, number[]> = {};
  questions.forEach((q, i) => {
    if (!subjects[q.subject]) subjects[q.subject] = [];
    subjects[q.subject].push(i);
  });
  return subjects;
};

export default function QuestionPalette({
  questions, questionStates, currentIndex, onNavigate,
  attempted, unattempted, reviewed
}: Props) {
  const subjects = SUBJECTS(questions);

  const getCellClass = (index: number): string => {
    if (index === currentIndex) return "q-cell-current";
    const state = questionStates[index];
    if (!state) return "q-cell-unattempted";
    if (state.isReview) return "q-cell-review";
    if (state.answer !== null) return "q-cell-attempted";
    return "q-cell-unattempted";
  };

  return (
    <div className="p-4 h-full flex flex-col">
      <h3 className="font-display font-semibold text-white text-sm mb-4">Question Palette</h3>

      {/* Legend */}
      <div className="grid grid-cols-2 gap-2 mb-5 text-xs">
        <div className="flex items-center gap-2">
          <div className="q-cell-attempted w-5 h-5 !rounded-md text-[10px]">•</div>
          <span className="text-white/50">Attempted ({attempted})</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="q-cell-unattempted w-5 h-5 !rounded-md text-[10px]">•</div>
          <span className="text-white/50">Not ({unattempted})</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="q-cell-review w-5 h-5 !rounded-md text-[10px]">•</div>
          <span className="text-white/50">Review ({reviewed})</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="q-cell-current w-5 h-5 !rounded-md text-[10px]">•</div>
          <span className="text-white/50">Current</span>
        </div>
      </div>

      {/* Questions grouped by subject */}
      <div className="flex-1 overflow-y-auto space-y-5">
        {Object.entries(subjects).map(([subject, indices]) => (
          <div key={subject}>
            <p className="text-xs font-medium text-white/40 uppercase tracking-wider mb-2.5">
              {subject}
            </p>
            <div className="flex flex-wrap gap-1.5">
              {indices.map((qIndex) => (
                <button
                  key={qIndex}
                  onClick={() => onNavigate(qIndex)}
                  className={getCellClass(qIndex)}
                >
                  {qIndex + 1}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
