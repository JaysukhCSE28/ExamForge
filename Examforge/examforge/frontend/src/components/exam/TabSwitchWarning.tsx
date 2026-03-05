"use client";
import { motion } from "framer-motion";
import { AlertTriangle } from "lucide-react";

interface Props {
  count: number;
  onDismiss: () => void;
}

export default function TabSwitchWarning({ count, onDismiss }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed top-20 left-1/2 -translate-x-1/2 z-50 w-full max-w-md px-4"
    >
      <div className="bg-accent-amber/10 border border-accent-amber/40 rounded-2xl p-4 backdrop-blur-xl">
        <div className="flex items-start gap-3">
          <AlertTriangle className="text-accent-amber shrink-0 mt-0.5" size={20} />
          <div className="flex-1">
            <p className="font-semibold text-accent-amber">Tab Switch Detected!</p>
            <p className="text-white/60 text-sm mt-1">
              You have switched tabs {count} time{count !== 1 ? "s" : ""}. 
              This is recorded and may affect your exam validity.
            </p>
          </div>
        </div>
        <button
          onClick={onDismiss}
          className="mt-3 w-full py-2 rounded-xl bg-accent-amber/20 hover:bg-accent-amber/30 text-accent-amber text-sm font-medium transition-colors"
        >
          I understand, continue exam
        </button>
      </div>
    </motion.div>
  );
}
