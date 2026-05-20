import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Header } from "@/components/ui/header-1";
import { Footer } from "@/components/layout/Footer";
import SEO from "@/components/SEO";

export default function Home() {
  const [activeAtsTab, setActiveAtsTab] = React.useState(0);
  const premiumShowcaseTabs = [
    {
      label: "INSTANT RESUME REVIEW",
      icon: "📄",
      image: "/landing-resume-review.png",
      alt: "Instant Resume Review showcase",
      eyebrow: "INSTANT RESUME REVIEW",
      title: "Get expert feedback on your resume, instantly",
      description:
        "Score My Resume scores your resume on key criteria recruiters and hiring managers look for. Upload your resume and in just 30 seconds, you'll get actionable steps to revamp your resume and land more interviews.",
      cta: "Upload resume",
      to: "/ats-analysis",
      imageClassName: "object-left",
    },
    {
      label: "RESUME SAMPLES",
      icon: "📋",
      image: "/landing-resume-samples.png",
      alt: "Resume Samples showcase",
      eyebrow: "RESUME SAMPLES",
      title: "Examples from top resumes",
      description:
        "Successful job applicants have already spent hours crafting the perfect resume lines that got them interviews at top-tier companies. Find a line similar to your own experience, tweak it and use it in your resume.",
      cta: "See resume samples",
      to: "/resume-builder",
      imageClassName: "object-left",
    },
    {
      label: "RESUME TARGETING",
      icon: "🎯",
      image: "/landing-resume-targeting.png",
      alt: "Resume Targeting showcase",
      eyebrow: "RESUME TARGETING",
      title: "Target your resume to a job, instantly",
      description:
        "Our free AI-powered platform analyzes the job description and identifies important keywords and skills missing from your resume. Learn how to tailor your resume to a specific job and land more interviews.",
      cta: "Target your resume",
      to: "/ats-analysis",
      imageClassName: "object-left",
    },
    {
      label: "LINKEDIN OPTIMIZATION",
      icon: "💼",
      image: "/landing-linkedin-optimization.png",
      alt: "LinkedIn Optimization showcase",
      eyebrow: "LINKEDIN OPTIMIZATION",
      title: "Get found by the right people on LinkedIn",
      description:
        "Instantly get tailored feedback on how to optimize your LinkedIn profile, for free. Generate 5x more jobs, leads and opportunities.",
      cta: "Optimize LinkedIn profile",
      to: "/linkedin-optimizer",
      imageClassName: "object-left",
    },
  ] as const;

  const organizationSchema = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "ROZGAR 24X7",
    "url": "https://www.rozgar24x7.com",
    "logo": "https://www.rozgar24x7.com/logo.png",
    "description": "AI-powered resume builder and ATS checker for job seekers in India. Build optimized resumes, analyze ATS compatibility, and get hired faster.",
    "foundingDate": "2024",
    "address": {
      "@type": "PostalAddress",
      "addressLocality": "Bangalore",
      "addressRegion": "Karnataka",
      "addressCountry": "IN"
    },
    "contactPoint": {
      "@type": "ContactPoint",
      "contactType": "customer support",
      "availableLanguage": ["English", "Hindi"],
      "contactOption": "TollFree"
    },
    "sameAs": [
      "https://linkedin.com/company/rozgar24x7",
      "https://twitter.com/rozgar24x7",
      "https://instagram.com/rozgar24x7"
    ]
  };

  const softwareAppSchema = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "ROZGAR 24X7 Resume Builder",
    "description": "AI-powered resume builder with real-time ATS compatibility checker. Build, analyze and optimize resumes for better job applications.",
    "url": "https://www.rozgar24x7.com",
    "applicationCategory": "BusinessApplication",
    "operatingSystem": "Web",
    "offers": {
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "INR",
      "availability": "https://schema.org/InStock"
    },
    "aggregateRating": {
      "@type": "AggregateRating",
      "ratingValue": "4.8",
      "ratingCount": "10000",
      "bestRating": "5",
      "worstRating": "1"
    },
    "author": {
      "@type": "Organization",
      "name": "ROZGAR 24X7"
    }
  };

  const faqSchema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
      {
        "@type": "Question",
        "name": "How does ROZGAR 24X7 ATS Scanner work?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Our ATS scanner replicates logic from major ATS providers like Workday, Lever, and Greenhouse. It analyzes your resume's parse rate, keyword matching, formatting integrity, and structure to give you a 0-100 compatibility score with actionable feedback."
        }
      },
      {
        "@type": "Question",
        "name": "Is ROZGAR 24X7 completely free to use?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes, ROZGAR 24X7 offers a free plan with core resume building and ATS checking features. We also have premium plans with advanced features for job seekers who want additional capabilities like unlimited resume uploads and priority support."
        }
      },
      {
        "@type": "Question",
        "name": "Can I download my resume in different formats?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes, you can download your resume in both PDF and DOCX formats with one click from any plan. This gives you flexibility to use your resume across different job application platforms."
        }
      },
      {
        "@type": "Question",
        "name": "Which ATS systems does ROZGAR 24X7 support?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "We replicate ATS logic from Workday, Lever, Greenhouse, iCIMS, Smart Recruiters, and other major providers used by Google, Amazon, Microsoft, Meta, and top Indian companies like TCS, Infosys, and Flipkart."
        }
      },
      {
        "@type": "Question",
        "name": "Is my resume data secure on ROZGAR 24X7?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes, we use industry-standard encryption (HTTPS SSL/TLS) and secure cloud storage. Your resume data is never shared with third parties and you have full control over your information. We comply with data privacy regulations."
        }
      }
    ]
  };

  const breadcrumbSchema = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      {
        "@type": "ListItem",
        "position": 1,
        "name": "Home",
        "item": "https://www.rozgar24x7.com"
      }
    ]
  };

  return (
    <>
      <SEO
        title="ROZGAR 24X7 – Free AI Resume Builder & ATS Checker | Rozgar24x7 – Get Hired Faster"
        description="ROZGAR 24X7 (Rozgar24x7) - Create a professional resume with AI in minutes. Get instant ATS compatibility score, resume analysis, keyword optimization & expert feedback. Free resume builder for job seekers in India. 50,000+ users. Download PDF/DOCX. No credit card required."
        keywords="rozgar24x7, rozgar 24x7, rozgar, resume builder, ATS checker, resume analyzer, free resume maker, AI resume builder India, resume analysis, ATS compatible resume, resume score checker, resume optimization, professional resume templates, CV builder, how to write resume, resume tips, resume format, job application resume, resume keywords, ATS friendly resume, resume parser, resume quality checker, applicant tracking system, Workday ATS, Lever ATS, Greenhouse ATS, resume for freshers, resume for experienced, online resume maker, resume download PDF, DOCX resume, resume help, improve resume, resume feedback, job search tool, get hired faster, hiring tips, job portal India, naukri, indeed, LinkedIn resume, resume for Google, resume for Amazon, resume for Microsoft, resume for startups, IT resume, MBA resume, resume maker app, best resume builder online, free CV maker, professional CV, resume writing service, career help, job seeker tool, resume optimizer, ATS analyzer"
        url="https://www.rozgar24x7.com/"
        image="https://www.rozgar24x7.com/og-image.png"
        jsonLd={[organizationSchema, softwareAppSchema, faqSchema, breadcrumbSchema]}
      />
    <main
      className="min-h-screen relative overflow-hidden flex flex-col"
      style={{ backgroundColor: "#0F172A" }}
    >
      <Header />

      <div className="flex-1 relative z-10 selection:bg-blue-100 dark:selection:bg-blue-900/30">
        {/* 🔵 SOFT BLUE GLOW BACKGROUND */}
        <div
          className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] rounded-full blur-[160px] -z-10"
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
                  <img 
                    src={`https://api.dicebear.com/9.x/notionists/svg?seed=${i % 2 === 0 ? "Sarah" : "Felix"}${i}`} 
                    alt="User" 
                    className="w-full h-full object-cover" 
                  />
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

        {/* ================= PREMIUM AI HERO SECTION ================= */}
        <div id="features-section">
          <section
            className="relative overflow-hidden py-24 px-6"
            style={{
              background: "linear-gradient(135deg, #051640 0%, #072B63 40%, #0B1E4F 70%, #060D2E 100%)",
            }}
          >
            {/* Floating glow blobs */}
            <div className="absolute top-[-80px] left-[-80px] w-[420px] h-[420px] rounded-full pointer-events-none" style={{ background: "radial-gradient(circle, rgba(24,195,126,0.13) 0%, transparent 70%)", filter: "blur(60px)" }} />
            <div className="absolute bottom-[-100px] right-[-60px] w-[380px] h-[380px] rounded-full pointer-events-none" style={{ background: "radial-gradient(circle, rgba(37,99,235,0.18) 0%, transparent 70%)", filter: "blur(70px)" }} />
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[700px] h-[300px] pointer-events-none" style={{ background: "radial-gradient(ellipse, rgba(37,99,235,0.07) 0%, transparent 70%)", filter: "blur(50px)" }} />

            {/* Floating particles */}
            {[
              { top: "12%", left: "8%", size: 6, color: "rgba(24,195,126,0.6)", delay: "0s" },
              { top: "25%", left: "92%", size: 4, color: "rgba(59,130,246,0.7)", delay: "1.2s" },
              { top: "70%", left: "5%", size: 5, color: "rgba(59,130,246,0.5)", delay: "0.6s" },
              { top: "80%", left: "88%", size: 7, color: "rgba(24,195,126,0.5)", delay: "2s" },
              { top: "45%", left: "96%", size: 3, color: "rgba(255,255,255,0.3)", delay: "1.8s" },
              { top: "60%", left: "2%", size: 4, color: "rgba(255,255,255,0.25)", delay: "0.9s" },
            ].map((p, i) => (
              <div
                key={i}
                className="absolute rounded-full pointer-events-none"
                style={{
                  top: p.top, left: p.left,
                  width: p.size, height: p.size,
                  backgroundColor: p.color,
                  boxShadow: `0 0 ${p.size * 4}px ${p.color}`,
                  animation: `floatParticle 4s ease-in-out infinite`,
                  animationDelay: p.delay,
                }}
              />
            ))}

            <style>{`
              @keyframes floatParticle {
                0%, 100% { transform: translateY(0px); opacity: 0.7; }
                50% { transform: translateY(-14px); opacity: 1; }
              }
              .tab-active {
                background: rgba(255,255,255,0.10);
                border-color: rgba(255,255,255,0.18);
                transform: translateY(-3px);
                box-shadow: 0 8px 32px rgba(0,0,0,0.3), 0 0 0 1px rgba(24,195,126,0.2);
              }
              .tab-inactive:hover {
                background: rgba(255,255,255,0.05);
              }
            `}</style>

            <div className="max-w-7xl mx-auto relative z-10">
              <motion.div
                initial={{ opacity: 0, y: 24 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.6 }}
                className="grid grid-cols-2 md:grid-cols-4 gap-0 mb-0 overflow-hidden rounded-t-[26px] border border-white/8 border-b-0"
                style={{ backgroundColor: "#142A63" }}
              >
                {premiumShowcaseTabs.map((tab, i) => (
                  <button
                    key={i}
                    onClick={() => setActiveAtsTab(i)}
                    className={`relative flex items-center justify-center gap-2 px-4 py-8 text-sm font-semibold transition-all duration-300 md:text-[16px] ${
                      activeAtsTab === i ? "tab-active" : "tab-inactive"
                    }`}
                    style={{
                      color: activeAtsTab === i ? "#FFFFFF" : "rgba(255,255,255,0.72)",
                      backgroundColor: activeAtsTab === i ? "#314D97" : "#162A63",
                      letterSpacing: "0.02em",
                      boxShadow: activeAtsTab === i ? "0 -8px 24px rgba(0,0,0,0.12)" : "none",
                    }}
                  >
                    <span className="hidden lg:inline">{tab.icon}</span>
                    <span className="text-center">{tab.label}</span>
                  </button>
                ))}
              </motion.div>

              <motion.div
                key={activeAtsTab}
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.55, ease: "easeOut" }}
                className="rounded-b-[28px] border border-white/8 border-t-0 px-8 py-12 md:px-12 md:py-16 lg:px-14"
                style={{
                  background: "linear-gradient(180deg, #2C4A97 0%, #203978 100%)",
                }}
              >
                <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-[1.08fr_0.92fr] lg:gap-16">
                  <div className="relative">
                    <div
                      className="overflow-hidden rounded-[10px] border border-black/25 bg-[#0A1739] shadow-[0_24px_70px_rgba(0,0,0,0.4)]"
                    >
                      <div className="aspect-[1.37/0.86] w-full overflow-hidden bg-[#0A1739]">
                        <img
                          src={premiumShowcaseTabs[activeAtsTab].image}
                          alt={premiumShowcaseTabs[activeAtsTab].alt}
                          className={`h-full w-full object-cover ${premiumShowcaseTabs[activeAtsTab].imageClassName}`}
                          loading="lazy"
                        />
                      </div>
                    </div>
                  </div>

                  <div className="mx-auto flex max-w-[650px] flex-col items-center text-center lg:items-center">
                    <h2
                      className="mb-8 text-4xl font-extrabold leading-tight md:text-5xl"
                      style={{ color: "#E6EDF9" }}
                    >
                      {premiumShowcaseTabs[activeAtsTab].title}
                    </h2>
                    <p
                      className="mb-10 text-xl leading-[2] md:text-[22px]"
                      style={{ color: "rgba(232,240,255,0.86)" }}
                    >
                      {premiumShowcaseTabs[activeAtsTab].description}
                    </p>
                    <Link
                      to={premiumShowcaseTabs[activeAtsTab].to}
                      className="inline-flex items-center gap-3 rounded-[14px] px-10 py-5 text-xl font-semibold text-white transition-transform duration-300 hover:-translate-y-0.5"
                      style={{
                        backgroundColor: "#59B884",
                        boxShadow: "0 18px 40px rgba(39, 120, 79, 0.28)",
                      }}
                    >
                      {premiumShowcaseTabs[activeAtsTab].cta}
                      <span className="text-3xl leading-none">»</span>
                    </Link>
                  </div>
                </div>
              </motion.div>
            </div>

            {/* Curved wave bottom */}
            <div className="absolute bottom-0 left-0 right-0 pointer-events-none overflow-hidden leading-none" style={{ height: 80 }}>
              <svg viewBox="0 0 1440 80" preserveAspectRatio="none" className="w-full h-full">
                <path d="M0,40 C360,80 1080,0 1440,40 L1440,80 L0,80 Z" fill="#0F172A" opacity="0.9" />
              </svg>
            </div>
          </section>

          {/* Section: ATS Scanner + Keyword */}
          <section className="py-32" style={{ backgroundColor: "#0F172A" }}>
            <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-16 md:gap-24 items-center mb-40 overflow-hidden">
              <motion.div
                initial={{ opacity: 0, x: -50 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true, margin: "-50px" }}
                transition={{ duration: 0.8, ease: "easeOut" }}
              >
                <h2 className="text-4xl font-extrabold mb-6" style={{ color: "#F8FAFC" }}>
                  ATS Scanner: Know your score before you apply.
                </h2>
                <p className="text-lg font-medium mb-8" style={{ color: "#94A3B8" }}>
                  Our engine replicates the logic used by major ATS providers like Workday and Lever. Get a comprehensive score across formatting, keywords, and structural integrity.
                </p>
                <ul className="space-y-4">
                  {["Instant PDF/Word Parsing", "Visual Heatmap of Missing Skills", "Structural Conflict Detection"].map(item => (
                    <li key={item} className="flex items-center gap-3 font-semibold" style={{ color: "#CBD5E1" }}>
                      <span style={{ color: "#3B82F6" }} className="text-xl">✓</span> {item}
                    </li>
                  ))}
                </ul>
              </motion.div>

              {/* Score Ring Card */}
              <motion.div 
                initial={{ opacity: 0, x: 50 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true, margin: "-50px" }}
                transition={{ duration: 0.8, ease: "easeOut" }}
                className="relative p-12 rounded-[2rem] overflow-hidden" 
                style={{ backgroundColor: "#1E293B", border: "1px solid #334155" }}
              >
                <div className="flex flex-col items-center justify-center w-64 h-64 rounded-full mx-auto shadow-xl relative z-10" style={{ backgroundColor: "#0F172A" }}>
                  <svg className="absolute w-full h-full transform -rotate-90">
                    <circle cx="128" cy="128" fill="transparent" r="100" stroke="currentColor" className="text-slate-700" strokeWidth="12" />
                    <circle cx="128" cy="128" fill="transparent" r="100" stroke="#3B82F6" strokeDasharray="628" strokeDashoffset="81" strokeLinecap="round" strokeWidth="12" />
                  </svg>
                  <div className="absolute flex flex-col items-center">
                    <span className="text-5xl font-extrabold tracking-tighter" style={{ color: "#F8FAFC" }}>
                      87<span className="text-2xl font-light" style={{ color: "#94A3B8" }}>/100</span>
                    </span>
                    <span className="text-[10px] font-bold uppercase tracking-widest mt-1" style={{ color: "#94A3B8" }}>Excellent Score</span>
                  </div>
                </div>
                <div className="mt-12 flex flex-col gap-3 relative z-10">
                  <div className="p-4 rounded-xl shadow-sm flex justify-between items-center" style={{ backgroundColor: "#0F172A", borderLeft: "4px solid #3B82F6" }}>
                    <span className="text-sm font-semibold" style={{ color: "#CBD5E1" }}>Keywords Optimized</span>
                    <span className="font-bold" style={{ color: "#3B82F6" }}>100%</span>
                  </div>
                  <div className="p-4 rounded-xl shadow-sm flex justify-between items-center" style={{ backgroundColor: "#0F172A", borderLeft: "4px solid #3B82F6" }}>
                    <span className="text-sm font-semibold" style={{ color: "#CBD5E1" }}>Formatting Integrity</span>
                    <span className="font-bold" style={{ color: "#3B82F6" }}>72%</span>
                  </div>
                </div>
              </motion.div>
            </div>

            {/* Section: Built for the AI Era */}
            <motion.div 
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className="max-w-6xl mx-auto px-6 mb-40"
            >
              <div className="text-center mb-16">
                <h2 className="text-4xl md:text-5xl font-extrabold mb-6" style={{ color: "#F8FAFC" }}>Built for the AI Era</h2>
                <p className="text-lg font-medium max-w-2xl mx-auto" style={{ color: "#94A3B8" }}>
                  Stop guessing what recruiters want. Our suite of professional tools builds the perfect resume optimized for humans and machines.
                </p>
              </div>
              
              <div className="rounded-[2.5rem] shadow-sm flex flex-col lg:flex-row overflow-hidden" style={{ backgroundColor: "#0F172A", border: "1px solid #334155" }}>
                
                {/* LEFT COLUMN: Accordion */}
                <div className="lg:w-1/2 p-6 md:p-12">
                  <h3 className="text-2xl font-bold mb-8" style={{ color: "#F8FAFC" }}>How the ATS Checker Works</h3>
                  <div className="space-y-2">
                    {[
                      {
                        title: "AI-Powered ATS Scan",
                        icon: <svg className="w-5 h-5" style={{ color: "#3B82F6" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
                        desc: "Upload your resume and get an instant compatibility score against industry-leading ATS systems. We check parse rate, structure, and readability.",
                        bullets: ["Instant 0-100 compatibility score", "Format and structure verification", "Identifies auto-rejection risks"]
                      },
                      {
                        title: "Keyword Match Engine",
                        icon: <svg className="w-5 h-5" style={{ color: "#94A3B8" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" /></svg>,
                        desc: "Our engine maps your resume against the job description to find missing keywords.",
                        bullets: ["Finds missing soft and hard skills", "Context-aware matching", "Keyword density tracking"]
                      },
                      {
                        title: "Actionable Insights",
                        icon: <svg className="w-5 h-5" style={{ color: "#94A3B8" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>,
                        desc: "Get line-by-line feedback on how to improve your bullet points.",
                        bullets: ["Impact-driven suggestions", "Tone and active voice checks", "Grammar and punctuation fixes"]
                      },
                      {
                        title: "Expert Mentor Review",
                        icon: <svg className="w-5 h-5" style={{ color: "#94A3B8" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" /></svg>,
                        desc: "A human expert will review your resume and provide a personalized video teardown.",
                        bullets: ["1-on-1 strategy sessions", "Industry-specific advice", "Final polish and formatting"]
                      }
                    ].map((tab, idx) => (
                      <div 
                        key={idx}
                        onClick={() => setActiveAtsTab(idx)}
                        className={`rounded-2xl p-4 md:p-5 cursor-pointer transition-all duration-300 border ${activeAtsTab === idx ? "shadow-sm border-transparent" : "bg-transparent border-transparent"}`}
                        style={activeAtsTab === idx ? { backgroundColor: "#0F172A", border: "1px solid #334155" } : {}}
                        onMouseEnter={(e) => { if(activeAtsTab !== idx) e.currentTarget.style.backgroundColor = "#1E293B" }}
                        onMouseLeave={(e) => { if(activeAtsTab !== idx) e.currentTarget.style.backgroundColor = "transparent" }}
                      >
                        <div className="flex gap-4">
                          <div className={`mt-1 w-10 h-10 rounded-full flex items-center justify-center shrink-0`} style={{ backgroundColor: activeAtsTab === idx ? "rgba(59,130,246,0.1)" : "#1E293B" }}>
                            {tab.icon}
                          </div>
                          <div className="flex-1 relative">
                            {activeAtsTab === idx && (
                              <div className="absolute -left-[54px] md:-left-[58px] top-2 bottom-0 w-1 rounded-full" style={{ backgroundColor: "#3B82F6" }} />
                            )}
                            <h4 className="text-lg font-bold mt-2 transition-colors" style={{ color: activeAtsTab === idx ? "#F8FAFC" : "#94A3B8" }}>{tab.title}</h4>
                            {activeAtsTab === idx && (
                              <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} className="mt-3 overflow-hidden">
                                <p className="text-sm mb-4 leading-relaxed" style={{ color: "#94A3B8" }}>{tab.desc}</p>
                                <ul className="space-y-3">
                                  {tab.bullets.map((b, i) => (
                                    <li key={i} className="flex items-center gap-3 text-sm font-medium" style={{ color: "#CBD5E1" }}>
                                      <div className="w-5 h-5 rounded-full flex items-center justify-center shrink-0" style={{ border: "1px solid #3B82F6", color: "#3B82F6" }}>
                                        <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>
                                      </div>
                                      {b}
                                    </li>
                                  ))}
                                </ul>
                              </motion.div>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* RIGHT COLUMN: Visualizer */}
                <div className="lg:w-1/2 p-6 md:p-12 relative flex items-center justify-center min-h-[400px] bg-gradient-to-br from-slate-800/50 to-blue-900/20" style={{ borderLeft: "1px solid #334155" }}>
                  
                  {/* Visual content based on active tab */}
                  <motion.div
                    key={activeAtsTab}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ duration: 0.4 }}
                    className="w-full max-w-md"
                  >
                    {activeAtsTab === 0 && (
                      <div className="bg-slate-800 rounded-3xl p-8 shadow-xl relative border border-slate-700">
                        <div className="absolute -top-3 -right-3 text-white text-[13px] font-bold px-4 py-1.5 rounded-[20px] shadow-md flex items-center gap-1.5" style={{ backgroundColor: "#3B82F6" }}>
                          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}><path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
                          Live Analysis
                        </div>
                        
                        <div className="flex flex-col items-center mb-6 mt-6">
                          <div className="relative w-56 h-32 mb-2 flex justify-center">
                            <svg viewBox="0 0 200 100" className="w-full h-full overflow-visible">
                              <path 
                                d="M 20 100 A 80 80 0 0 1 180 100" 
                                fill="none" 
                                stroke="#1E293B" 
                                strokeWidth="16" 
                                strokeLinecap="butt"
                              />
                              <motion.path 
                                d="M 20 100 A 80 80 0 0 1 180 100" 
                                fill="none" 
                                stroke="#3B82F6" 
                                strokeWidth="16" 
                                strokeLinecap="butt"
                                strokeDasharray="251.327"
                                initial={{ strokeDashoffset: 251.327 }}
                                animate={{ strokeDashoffset: 251.327 * (1 - 0.92) }}
                                transition={{ duration: 1.5, ease: "easeOut", delay: 0.2 }}
                              />
                            </svg>
                            <div className="absolute bottom-0 left-1/2 -translate-x-1/2 flex flex-col items-center pb-0">
                              <span className="text-6xl font-extrabold tracking-tight" style={{ color: "#3B82F6" }}>92</span>
                              <span className="text-[11px] font-bold tracking-widest mt-1" style={{ color: "#94a3b8" }}>SCORE</span>
                            </div>
                          </div>
                          <h4 className="text-[22px] font-bold text-white mt-4">Excellent!</h4>
                          <p className="text-[15px] font-medium text-center text-slate-400 mt-2 max-w-[280px]">Your resume is highly optimized. Minor tweaks can push it to a perfect score.</p>
                        </div>

                        <div className="bg-slate-900/50 rounded-[1.5rem] p-6 border border-slate-700 mt-8">
                          <div className="flex justify-between items-end mb-3">
                            <span className="text-[15px] font-extrabold text-slate-300">ATS Parse Rate</span>
                            <span className="text-[15px] font-bold" style={{ color: "#3B82F6" }}>100%</span>
                          </div>
                          <div className="h-2.5 w-full bg-slate-700 rounded-full overflow-hidden mb-4">
                            <motion.div 
                              className="h-full rounded-full" 
                              style={{ backgroundColor: "#3B82F6" }}
                              initial={{ width: 0 }}
                              animate={{ width: "100%" }}
                              transition={{ duration: 1.5, ease: "easeOut", delay: 0.4 }}
                            />
                          </div>
                          <p className="text-[12px] font-medium text-slate-400">Successfully parsed by industry-leading ATS.</p>
                        </div>
                      </div>
                    )}

                    {activeAtsTab === 1 && (
                      <div className="bg-slate-800 rounded-3xl p-6 shadow-xl relative border border-slate-700">
                        <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-700">
                           <span className="text-sm font-bold text-white">Job Description Matching</span>
                           <span className="bg-blue-900/30 text-blue-400 border border-blue-800 text-xs font-bold px-2 py-1 rounded">Scanning...</span>
                        </div>
                        <div className="space-y-6">
                          <div>
                            <span className="text-[11px] uppercase font-bold text-slate-400 block mb-3">Hard Skills Found</span>
                            <div className="flex flex-wrap gap-2">
                              {["React.js", "TypeScript", "Node.js", "GraphQL"].map(skill => (
                                <span key={skill} className="bg-blue-900/30 text-blue-300 border border-blue-800 px-2.5 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5">
                                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>
                                  {skill}
                                </span>
                              ))}
                            </div>
                          </div>
                          <div>
                            <span className="text-[11px] uppercase font-bold text-slate-400 block mb-3">Missing Skills</span>
                            <div className="flex flex-wrap gap-2">
                              {["AWS", "Docker", "System Design"].map(skill => (
                                <span key={skill} className="bg-red-900/30 text-red-400 border border-red-800 px-2.5 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5">
                                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" /></svg>
                                  {skill}
                                </span>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    )}

                    {activeAtsTab === 2 && (
                      <div className="bg-slate-800 rounded-3xl p-6 shadow-xl relative border border-slate-700">
                        <div className="flex items-center gap-3 mb-6">
                          <div className="w-10 h-10 rounded-full bg-amber-900/30 border border-amber-800 text-amber-500 flex items-center justify-center">
                            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>
                          </div>
                          <div>
                            <h4 className="text-sm font-bold text-white">Weak Action Verb Detected</h4>
                            <p className="text-[11px] font-medium text-slate-400">Experience Section</p>
                          </div>
                        </div>
                        <div className="bg-red-900/10 p-4 rounded-xl border border-red-900/30 mb-4 relative line-through text-slate-400 text-sm leading-relaxed">
                          "Helped with managing the engineering team and doing code reviews."
                        </div>
                        <div className="flex justify-center mb-4">
                          <svg className="w-6 h-6 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M19 14l-7 7m0 0l-7-7m7 7V3" /></svg>
                        </div>
                        <div className="bg-blue-900/10 p-4 rounded-xl border border-blue-900/30 text-slate-200 text-sm font-medium leading-relaxed">
                          "Directed a cross-functional engineering team, establishing rigorous code review protocols that reduced bug rates by 25%."
                        </div>
                      </div>
                    )}

                    {activeAtsTab === 3 && (
                      <div className="bg-slate-800 rounded-3xl overflow-hidden shadow-xl relative border border-slate-700">
                        <div className="h-32 bg-slate-700 relative">
                          <img src="https://images.unsplash.com/photo-1552664730-d307ca884978?auto=format&fit=crop&q=80&w=400&h=200" alt="Mentor" className="w-full h-full object-cover opacity-80" />
                          <div className="absolute inset-0 flex items-center justify-center">
                             <div className="w-14 h-14 bg-white/10 border border-white/20 rounded-full flex items-center justify-center shadow-lg backdrop-blur-md cursor-pointer hover:scale-110 transition-transform">
                               <svg className="w-6 h-6 text-white ml-1" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z" /></svg>
                             </div>
                          </div>
                        </div>
                        <div className="p-8 pt-10 relative text-center">
                          <div className="w-20 h-20 rounded-full border-4 border-slate-800 overflow-hidden absolute -top-10 left-1/2 -translate-x-1/2 shadow-sm" style={{ backgroundColor: "#1E293B" }}>
                            <img src="https://api.dicebear.com/9.x/notionists/svg?seed=Sarah" alt="Sarah" className="w-full h-full object-cover" />
                          </div>
                          <h4 className="text-lg font-bold text-white mb-1">Sarah Jenkins</h4>
                          <p className="text-xs font-bold text-blue-400 uppercase tracking-widest mb-4">Senior Recruiter @ TechCorp</p>
                          <p className="text-sm text-slate-400 italic font-medium leading-relaxed">"I'll walk you through exactly what hiring managers in your industry are looking for, line by line."</p>
                        </div>
                      </div>
                    )}

                  </motion.div>
                </div>

              </div>
            </motion.div>

            {/* Keyword Injection Engine */}
            <div className="py-32 rounded-[3rem] mx-4 md:mx-10" style={{ backgroundColor: "#1E293B" }}>
              <div className="max-w-6xl mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-16 md:gap-24 items-center overflow-hidden">
                <motion.div 
                  initial={{ opacity: 0, x: -50 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: "-50px" }}
                  transition={{ duration: 0.8, ease: "easeOut" }}
                  className="order-2 md:order-1 p-8 rounded-2xl shadow-xl" 
                  style={{ backgroundColor: "#0F172A", border: "1px solid #334155" }}
                >
                  <div className="flex items-center gap-4 mb-8 pb-4" style={{ borderBottom: "1px solid #334155" }}>
                    <div className="w-3 h-3 rounded-full bg-red-500" />
                    <div className="w-3 h-3 rounded-full bg-amber-500" />
                    <div className="w-3 h-3 rounded-full bg-green-500" />
                    <span className="text-xs font-mono ml-auto" style={{ color: "#94A3B8" }}>Keyword_Analysis.json</span>
                  </div>
                  <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-4">
                      <h4 className="text-[10px] uppercase font-bold tracking-widest" style={{ color: "#94A3B8" }}>Required Skills</h4>
                      {["React.js", "Product Strategy", "Editorial Design"].map(s => (
                        <div key={s} className="p-3 rounded-lg text-xs font-mono" style={{ backgroundColor: "#1E293B", border: "1px solid #334155", color: "#CBD5E1" }}>{s}</div>
                      ))}
                    </div>
                    <div className="space-y-4">
                      <h4 className="text-[10px] uppercase font-bold tracking-widest" style={{ color: "#94A3B8" }}>Matches Found</h4>
                      <div className="p-3 rounded-lg text-xs font-mono flex items-center gap-2" style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6", border: "1px solid rgba(37,99,235,0.2)" }}>✓ React.js</div>
                      <div className="p-3 rounded-lg text-xs font-mono flex items-center gap-2" style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6", border: "1px solid rgba(37,99,235,0.2)" }}>✓ Product Strategy</div>
                      <div className="p-3 rounded-lg text-xs font-mono flex items-center gap-2" style={{ backgroundColor: "rgba(239,68,68,0.1)", color: "#EF4444", border: "1px solid rgba(239,68,68,0.2)" }}>✕ Editorial Design</div>
                    </div>
                  </div>
                </motion.div>
                <motion.div 
                  initial={{ opacity: 0, x: 50 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: "-50px" }}
                  transition={{ duration: 0.8, ease: "easeOut" }}
                  className="order-1 md:order-2"
                >
                  <h2 className="text-4xl font-extrabold mb-6" style={{ color: "#F8FAFC" }}>Precision Keyword Injection Engine.</h2>
                  <p className="text-lg font-medium" style={{ color: "#94A3B8" }}>
                    Stop guessing which words matter. Our AI parses job descriptions in real-time to identify the core competencies companies are filtering for, then suggests the perfect placement within your profile.
                  </p>
                </motion.div>
              </div>
            </div>


          </section>

          {/* Section: Stats Strip */}
          <section className="py-24 border-y" style={{ backgroundColor: "#1E293B", borderColor: "#334155" }}>
            <motion.div 
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className="max-w-7xl mx-auto px-6 grid grid-cols-2 md:grid-cols-4 gap-12 text-center"
            >
              {[
                { value: "50,000+", label: "Active Users" },
                { value: "3.2x",    label: "Interview Lift" },
                { value: "94%",     label: "Success Rate" },
                { value: "< 5 min", label: "Prep Time" },
              ].map(stat => (
                <div key={stat.label} className="space-y-2">
                  <h4 className="text-5xl font-extrabold font-display" style={{ color: "#3B82F6" }}>{stat.value}</h4>
                  <p className="text-xs font-bold uppercase tracking-widest text-slate-400">{stat.label}</p>
                </div>
              ))}
            </motion.div>
          </section>

          {/* Section: Reviews */}
          <section className="py-32 overflow-hidden relative" style={{ backgroundColor: "#1E293B" }}>
            <motion.div 
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className="max-w-7xl mx-auto px-6 mb-20 text-center"
            >
              <div className="text-center mb-20">
                <h2 className="text-4xl font-extrabold" style={{ color: "#F8FAFC" }}>Join 50k+ Successful Professionals</h2>
              </div>
              <div className="relative flex overflow-hidden w-full py-4 group">
                <motion.div
                  className="flex shrink-0 gap-8 w-max group-hover:[animation-play-state:paused]"
                  animate={{ x: ["-50%", "0%"] }}
                  transition={{ ease: "linear", duration: 30, repeat: Infinity }}
                >
                  {[
                    { name: "Dhanush", date: "24th Jan, 2025", rating: 5, text: "Helped me align my resume with my target roles. The suggestions were practical and easy to implement.", gender: "male" },
                    { name: "Smita", date: "2nd Dec, 2025", rating: 5, text: "Got detailed insights on what was missing in my resume. The recommendations were exactly what I needed.", gender: "female" },
                    { name: "Gaurav", date: "7th Nov, 2024", rating: 5, text: "Provided a clear roadmap to improve my resume and increase my chances of getting shortlisted.", gender: "male" },
                    { name: "Ravindra", date: "4th Feb, 2026", rating: 5, text: "My resume finally matches job requirements clearly. The ATS insights helped me fix gaps I didn’t even notice before.", gender: "male" },
                    { name: "Vikas", date: "11th Jan, 2026", rating: 5, text: "Gave me a clear understanding of what recruiters actually expect and how to align my resume accordingly.", gender: "male" },
                    { name: "Akshay", date: "19th Dec, 2024", rating: 5, text: "The step-by-step improvements made my resume more structured and ATS-friendly. Super useful guidance.", gender: "male" },
                    { name: "Suman", date: "10th Jan, 2026", rating: 5, text: "Clear and actionable feedback. I now know how to improve my resume for better shortlisting chances.", gender: "female" },
                    { name: "Anonymous", date: "23rd Jun, 2025", rating: 5, text: "Quick and insightful analysis. Helped me optimize my resume for ATS screening.", gender: "male" },
                    { name: "Sriram", date: "29th Nov, 2025", rating: 5, text: "The resume analysis was detailed and helped me refine important sections for better visibility.", gender: "male" },
                    { name: "Kalpesh", date: "31st Jan, 2025", rating: 5, text: "Helped me tailor my resume for specific roles and improve keyword matching significantly.", gender: "male" },
                    { name: "Anandini", date: "9th Dec, 2025", rating: 5, text: "Now I can clearly see the gaps in my resume and how to fix them. Very helpful insights.", gender: "female" },
                    { name: "Dhanush", date: "24th Jan, 2025", rating: 5, text: "Helped me align my resume with my target roles. The suggestions were practical and easy to implement.", gender: "male" },
                    { name: "Smita", date: "2nd Dec, 2025", rating: 5, text: "Got detailed insights on what was missing in my resume. The recommendations were exactly what I needed.", gender: "female" }
                  ].map((review, i) => (
                    <div
                      key={i}
                      className="p-8 rounded-2xl shadow-sm hover:shadow-xl transition-all w-[350px] shrink-0"
                      style={{ backgroundColor: "#0F172A", border: "1px solid #334155" }}
                    >
                      <div className="flex items-center gap-4 mb-6">
                        <div className="w-12 h-12 rounded-[25%] flex items-center justify-center font-bold overflow-hidden" style={{ backgroundColor: "#1E293B", color: "#94A3B8" }}>
                          <img 
                            src={`https://api.dicebear.com/9.x/notionists/svg?seed=${review.gender === "female" ? "Sarah" : "Felix"}${review.name}`} 
                            alt={review.name} 
                            className="w-full h-full object-cover" 
                          />
                        </div>
                        <div>
                          <h4 className="font-bold text-sm" style={{ color: "#F8FAFC" }}>{review.name}</h4>
                          <div className="flex text-amber-400 text-sm">{"★".repeat(review.rating)}</div>
                        </div>
                      </div>
                      <p className="text-sm mb-6 italic leading-relaxed" style={{ color: "#94A3B8" }}>"{review.text}"</p>
                      <span className="text-[10px] font-bold px-3 py-1.5 rounded-full uppercase" style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6" }}>
                        {review.date}
                      </span>
                    </div>
                  ))}
                </motion.div>
              </div>
            </motion.div>
          </section>

          {/* Section: With You At Every Step */}
          <section className="py-32" style={{ backgroundColor: "#0F172A" }}>
            <motion.div 
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className="max-w-6xl mx-auto px-6"
            >
              <div className="text-center mb-24">
                <h2 className="text-4xl md:text-5xl font-extrabold mb-6" style={{ color: "#F8FAFC" }}>With You at Every Step of Your Job Search</h2>
                <p className="text-lg font-medium max-w-3xl mx-auto" style={{ color: "#94A3B8" }}>
                  From first draft to final offer — ROZGAR 24X7 guides you through the entire process with smart tools, instant feedback, and unwavering support.
                </p>
              </div>

              <div className="space-y-12 relative before:absolute before:inset-0 before:ml-5 md:before:mx-auto md:before:translate-x-0 before:h-full before:w-1 before:bg-gradient-to-b before:from-blue-500 before:via-indigo-400 before:to-indigo-500">
                {[
                  {
                    phase: "Assessment Phase",
                    title: "Discover your true market value",
                    desc: "Before you apply, we analyze your career trajectory, skill set, and past achievements to identify the roles where you naturally stand out.",
                    bullets: ["Identify hidden skill gaps", "Market-driven role recommendations", "Strengths and weaknesses analysis", "Tailored strategy for next steps"]
                  },
                  {
                    phase: "AI Crafting Phase",
                    title: "Leave the proofreading and phrasing to AI",
                    desc: "Our smart assistant rewrites your bullet points to sound more professional, impactful, and tailored to passing strict ATS algorithms without losing your authentic voice.",
                    bullets: ["Action verb optimization", "Grammar and typo elimination", "Cliché removal and restructuring", "Metric-driven impact phrasing"]
                  },
                  {
                    phase: "Tailoring Phase",
                    title: "Tailor your resume in a single click",
                    desc: "Paste the specific job description, and our assistant instantly maps the required keywords to your experience, ensuring a high match rate before you even apply.",
                    bullets: ["Missing keyword insertion", "Automated alignment of titles", "Hidden ATS criteria checks", "Real-time score preview"]
                  },
                  {
                    phase: "Review Phase",
                    title: "Review like a Senior Recruiter",
                    desc: "Get an unbiased, hyper-detailed critique of your resume to spot subtle formatting errors, fluff, or missing sections that might deter hiring managers.",
                    bullets: ["Pinpoint structural and visual flaws", "Identify cliché buzzwords for removal", "Actionable suggestions to improve readability", "Consistency checks across formatting"]
                  },
                  {
                    phase: "Final Polish Phase",
                    title: "Stand out with 20+ pristine sections",
                    desc: "Visual appeal matters. Present your meticulously crafted story using field-tested designs that guide the recruiter's eye straight to your biggest wins.",
                    bullets: ["Optimized readability layouts", "ATS-friendly parsable designs", "Multiple industry-standard templates", "1-Click download in PDF or DOCX"]
                  },
                  {
                    phase: "Success Phase",
                    title: "Launch your application with confidence",
                    desc: "Your highest-performing resume is ready. Download it, start applying, and manage your job hunting process while we stay with you mapping your progress to success.",
                    bullets: ["Save multiple versions of your resume", "Fast duplicate-and-edit workflows", "Unlimited multi-format downloads", "Application success tracking metrics"]
                  }
                ].map((step, i) => (
                  <div key={i} className={`relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group`}>
                    <div className="absolute left-5 md:left-1/2 w-6 h-6 rounded-full border-4 shadow-md transform -translate-x-1/2 z-10 transition-transform duration-300 group-hover:scale-125" style={{ backgroundColor: "#0F172A", borderColor: "#3B82F6" }} />
                    
                    <div className="w-full md:w-[45%] pl-12 md:pl-0">
                      <div className="p-8 rounded-3xl shadow-sm hover:shadow-xl transition-all h-full" style={{ backgroundColor: "#1E293B", border: "1px solid #334155" }}>
                        <span className="text-xs font-bold uppercase tracking-widest px-3 py-1.5 rounded-full inline-block mb-4" style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6" }}>{step.phase}</span>
                        <h3 className="text-2xl font-bold mb-4" style={{ color: "#F8FAFC" }}>{step.title}</h3>
                        <p className="font-medium mb-6 leading-relaxed" style={{ color: "#94A3B8" }}>{step.desc}</p>
                        <ul className="space-y-3">
                          {step.bullets.map((b, idx) => (
                            <li key={idx} className="flex items-start gap-3 text-sm font-semibold" style={{ color: "#CBD5E1" }}>
                              <svg className="w-4 h-4 mt-0.5 shrink-0" style={{ color: "#3B82F6" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>
                              {b}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </section>

          {/* Section: FAQ */}
          <section className="py-32" style={{ backgroundColor: "#0F172A" }}>
            <motion.div 
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.8, ease: "easeOut" }}
              className="max-w-3xl mx-auto px-6"
            >
              <h2 className="text-4xl font-extrabold text-center mb-16" style={{ color: "#F8FAFC" }}>Frequently Asked Questions</h2>
              <div className="space-y-4">
                {[
                  { q: "How does the AI ATS Scanner work?",  a: "Our scanner uses natural language processing (NLP) to mirror the exact logic used by top-tier Applicant Tracking Systems like Greenhouse, Workday, and Lever." },
                  { q: "Can I export my resume to PDF?",     a: "Yes, all templates are optimized for standard PDF exports that maintain 100% readability for both human recruiters and digital scanners." },
                  { q: "Is my data secure?",                 a: "We use bank-grade encryption and do not sell your personal data to third-party recruiters without your explicit consent." },
                ].map((faq, i) => (
                  <details key={i} className="group rounded-2xl p-6 cursor-pointer" style={{ backgroundColor: "#1E293B", border: "1px solid #334155" }}>
                    <summary
                      className="flex justify-between items-center font-bold text-lg list-none"
                      style={{ color: "#F8FAFC" }}
                    >
                      {faq.q}
                      <span className="text-2xl group-open:rotate-45 transition-transform" style={{ color: "#3B82F6" }}>+</span>
                    </summary>
                    <p className="mt-4 leading-relaxed font-medium" style={{ color: "#94A3B8" }}>
                      {faq.a}
                    </p>
                  </details>
                ))}
              </div>
            </motion.div>
          </section>

          {/* Section: Final CTA */}
          <section className="py-32 flex flex-col items-center text-center px-6 relative overflow-hidden" style={{ backgroundColor: "#0F172A" }}>
            {/* Subtle glow instead of gradient */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full blur-[120px] pointer-events-none" style={{ backgroundColor: "rgba(37,99,235,0.03)" }} />
            
            <h2 className="text-4xl md:text-[44px] font-medium mb-10 max-w-2xl relative z-10" style={{ color: "#FFFFFF", lineHeight: "1.3" }}>
              Your Dream Job Is One Resume Away
            </h2>
            
            <div className="flex flex-col md:flex-row gap-4 relative z-10">
              <Link
                to="/ats-analysis"
                className="px-8 py-3.5 rounded-full font-semibold text-[15px] transition-all hover:scale-105"
                style={{
                  backgroundColor: "#2563EB",
                  color: "#FFFFFF",
                }}
                onMouseEnter={e => e.currentTarget.style.backgroundColor = "#1D4ED8"}
                onMouseLeave={e => e.currentTarget.style.backgroundColor = "#2563EB"}
              >
                Analyze My Resume
              </Link>
              <Link
                to="/pricing"
                className="px-8 py-3.5 rounded-full font-semibold text-[15px] transition-colors border"
                style={{ borderColor: "rgba(255,255,255,0.2)", color: "#FFFFFF" }}
                onMouseEnter={e => e.currentTarget.style.backgroundColor = "rgba(255,255,255,0.05)"}
                onMouseLeave={e => e.currentTarget.style.backgroundColor = "transparent"}
              >
                View Pricing
              </Link>
            </div>
          </section>
        </div>
      </div>

      <Footer />
    </main>
    </>
  );
}
