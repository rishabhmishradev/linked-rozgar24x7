"use client"

import { motion } from "framer-motion"
import { ChevronDown } from "lucide-react"
import { useState } from "react"
import type { AtsBreakdownItem } from "@/lib/api"

const breakdownData = [
  { id: "skill_score", name: "Skill Match", score: 72, total: 100, desc: "Measures how well your resume demonstrates the skills expected for the target role." },
  { id: "experience_score", name: "Experience Match", score: 68, total: 100, desc: "Checks how closely your experience lines up with the responsibilities and seniority required." },
  { id: "impact_score", name: "Impact & Metrics", score: 64, total: 100, desc: "Looks for measurable outcomes like percentages, revenue, scale, or performance improvements." },
  { id: "format_score", name: "Formatting", score: 80, total: 100, desc: "Evaluates ATS-friendly structure, section clarity, and clean resume formatting." },
]

interface ScoreBreakdownProps {
  items?: AtsBreakdownItem[]
}

export function ScoreBreakdown({ items }: ScoreBreakdownProps) {
  const [expanded, setExpanded] = useState<string | null>(null)
  const breakdownItems = items && items.length > 0 ? items : breakdownData

  return (
    <div className="flex flex-col gap-3">
      <h3 className="font-bold text-lg mb-2 text-white">Score Breakdown</h3>
      
      {breakdownItems.map((item, i) => {
        const percentage = (Math.round(item.score / item.total * 100))
        let colorClass = "bg-green-500"
        let bgClass = "bg-green-500/20"
        
        if (percentage < 50) {
          colorClass = "bg-rose-500"
          bgClass = "bg-rose-500/20"
        } else if (percentage < 80) {
          colorClass = "bg-yellow-500"
          bgClass = "bg-yellow-500/20"
        }

        const isExpanded = expanded === item.id

        return (
          <motion.div 
            key={item.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.1 }}
            className="border border-white/10 bg-white/5 rounded-xl overflow-hidden transition-all duration-300 hover:border-teal-400/50 hover:shadow-[0_0_20px_rgba(45,212,191,0.1)] cursor-pointer backdrop-blur-xl"
            onClick={() => setExpanded(isExpanded ? null : item.id)}
          >
            <div className="p-4 flex items-center justify-between">
              <div className="flex-1">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-sm text-white">{item.name}</span>
                  <span className="font-bold text-sm text-white">{item.score}<span className="text-white dark:text-white/60 text-white/60 font-medium">/{item.total}</span></span>
                </div>
                <div className={`h-2 w-full ${bgClass} rounded-full overflow-hidden`}>
                  <motion.div 
                    initial={{ width: 0 }}
                    whileInView={{ width: `${percentage}%` }}
                    viewport={{ once: true }}
                    transition={{ duration: 1, type: "spring" }}
                    className={`h-full ${colorClass}`}
                  />
                </div>
              </div>
              <ChevronDown className={`w-5 h-5 ml-4 text-white dark:text-zinc-400 text-white/50 transition-transform duration-300 ${isExpanded ? "rotate-180" : ""}`} />
            </div>
            
            {/* Expanded Content */}
            <motion.div 
              initial={false}
              animate={{ height: isExpanded ? "auto" : 0, opacity: isExpanded ? 1 : 0 }}
              className="overflow-hidden bg-transparent dark:bg-black/20"
            >
              <div className="p-4 border-t border-white/10 text-sm text-white dark:text-white/60 text-white/60">
                {item.desc}
              </div>
            </motion.div>
          </motion.div>
        )
      })}
    </div>
  )
}
