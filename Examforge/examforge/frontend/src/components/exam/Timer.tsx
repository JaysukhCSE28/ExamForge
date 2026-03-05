"use client";
import { Clock } from "lucide-react";

interface TimerProps {
  timeRemaining: number;
  totalDuration: number;
}

export default function Timer({ timeRemaining, totalDuration }: TimerProps) {
  const h = Math.floor(timeRemaining / 3600);
  const m = Math.floor((timeRemaining % 3600) / 60);
  const s = timeRemaining % 60;
  const percent = (timeRemaining / totalDuration) * 100;

  const isWarning = percent <= 25;
  const isDanger = percent <= 10;

  const formatted = h > 0
    ? `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`
    : `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;

  return (
    <div className={`flex items-center gap-2 px-3 py-1.5 rounded-xl border ${
      isDanger
        ? "bg-accent-red/10 border-accent-red/40"
        : isWarning
        ? "bg-accent-amber/10 border-accent-amber/40"
        : "bg-surface-700 border-white/10"
    }`}>
      <Clock size={14} className={isDanger ? "text-accent-red" : isWarning ? "text-accent-amber" : "text-white/40"} />
      <span className={`timer text-sm ${
        isDanger ? "timer-danger" : isWarning ? "timer-warning" : "text-white"
      }`}>
        {formatted}
      </span>
    </div>
  );
}
