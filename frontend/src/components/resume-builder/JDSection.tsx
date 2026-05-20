"use client"

import { useEffect, useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, ResponsiveContainer } from "recharts"
import { Copy, Loader2, Plus, Sparkles, CheckCircle2, Target } from "lucide-react"
import { Button } from "@/components/ui/button"
import { toast } from "sonner"
import {
  fetchRoleProfileJd,
  fetchRoleProfiles,
  parseJobDescription,
  ParseJDAnalysis,
  RoleProfileOption,
} from "@/lib/api"
import { ROLE_PROFILE_FALLBACK_OPTIONS } from "@/lib/roleProfileFallback"

const OTHER_ROLE_VALUE = "__other__"
const OTHER_ROLE_OPTION: RoleProfileOption = { value: OTHER_ROLE_VALUE, label: "Other" }
const FALLBACK_ROLE_OPTIONS: RoleProfileOption[] = [...ROLE_PROFILE_FALLBACK_OPTIONS]

const fallbackRadarData = [
  { subject: "Skill 1", JD: 90, Signal: 50 },
  { subject: "Skill 2", JD: 85, Signal: 55 },
  { subject: "Skill 3", JD: 75, Signal: 45 },
  { subject: "Skill 4", JD: 65, Signal: 40 },
]

function toRadarData(requiredSkills: string[], optionalSkills: string[]) {
  const topRequired = requiredSkills.slice(0, 4)
  if (!topRequired.length) return fallbackRadarData

  return topRequired.map((skill) => ({
    subject: skill.length > 14 ? `${skill.slice(0, 12)}..` : skill,
    JD: 100,
    Signal: optionalSkills.some((optional) => optional === skill) ? 85 : 60,
  }))
}

export function JDSection() {
  const [text, setText] = useState("")
  const [inputMode, setInputMode] = useState<"paste" | "role_profile">("paste")
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [hasAnalyzed, setHasAnalyzed] = useState(false)
  const [copied, setCopied] = useState<string | null>(null)
  const [jdAnalysis, setJdAnalysis] = useState<ParseJDAnalysis | null>(null)
  const [jdError, setJdError] = useState<string | null>(null)
  const [selectedRoleKey, setSelectedRoleKey] = useState("")
  const [resolvedRoleJd, setResolvedRoleJd] = useState("")
  const [roleOptions, setRoleOptions] = useState<RoleProfileOption[]>([...FALLBACK_ROLE_OPTIONS, OTHER_ROLE_OPTION])
  const [rolesLoading, setRolesLoading] = useState(true)
  const [rolesLoadError, setRolesLoadError] = useState("")

  const requiredSkills = jdAnalysis?.skills_required ?? []
  const optionalSkills = jdAnalysis?.skills_optional ?? []
  const responsibilities = jdAnalysis?.responsibilities ?? []
  const isOtherRole = selectedRoleKey === OTHER_ROLE_VALUE
  const usesResolvedRoleJd = inputMode === "role_profile" && Boolean(selectedRoleKey) && !isOtherRole
  const effectiveJdText = usesResolvedRoleJd ? resolvedRoleJd : text
  const jdSignalScore = Math.min(
    99,
    Math.round(requiredSkills.length * 10 + optionalSkills.length * 5 + responsibilities.length * 3)
  )
  const radarData = toRadarData(requiredSkills, optionalSkills)

  useEffect(() => {
    let cancelled = false

    setRolesLoading(true)
    setRolesLoadError("")

    void fetchRoleProfiles()
      .then((response) => {
        if (cancelled) {
          return
        }

        const backendOptions = Array.isArray(response.roles) && response.roles.length > 0
          ? response.roles
          : FALLBACK_ROLE_OPTIONS
        setRoleOptions([...backendOptions, OTHER_ROLE_OPTION])
      })
      .catch((error) => {
        if (cancelled) {
          return
        }

        const message = error instanceof Error ? error.message : "Unable to load role profiles."
        setRoleOptions([...FALLBACK_ROLE_OPTIONS, OTHER_ROLE_OPTION])
        setRolesLoadError(message)
      })
      .finally(() => {
        if (!cancelled) {
          setRolesLoading(false)
        }
      })

    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    if (!usesResolvedRoleJd) {
      setResolvedRoleJd("")
      return
    }

    let cancelled = false
    setJdError(null)

    void fetchRoleProfileJd(selectedRoleKey)
      .then((response) => {
        if (!cancelled) {
          setResolvedRoleJd(String(response.jd_text || "").trim())
        }
      })
      .catch((error) => {
        if (cancelled) {
          return
        }

        const message = error instanceof Error ? error.message : "Failed to load the selected role profile."
        setResolvedRoleJd("")
        setJdError(message)
      })

    return () => {
      cancelled = true
    }
  }, [selectedRoleKey, usesResolvedRoleJd])

  const handleCopy = (tag: string) => {
    navigator.clipboard.writeText(tag)
    setCopied(tag)
    setTimeout(() => setCopied(null), 2000)
  }

  const handleAnalyze = async () => {
    if (inputMode === "role_profile" && !selectedRoleKey) {
      toast.error("Please select a job role profile first.")
      return
    }

    const jdText = effectiveJdText.trim()
    if (!jdText) return
    if (jdText.length < 20) {
      toast.error("Please paste a fuller job description (at least 20 characters).")
      return
    }

    setIsAnalyzing(true)
    setJdError(null)
    try {
      const result = await parseJobDescription(jdText)
      setJdAnalysis(result.jd_analysis)
      setHasAnalyzed(true)
    } catch (error) {
      const message = error instanceof Error ? error.message : "Failed to parse the job description."
      setJdError(message)
      setHasAnalyzed(false)
      toast.error(message)
    } finally {
      setIsAnalyzing(false)
    }
  }

  const handleAutoTailor = () => {
    if (!jdAnalysis) return
    window.dispatchEvent(new CustomEvent("jd-analysis-ready", { detail: { jdText: effectiveJdText, jdAnalysis } }))
    toast.success("JD insights are ready for resume tailoring.")
  }

  return (
    <div className="w-full relative isolate mb-8">
      {/* Background highlight */}
      <div className="absolute inset-0 bg-teal-50 dark:bg-teal-500/5 -mx-8 sm:-mx-12 lg:-mx-16 px-8 sm:px-12 lg:px-16 py-8 rounded-3xl -z-10 border border-teal-100 dark:border-teal-500/10" />

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold flex items-center gap-2">
            Target Job Description <Sparkles className="w-5 h-5 text-teal-500" />
          </h2>
          <p className="text-sm text-muted-foreground mt-1">
            Paste a custom JD or select a backend role profile. We'll extract keywords and tailor your resume automatically.
          </p>
        </div>
        <span className="hidden sm:inline-block bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-400 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider shrink-0 mt-1">
          Core Feature
        </span>
      </div>

      {/* Two-column grid */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 items-start">

        {/* Left: Textarea + Button */}
        <div className="lg:col-span-3 flex flex-col gap-4">
          <div className="rounded-2xl border border-border bg-card p-4">
            <div className="flex flex-wrap gap-2 mb-4">
              <button
                type="button"
                onClick={() => {
                  setInputMode("paste")
                  setHasAnalyzed(false)
                  setJdError(null)
                }}
                className={`rounded-full px-3 py-1.5 text-xs font-semibold transition-colors ${
                  inputMode === "paste"
                    ? "bg-teal-500 text-white"
                    : "bg-zinc-100 text-zinc-600 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-300 dark:hover:bg-zinc-700"
                }`}
              >
                Paste JD
              </button>
              <button
                type="button"
                onClick={() => {
                  setInputMode("role_profile")
                  setHasAnalyzed(false)
                  setJdError(null)
                }}
                className={`rounded-full px-3 py-1.5 text-xs font-semibold transition-colors ${
                  inputMode === "role_profile"
                    ? "bg-teal-500 text-white"
                    : "bg-zinc-100 text-zinc-600 hover:bg-zinc-200 dark:bg-zinc-800 dark:text-zinc-300 dark:hover:bg-zinc-700"
                }`}
              >
                Role Profile
              </button>
            </div>

            {inputMode === "role_profile" && (
              <div className="space-y-2">
                <label className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                  Job Role Profile
                </label>
                <select
                  value={selectedRoleKey}
                  onChange={(e) => {
                    setSelectedRoleKey(e.target.value)
                    setHasAnalyzed(false)
                    setJdError(null)
                  }}
                  disabled={rolesLoading}
                  className="w-full rounded-xl border border-border bg-background px-3 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500/50"
                >
                  <option value="">
                    {rolesLoading ? "Loading role profiles..." : "Select a role profile"}
                  </option>
                  {roleOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
                <p className="text-xs text-muted-foreground">
                  {rolesLoadError
                    ? `Unable to load all backend role profiles: ${rolesLoadError}`
                    : "Names are pulled from the ATS engine role profiles so they stay consistent with scoring."}
                </p>
              </div>
            )}
          </div>

          <div className="relative">
            <textarea
              value={usesResolvedRoleJd ? resolvedRoleJd : text}
              onChange={(e) => setText(e.target.value)}
              readOnly={usesResolvedRoleJd}
              placeholder={
                inputMode === "role_profile"
                  ? isOtherRole
                    ? "Paste the Job Description here because your target role is not available in the predefined list."
                    : "Select a role profile to load its ATS-engine-backed job description."
                  : "Paste the Job Description here. E.g. We are looking for a Senior React Developer with 5+ years of experience..."
              }
              className={`w-full h-52 resize-none rounded-2xl border bg-card p-5 text-sm leading-relaxed focus:outline-none focus:ring-2 focus:ring-teal-500/50 transition-all ${
                isAnalyzing
                  ? "border-teal-500 shadow-[0_0_15px_rgba(99,102,241,0.3)] pointer-events-none opacity-80"
                  : "border-border"
              }`}
            />

            {/* Char count */}
            <span className="absolute bottom-3 right-4 text-[11px] text-muted-foreground select-none">
              {effectiveJdText.length} chars
            </span>

            {/* Scanning overlay */}
            <AnimatePresence>
              {isAnalyzing && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="absolute inset-0 bg-teal-500/10 rounded-2xl overflow-hidden pointer-events-none"
                >
                  <motion.div
                    initial={{ top: "-10%" }}
                    animate={{ top: "110%" }}
                    transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
                    className="absolute left-0 right-0 h-10 bg-gradient-to-b from-transparent via-teal-500/30 to-transparent"
                  />
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Analyze button */}
          <div className="flex justify-end">
            <Button
              variant={hasAnalyzed ? "outline" : "gradient"}
              onClick={handleAnalyze}
              disabled={
                isAnalyzing
                || !effectiveJdText.trim()
                || (inputMode === "role_profile" && !selectedRoleKey)
                || (usesResolvedRoleJd && !resolvedRoleJd.trim())
              }
              className="min-w-[140px]"
            >
              {isAnalyzing ? (
                <><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Analyzing...</>
              ) : hasAnalyzed ? (
                <><RotateCcw className="w-4 h-4 mr-2" /> Re-analyze</>
              ) : (
                "Analyze JD"
              )}
            </Button>
          </div>

          {jdError && <p className="text-sm text-rose-600 dark:text-rose-400">{jdError}</p>}
        </div>

        {/* Right: Results panel */}
        <div className="lg:col-span-2 rounded-2xl border border-border bg-card overflow-hidden" style={{ minHeight: "240px" }}>
          <AnimatePresence mode="wait">
            {!hasAnalyzed ? (
              <motion.div
                key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex flex-col items-center justify-center text-center p-8 h-full"
                style={{ minHeight: "240px" }}
              >
                <div className="w-14 h-14 rounded-full bg-teal-50 dark:bg-teal-500/10 flex items-center justify-center mb-4">
                  <Target className="w-7 h-7 text-teal-300 dark:text-teal-500" />
                </div>
                <p className="text-sm font-medium text-muted-foreground max-w-[200px]">
                  Paste a job description to see your match score and missing keywords.
                </p>
              </motion.div>
            ) : (
              <motion.div
                key="results"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex flex-col h-full p-5"
              >
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold uppercase tracking-wider text-muted-foreground">JD Signal Score</span>
                  <span className="text-3xl font-black text-teal-600 dark:text-teal-400">{jdSignalScore}%</span>
                </div>
                <div className="flex-1 w-full" style={{ height: "180px" }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart cx="50%" cy="50%" outerRadius="70%" data={radarData}>
                      <PolarGrid stroke="currentColor" className="opacity-10" />
                      <PolarAngleAxis dataKey="subject" tick={{ fill: "#71717a", fontSize: 10 }} />
                      <Radar name="JD Req" dataKey="JD" stroke="#14b8a6" fill="#14b8a6" fillOpacity={0.1} />
                      <Radar name="Signal" dataKey="Signal" stroke="#22c55e" fill="#22c55e" fillOpacity={0.3} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
                <div className="pt-3 border-t border-border flex gap-4 text-xs mt-2">
                  <div className="flex items-center gap-1.5">
                    <div className="w-3 h-3 bg-teal-500/20 border border-teal-500 rounded-sm" />
                    <span>Required</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <div className="w-3 h-3 bg-green-500/30 border border-green-500 rounded-sm" />
                    <span>Signals</span>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      {/* Extracted Keywords */}
      <AnimatePresence>
        {hasAnalyzed && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            className="mt-8 border-t border-teal-100 dark:border-teal-500/20 pt-6"
          >
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4">Extracted Keywords</h3>
            <div className="flex flex-wrap gap-2">
              {requiredSkills.map((skill) => (
                <Tag key={`required-${skill}`} text={skill} status="required" onCopy={handleCopy} copied={copied === skill} />
              ))}
              {optionalSkills.map((skill) => (
                <Tag key={`optional-${skill}`} text={skill} status="optional" onCopy={handleCopy} copied={copied === skill} />
              ))}
            </div>

            {!requiredSkills.length && !optionalSkills.length && (
              <p className="text-sm text-muted-foreground">No keywords were extracted from this JD.</p>
            )}

            <div className="mt-6">
              <Button variant="gradient" className="w-full text-base h-11" onClick={handleAutoTailor}>
                <Sparkles className="w-4 h-4 mr-2" /> Auto-Tailor Resume to JD
              </Button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

function Tag({ text, status, onCopy, copied }: any) {
  let color = "bg-teal-100 text-teal-700 border-teal-200 dark:bg-teal-500/10 dark:text-teal-400 dark:border-teal-500/20 hover:bg-teal-200"
  if (status === "optional") color = "bg-blue-100 text-blue-700 border-blue-200 dark:bg-blue-500/10 dark:text-blue-400 dark:border-blue-500/20 hover:bg-blue-200"

  return (
    <motion.div
      initial={{ scale: 0 }}
      animate={{ scale: 1 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className={`group relative flex items-center gap-1 border px-3 py-1.5 rounded-full text-xs font-semibold cursor-pointer transition-colors ${color}`}
      onClick={() => onCopy(text)}
    >
      {copied ? <CheckCircle2 className="w-3.5 h-3.5" /> : null}
      {text}
      <button className="opacity-0 group-hover:opacity-100 ml-1 transition-opacity">
        {status === "required" ? <Plus className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
      </button>
      <span className="absolute -top-10 left-1/2 -translate-x-1/2 bg-zinc-800 text-white text-[10px] py-1 px-2 rounded opacity-0 group-hover:opacity-100 pointer-events-none transition-opacity whitespace-nowrap z-50">
        {status === "required" ? "Required skill" : "Optional skill"}
        <span className="absolute -bottom-1 left-1/2 -translate-x-1/2 w-2 h-2 bg-zinc-800 rotate-45 block" />
      </span>
    </motion.div>
  )
}

function RotateCcw(props: any) {
  return (
    <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
      <path d="M3 3v5h5"/>
    </svg>
  )
}
