"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Header } from "@/components/ui/header-1"
import { Footer } from "@/components/layout/Footer"
import SEO from "@/components/SEO"
import { fetchLinkedinProfile, type LinkedinProfileFetchResponse } from "@/lib/api"
import { AlertCircle, Briefcase, CheckCircle2, Globe2, Loader2, MapPin, Sparkles, Users } from "lucide-react"

function asString(value: unknown): string {
  return typeof value === "string" ? value : ""
}

function asNumber(value: unknown): number {
  return typeof value === "number" && Number.isFinite(value) ? value : 0
}

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {}
}

function asRecordArray(value: unknown): Record<string, unknown>[] {
  return Array.isArray(value)
    ? value.filter((item): item is Record<string, unknown> => Boolean(item) && typeof item === "object")
    : []
}

export default function LinkedinOptimizerPage() {
  const [linkedinUrl, setLinkedinUrl] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [result, setResult] = useState<LinkedinProfileFetchResponse | null>(null)

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!linkedinUrl.trim()) {
      setError("Please enter a LinkedIn profile URL.")
      return
    }

    setLoading(true)
    setError("")
    setResult(null)

    try {
      const response = await fetchLinkedinProfile(linkedinUrl)
      setResult(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to fetch LinkedIn profile right now.")
    } finally {
      setLoading(false)
    }
  }

  const profile = asRecord(result?.profile_data)
  const location = asRecord(profile.location)
  const currentPositions = asRecordArray(profile.current_positions)
  const experience = asRecordArray(profile.experience)
  const education = asRecordArray(profile.education)

  return (
    <>
      <SEO
        title="LinkedIn Optimizer | Fetch LinkedIn Profile Data with Apify | Rozgar24x7"
        description="Paste your LinkedIn profile URL and instantly fetch headline, experience, skills, location, education, and profile metadata using Apify-powered LinkedIn scraping."
        keywords="linkedin optimizer, linkedin profile fetch, apify linkedin scraper, linkedin url parser, linkedin profile analyzer, rozgar24x7 linkedin"
        url="/linkedin-optimizer"
        image="/og-image.png"
      />

      <main className="min-h-screen" style={{ backgroundColor: "#08142F" }}>
        <Header />

        <section className="px-6 pb-24 pt-32">
          <div className="mx-auto max-w-6xl">
            <div className="mb-14 text-center">
              <motion.div
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45 }}
                className="mb-6 inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm font-semibold"
                style={{
                  borderColor: "rgba(89,184,132,0.28)",
                  backgroundColor: "rgba(89,184,132,0.08)",
                  color: "#9FE0B5",
                }}
              >
                <Sparkles className="h-4 w-4" />
                Apify-powered LinkedIn fetch
              </motion.div>

              <motion.h1
                initial={{ opacity: 0, y: 18 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.05 }}
                className="mx-auto max-w-4xl text-5xl font-black leading-tight md:text-6xl"
                style={{ color: "#F8FAFC" }}
              >
                Paste a LinkedIn URL and fetch the full profile instantly.
              </motion.h1>

              <motion.p
                initial={{ opacity: 0, y: 18 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.1 }}
                className="mx-auto mt-6 max-w-3xl text-lg leading-8"
                style={{ color: "rgba(226,232,240,0.78)" }}
              >
                Drop in a public LinkedIn profile URL and we&apos;ll use Apify to pull headline, about, location,
                followers, current roles, experience, and education into a structured view.
              </motion.p>
            </div>

            <div className="grid gap-10 lg:grid-cols-[0.95fr_1.05fr]">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.15 }}
                className="rounded-[28px] border p-8 shadow-[0_28px_80px_rgba(0,0,0,0.28)]"
                style={{
                  borderColor: "rgba(255,255,255,0.08)",
                  background: "linear-gradient(180deg, rgba(14,30,68,0.96) 0%, rgba(8,20,47,0.98) 100%)",
                }}
              >
                <h2 className="text-2xl font-bold" style={{ color: "#F8FAFC" }}>
                  LinkedIn Profile Fetch
                </h2>
                <p className="mt-3 text-sm leading-7" style={{ color: "rgba(226,232,240,0.72)" }}>
                  Example: <span className="font-medium text-white">https://www.linkedin.com/in/username</span>
                </p>

                <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
                  <div>
                    <label className="mb-2 block text-sm font-semibold" style={{ color: "#DCE7F7" }}>
                      LinkedIn profile URL
                    </label>
                    <input
                      type="url"
                      value={linkedinUrl}
                      onChange={(event) => setLinkedinUrl(event.target.value)}
                      placeholder="https://www.linkedin.com/in/username"
                      className="w-full rounded-2xl border px-5 py-4 text-base outline-none transition-all"
                      style={{
                        borderColor: "rgba(255,255,255,0.12)",
                        backgroundColor: "rgba(255,255,255,0.05)",
                        color: "#F8FAFC",
                      }}
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="inline-flex w-full items-center justify-center gap-3 rounded-2xl px-6 py-4 text-lg font-bold text-white transition-transform duration-300 hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-70"
                    style={{
                      backgroundColor: "#59B884",
                      boxShadow: "0 18px 42px rgba(39, 120, 79, 0.26)",
                    }}
                  >
                    {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <Globe2 className="h-5 w-5" />}
                    {loading ? "Fetching profile..." : "Fetch LinkedIn profile"}
                  </button>
                </form>

                {error ? (
                  <div
                    className="mt-5 flex items-start gap-3 rounded-2xl border px-4 py-4 text-sm"
                    style={{
                      borderColor: "rgba(248,113,113,0.28)",
                      backgroundColor: "rgba(127,29,29,0.22)",
                      color: "#FECACA",
                    }}
                  >
                    <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                    <span>{error}</span>
                  </div>
                ) : null}

                <div className="mt-8 grid gap-4 md:grid-cols-2">
                  {[
                    "Headline and about section",
                    "Current positions and experience",
                    "Followers and connections",
                    "Education and profile metadata",
                  ].map((item) => (
                    <div
                      key={item}
                      className="rounded-2xl border px-4 py-4 text-sm font-medium"
                      style={{
                        borderColor: "rgba(255,255,255,0.08)",
                        backgroundColor: "rgba(255,255,255,0.04)",
                        color: "#D8E4F6",
                      }}
                    >
                      <CheckCircle2 className="mb-3 h-4 w-4 text-[#9FE0B5]" />
                      {item}
                    </div>
                  ))}
                </div>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.2 }}
                className="rounded-[28px] border p-8 shadow-[0_28px_80px_rgba(0,0,0,0.28)]"
                style={{
                  borderColor: "rgba(255,255,255,0.08)",
                  background: "linear-gradient(180deg, rgba(16,35,77,0.96) 0%, rgba(10,24,56,0.98) 100%)",
                }}
              >
                {!result ? (
                  <div className="flex h-full min-h-[520px] flex-col items-center justify-center text-center">
                    <div
                      className="mb-6 flex h-20 w-20 items-center justify-center rounded-full"
                      style={{ backgroundColor: "rgba(89,184,132,0.12)" }}
                    >
                      <Briefcase className="h-9 w-9 text-[#9FE0B5]" />
                    </div>
                    <h3 className="text-2xl font-bold" style={{ color: "#F8FAFC" }}>
                      Your LinkedIn data will appear here
                    </h3>
                    <p className="mt-4 max-w-md text-base leading-8" style={{ color: "rgba(226,232,240,0.7)" }}>
                      Enter a public LinkedIn URL on the left. As soon as Apify responds, we&apos;ll render the
                      structured profile summary here.
                    </p>
                  </div>
                ) : (
                  <div className="space-y-8">
                    <div className="rounded-[24px] border p-6" style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}>
                      <div className="flex flex-wrap items-start justify-between gap-4">
                        <div>
                          <p className="text-sm font-semibold uppercase tracking-[0.22em]" style={{ color: "#9FE0B5" }}>
                            Profile Overview
                          </p>
                          <h2 className="mt-3 text-3xl font-black" style={{ color: "#F8FAFC" }}>
                            {asString(profile.full_name) || "LinkedIn Profile"}
                          </h2>
                          <p className="mt-2 text-lg" style={{ color: "rgba(226,232,240,0.82)" }}>
                            {asString(profile.headline) || "Headline unavailable"}
                          </p>
                        </div>
                        <div className="text-left text-sm" style={{ color: "#D7E5F7" }}>
                          <a href={result.normalized_url} target="_blank" rel="noreferrer" className="font-semibold text-[#9FE0B5] hover:underline">
                            Open profile
                          </a>
                          <p className="mt-2" style={{ color: "rgba(226,232,240,0.72)" }}>
                            {asString(location.display_text)}
                          </p>
                        </div>
                      </div>

                      {asString(profile.about) ? (
                        <p className="mt-6 text-base leading-8" style={{ color: "rgba(226,232,240,0.78)" }}>
                          {asString(profile.about)}
                        </p>
                      ) : null}
                    </div>

                    <div className="grid gap-4 md:grid-cols-3">
                      {[
                        { label: "Followers", value: asNumber(profile.follower_count), icon: Users },
                        { label: "Connections", value: asNumber(profile.connections_count), icon: Users },
                        { label: "Top Skills", value: asString(profile.top_skills) || "Not available", icon: Sparkles },
                      ].map(({ label, value, icon: Icon }) => (
                        <div
                          key={label}
                          className="rounded-[22px] border p-5"
                          style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}
                        >
                          <Icon className="h-5 w-5 text-[#9FE0B5]" />
                          <p className="mt-4 text-sm font-semibold uppercase tracking-[0.16em]" style={{ color: "rgba(226,232,240,0.6)" }}>
                            {label}
                          </p>
                          <p className="mt-2 text-xl font-bold" style={{ color: "#F8FAFC" }}>
                            {typeof value === "number" ? value.toLocaleString("en-IN") : value}
                          </p>
                        </div>
                      ))}
                    </div>

                    <div className="grid gap-6 xl:grid-cols-2">
                      <div className="rounded-[22px] border p-6" style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}>
                        <div className="mb-5 flex items-center gap-3">
                          <Briefcase className="h-5 w-5 text-[#9FE0B5]" />
                          <h3 className="text-xl font-bold" style={{ color: "#F8FAFC" }}>
                            Current Roles
                          </h3>
                        </div>
                        <div className="space-y-4">
                          {currentPositions.length ? currentPositions.map((item, index) => (
                            <div key={`${asString(item.company_name)}-${index}`} className="rounded-2xl border px-4 py-4" style={{ borderColor: "rgba(255,255,255,0.08)" }}>
                              <p className="font-semibold" style={{ color: "#F8FAFC" }}>{asString(item.company_name) || "Company unavailable"}</p>
                              {asString(item.company_linkedin_url) ? (
                                <a href={asString(item.company_linkedin_url)} target="_blank" rel="noreferrer" className="mt-2 inline-block text-sm text-[#9FE0B5] hover:underline">
                                  Company LinkedIn
                                </a>
                              ) : null}
                            </div>
                          )) : <p style={{ color: "rgba(226,232,240,0.68)" }}>No current positions returned.</p>}
                        </div>
                      </div>

                      <div className="rounded-[22px] border p-6" style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}>
                        <div className="mb-5 flex items-center gap-3">
                          <MapPin className="h-5 w-5 text-[#9FE0B5]" />
                          <h3 className="text-xl font-bold" style={{ color: "#F8FAFC" }}>
                            Location & Profile Meta
                          </h3>
                        </div>
                        <div className="space-y-3 text-sm" style={{ color: "rgba(226,232,240,0.78)" }}>
                          <p><span className="font-semibold text-white">Display:</span> {asString(location.display_text) || "-"}</p>
                          <p><span className="font-semibold text-white">City:</span> {asString(location.city) || "-"}</p>
                          <p><span className="font-semibold text-white">State:</span> {asString(location.state) || "-"}</p>
                          <p><span className="font-semibold text-white">Country:</span> {asString(location.country) || "-"}</p>
                          <p><span className="font-semibold text-white">Public Identifier:</span> {asString(profile.public_identifier) || "-"}</p>
                        </div>
                      </div>
                    </div>

                    <div className="grid gap-6 xl:grid-cols-2">
                      <div className="rounded-[22px] border p-6" style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}>
                        <h3 className="mb-5 text-xl font-bold" style={{ color: "#F8FAFC" }}>Experience</h3>
                        <div className="space-y-4">
                          {experience.length ? experience.map((item, index) => (
                            <div key={`${asString(item.company_name)}-${index}`} className="rounded-2xl border px-4 py-4" style={{ borderColor: "rgba(255,255,255,0.08)" }}>
                              <p className="font-semibold" style={{ color: "#F8FAFC" }}>{asString(item.position) || "Role unavailable"}</p>
                              <p className="mt-1 text-sm" style={{ color: "rgba(226,232,240,0.82)" }}>{asString(item.company_name) || "-"}</p>
                              <p className="mt-2 text-sm" style={{ color: "rgba(226,232,240,0.68)" }}>
                                {asString(item.duration) || "Duration unavailable"}
                                {asString(item.location) ? ` • ${asString(item.location)}` : ""}
                              </p>
                            </div>
                          )) : <p style={{ color: "rgba(226,232,240,0.68)" }}>No experience data returned.</p>}
                        </div>
                      </div>

                      <div className="rounded-[22px] border p-6" style={{ borderColor: "rgba(255,255,255,0.08)", backgroundColor: "rgba(255,255,255,0.04)" }}>
                        <h3 className="mb-5 text-xl font-bold" style={{ color: "#F8FAFC" }}>Education</h3>
                        <div className="space-y-4">
                          {education.length ? education.map((item, index) => (
                            <div key={`${asString(item.school_name)}-${index}`} className="rounded-2xl border px-4 py-4" style={{ borderColor: "rgba(255,255,255,0.08)" }}>
                              <p className="font-semibold" style={{ color: "#F8FAFC" }}>{asString(item.school_name) || "Institution unavailable"}</p>
                              <p className="mt-1 text-sm" style={{ color: "rgba(226,232,240,0.82)" }}>
                                {[asString(item.degree), asString(item.field_of_study)].filter(Boolean).join(" • ") || "No degree details returned"}
                              </p>
                            </div>
                          )) : <p style={{ color: "rgba(226,232,240,0.68)" }}>No education data returned.</p>}
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </motion.div>
            </div>
          </div>
        </section>

        <Footer />
      </main>
    </>
  )
}
