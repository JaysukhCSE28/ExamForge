"use client";
import { motion } from "framer-motion";
import { Send, X, CheckCircle2, XCircle, Bookmark } from "lucide-react";

interface Props {
  attempted: number;
  unattempted: number;
  reviewed: number;
  total: number;
  onConfirm: () => void;
  onCancel: () => void;
  submitting: boolean;
}

export default function SubmitModal({ attempted, unattempted, reviewed, total, onConfirm, onCancel, submitting }: Props) {
  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="card max-w-sm w-full p-6"
      >
        <div className="flex items-center justify-between mb-5">
          <h2 className="font-display font-bold text-white text-lg">Submit Exam?</h2>
          <button onClick={onCancel} className="text-white/40 hover:text-white">
            <X size={18} />
          </button>
        </div>

        <div className="space-y-3 mb-6">
          <div className="flex items-center justify-between p-3 rounded-xl bg-accent-green/10 border border-accent-green/20">
            <div className="flex items-center gap-2 text-accent-green">
              <CheckCircle2 size={16} />
              <span className="text-sm">Attempted</span>
            </div>
            <span className="font-mono font-bold text-accent-green">{attempted} / {total}</span>
          </div>
          <div className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/10">
            <div className="flex items-center gap-2 text-white/50">
              <XCircle size={16} />
              <span className="text-sm">Not attempted</span>
            </div>
            <span className="font-mono font-bold text-white/60">{unattempted}</span>
          </div>
          <div className="flex items-center justify-between p-3 rounded-xl bg-accent-amber/10 border border-accent-amber/20">
            <div className="flex items-center gap-2 text-accent-amber">
              <Bookmark size={16} />
              <span className="text-sm">Marked for review</span>
            </div>
            <span className="font-mono font-bold text-accent-amber">{reviewed}</span>
          </div>
        </div>

        <p className="text-white/40 text-xs text-center mb-5">
          Once submitted, you cannot change your answers.
        </p>

        <div className="flex gap-3">
          <button onClick={onCancel} className="btn-secondary flex-1">Cancel</button>
          <button onClick={onConfirm} disabled={submitting} className="btn-primary flex-1 flex items-center justify-center gap-2">
            {submitting
              ? <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              : <><Send size={14} /> Submit</>
            }
          </button>
        </div>
      </motion.div>
    </div>
  );
}
