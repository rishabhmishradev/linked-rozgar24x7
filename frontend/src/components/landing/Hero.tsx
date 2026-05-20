"use client"

import React from "react"
import { motion } from "framer-motion"
import { Link } from "react-router-dom"

export function Hero() {
  return (
    <div className="relative overflow-hidden w-full" style={{ backgroundColor: "#0F172A" }}>
      {/* 🔵 SOFT BLUE GLOW BACKGROUND */}
      <div
        className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] rounded-full blur-[160px] z-0 pointer-events-none"
        style={{ backgroundColor: "rgba(37,99,235,0.06)" }}
      />

      {/* ================= HERO SECTION ================= */}
      <section className="pt-10 md:pt-16 pb-20 px-6 flex flex-col items-center text-center relative z-10 max-w-5xl mx-auto">
        {/* SOCIAL PROOF PILL */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="inline-flex items-center gap-4 rounded-full px-4 py-2 mb-12 shadow-sm"
          style={{
            backgroundColor: "#1E293B",
            border: "1px solid #334155",
          }}
        >
          <div className="flex -space-x-2">
            {[1, 2, 3, 4, 5].map((i) => (
              <div
                key={i}
                className="w-7 h-7 rounded-full border-2 overflow-hidden shadow-sm"
                style={{ borderColor: "#0F172A", backgroundColor: "#334155" }}
              >
                <img src={`https://i.pravatar.cc/100?img=${i * 5}`} alt="User" className="w-full h-full object-cover" />
              </div>
            ))}
          </div>

          <div className="h-4 w-[1px] hidden sm:block" style={{ backgroundColor: "#334155" }} />

          <div className="flex items-center gap-2">
            <div className="flex" style={{ color: "#3B82F6" }}>
              {[...Array(5)].map((_, i) => (
                <svg key={i} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-3.5 h-3.5">
                  <path fillRule="evenodd" d="M10.788 3.21c.448-1.077 1.976-1.077 2.424 0l2.082 5.007 5.404.433c1.164.093 1.636 1.545.749 2.305l-4.117 3.527 1.257 5.273c.271 1.136-.964 2.033-1.96 1.425L12 18.354 7.373 21.18c-.996.608-2.231-.29-1.96-1.425l1.257-5.273-4.117-3.527c-.887-.76-.415-2.212.749-2.305l5.404-.433 2.082-5.006z" clipRule="evenodd" />
                </svg>
              ))}
            </div>
            <p className="text-sm font-medium" style={{ color: "#CBD5E1" }}>Used by 10,000+ users</p>
          </div>
        </motion.div>

        {/* MAIN HEADLINE */}
        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="text-6xl md:text-8xl font-extrabold leading-[1.1] mb-8 tracking-tight"
          style={{ color: "#F8FAFC" }}
        >
          Get hired faster with a <br className="hidden md:block" />
          <span style={{ color: "#3B82F6" }}>resume that works.</span>
        </motion.h1>

        {/* SUBTITLE */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="text-xl md:text-[22px] max-w-2xl font-medium mb-10 leading-relaxed"
          style={{ color: "#CBD5E1" }}
        >
          Create, edit and download professional resumes with<br className="hidden md:block" />{" "}
          <span className="font-bold" style={{ color: "#3B82F6" }}>AI-powered assistance.</span>
        </motion.p>

        {/* CTA BUTTON */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="flex flex-col sm:flex-row items-center gap-4 mb-24"
        >
          <Link
            to="/ats-analysis"
            className="group px-8 py-4 rounded-full text-white font-bold text-lg flex items-center gap-2 transition-all hover:-translate-y-0.5"
            style={{
              backgroundColor: "#2563EB",
              boxShadow: "0 20px 50px -10px rgba(37,99,235,0.35)",
            }}
            onMouseEnter={e => e.currentTarget.style.backgroundColor = "#1D4ED8"}
            onMouseLeave={e => e.currentTarget.style.backgroundColor = "#2563EB"}
          >
            Get started
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5 transition-transform duration-300 group-hover:translate-x-1.5">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
            </svg>
          </Link>
        </motion.div>

        {/* LOGO LOOP */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="w-full mt-12"
        >
          <p className="text-sm font-medium mb-10 text-center" style={{ color: "#94A3B8" }}>
            Optimized for the Applicant Tracking Systems of industry leaders, including
          </p>
          <div className="relative flex overflow-hidden py-4">
            <motion.div
              className="flex shrink-0 gap-16 md:gap-32 w-max items-center px-8"
              animate={{ x: ["0%", "-50%"] }}
              transition={{ ease: "linear", duration: 20, repeat: Infinity }}
            >
              {[1, 2].map((loop) => (
                <React.Fragment key={loop}>
                  <img src="https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert" alt="Google" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert" alt="Meta" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert pt-2" alt="Amazon" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert" alt="Microsoft" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert" alt="Netflix" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/2/20/Adidas_Logo.svg" className="h-8 md:h-10 opacity-40 grayscale brightness-0 invert" alt="Adidas" />
                  <img src="https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg" className="h-6 md:h-8 opacity-40 grayscale brightness-0 invert" alt="Apple" />
                </React.Fragment>
              ))}
            </motion.div>
            <div className="absolute inset-y-0 left-0 w-32 z-10 pointer-events-none" style={{ background: "linear-gradient(to right, #0F172A, transparent)" }} />
            <div className="absolute inset-y-0 right-0 w-32 z-10 pointer-events-none" style={{ background: "linear-gradient(to left, #0F172A, transparent)" }} />
          </div>
        </motion.div>
      </section>
    </div>
  )
}
