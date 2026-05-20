"use client"

import { motion } from "framer-motion"
import { Header } from "@/components/ui/header-1"
import { Footer } from "@/components/layout/Footer"
import SEO from "@/components/SEO"
import { Users, Target, Zap, Shield, Sparkles } from "lucide-react"

export default function AboutPage() {
  const teamValues = [
    {
      icon: <Target className="w-6 h-6 text-blue-400 drop-shadow-[0_0_8px_rgba(96,165,250,0.5)]" />,
      title: "Our Mission",
      description: "To empower job seekers with AI-driven insights that make their resumes stand out, helping them land their dream jobs faster."
    },
    {
      icon: <Zap className="w-6 h-6 text-teal-400 drop-shadow-[0_0_8px_rgba(45,212,191,0.5)]" />,
      title: "Innovation First",
      description: "We leverage cutting-edge AI and natural language processing to ensure your resume beats Applicant Tracking Systems every time."
    },
    {
      icon: <Shield className="w-6 h-6 text-indigo-400 drop-shadow-[0_0_8px_rgba(129,140,248,0.5)]" />,
      title: "Data Privacy",
      description: "Your career data is sensitive. We use industry-leading encryption and never share your personal information with third parties."
    },
    {
      icon: <Users className="w-6 h-6 text-purple-400 drop-shadow-[0_0_8px_rgba(192,132,252,0.5)]" />,
      title: "Community Driven",
      description: "We are built by recruiters, for job seekers. Our algorithms are constantly updated based on real-world hiring trends."
    }
  ]

  const organizationSchema = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "ROZGAR 24X7",
    "url": "https://www.rozgar24x7.com",
    "logo": "https://www.rozgar24x7.com/logo.png",
    "description": "AI-powered resume builder and ATS checker helping Indian job seekers get hired faster.",
    "foundingDate": "2024",
    "address": {
      "@type": "PostalAddress",
      "addressLocality": "Bangalore",
      "addressRegion": "Karnataka",
      "addressCountry": "IN"
    },
    "sameAs": [
      "https://linkedin.com/company/rozgar24x7",
      "https://twitter.com/rozgar24x7",
      "https://instagram.com/rozgar24x7"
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
      },
      {
        "@type": "ListItem",
        "position": 2,
        "name": "About",
        "item": "https://www.rozgar24x7.com/about"
      }
    ]
  };

  return (
    <>
      <SEO
        title="About ROZGAR 24X7 – Free AI Resume Builder & ATS Checker | Rozgar24x7 India"
        description="Learn about ROZGAR 24X7 (Rozgar24x7) - the leading AI-powered resume builder and ATS checker for Indian job seekers. We help you beat ATS systems, optimize resumes, and land your dream job. Join 50,000+ successful candidates on rozgar24x7."
        keywords="rozgar24x7, rozgar 24x7, about rozgar24x7, AI resume builder India, ATS checker tool, resume optimization platform, job seeker platform India, career tools, job portal India, resume analyzer, hiring innovation, ATS compatible resumes, professional resume templates, resume builder startup, best resume builder India, free resume tools"
        url="https://www.rozgar24x7.com/about"
        image="https://www.rozgar24x7.com/og-image.png"
        jsonLd={[organizationSchema, breadcrumbSchema]}
      />
    <main className="relative min-h-screen bg-[#0F172A] text-white flex flex-col selection:bg-teal-500/30">
      {/* Background Elements */}
      <div className="absolute inset-0 z-0 pointer-events-none overflow-hidden">
        <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-[0.03] mix-blend-overlay pointer-events-none" />
        <div className="absolute top-[10%] left-[-5%] w-[500px] h-[500px] bg-blue-500/10 blur-[120px] rounded-full animate-blob pointer-events-none" />
        <div className="absolute top-[30%] right-[-10%] w-[400px] h-[400px] bg-teal-500/10 blur-[120px] rounded-full animate-blob animation-delay-2000 pointer-events-none" />
        <div className="absolute bottom-[-10%] left-[20%] w-[600px] h-[600px] bg-cyan-500/10 blur-[150px] rounded-full animate-blob animation-delay-4000 pointer-events-none" />
      </div>

      <Header />
      <div className="h-10 relative z-10 flex-none" />

      <div className="flex-1 container px-6 mx-auto py-24 relative z-20">
        <div className="max-w-6xl mx-auto">
          
          {/* Header Section */}
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center mb-20"
          >
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-teal-500/20 text-teal-300 text-sm font-medium mb-6 border border-teal-500/30">
              <Sparkles className="w-4 h-4" /> Discover Our Story
            </div>
            <h1 className="text-5xl md:text-6xl font-extrabold tracking-tight mb-6 leading-tight text-white">
              Revolutionizing the Way <br className="hidden md:block" />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-teal-500">You Find Jobs</span>
            </h1>
            <p className="text-xl text-white dark:text-white/70 text-white/70 leading-relaxed max-w-3xl mx-auto">
              At Rozgar 24x7, we believe that a great candidate should never be held back by a poorly formatted resume. We're bridging the gap between talent and opportunity.
            </p>
          </motion.div>

          {/* Story Section */}
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white/5 backdrop-blur-xl rounded-3xl border border-white/10 p-8 md:p-12 mb-24 shadow-[0_8px_32px_rgba(0,0,0,0.1)] hover:shadow-[0_8px_32px_rgba(45,212,191,0.05)] transition-all duration-300 max-w-4xl mx-auto"
          >
            <div className="space-y-6 text-white dark:text-white/70 text-white/70 text-lg leading-relaxed">
              <p>
                The job market is evolving faster than ever. Every day, thousands of highly qualified candidates are automatically rejected by Applicant Tracking Systems (ATS) simply because their resumes lack the right keywords or use incompatible formatting.
              </p>
              <p>
                We started <strong className="text-white">Rozgar 24x7</strong> with a simple mission: to level the playing field. By combining deep industry expertise with advanced AI technology, we've built a platform that instantly analyzes your resume against real-world job descriptions.
              </p>
              <p>
                Whether you're a recent graduate or a seasoned executive, our tools give you the actionable feedback you need to optimize your application, pass the screening bots, and get your resume into the hands of a human recruiter.
              </p>
            </div>
          </motion.div>

          {/* Values Section */}
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <h2 className="text-4xl font-extrabold text-center mb-12 text-white">What Drives Us</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {teamValues.map((value, idx) => (
                <div key={idx} className="bg-white/5 backdrop-blur-lg rounded-2xl border border-white/10 p-8 shadow-lg hover:shadow-[0_0_30px_rgba(45,212,191,0.1)] hover:scale-[1.02] hover:border-teal-400/50 transition-all duration-300 group">
                  <div className="w-14 h-14 rounded-2xl bg-white/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300 border border-white/5 shadow-inner">
                    {value.icon}
                  </div>
                  <h3 className="text-xl font-bold text-white mb-3">{value.title}</h3>
                  <p className="text-white dark:text-white/60 text-white/60 leading-relaxed text-sm">
                    {value.description}
                  </p>
                </div>
              ))}
            </div>
          </motion.div>

        </div>
      </div>

      <Footer />
    </main>
    </>
  )
}
