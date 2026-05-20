"use client"

import React, { useState, useEffect } from "react";
import { Header } from "@/components/ui/header-1";
import { Footer } from "@/components/layout/Footer";
import SEO from "@/components/SEO";
import { motion } from "framer-motion";

const CheckIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-5 h-5">
    <path strokeLinecap="round" strokeLinejoin="round" d="M11.48 3.499a.562.562 0 0 1 1.04 0l2.125 5.111a.563.563 0 0 0 .475.345l5.518.442c.499.04.701.663.321.988l-4.204 3.602a.563.563 0 0 0-.182.557l1.285 5.385a.562.562 0 0 1-.84.61l-4.725-2.885a.562.562 0 0 0-.586 0L6.982 20.54a.562.562 0 0 1-.84-.61l1.285-5.386a.562.562 0 0 0-.182-.557l-4.204-3.602a.562.562 0 0 1 .321-.988l5.518-.442a.563.563 0 0 0 .475-.345L11.48 3.5Z" />
  </svg>
);

const FeatureItem = ({ text, bold }: { text: string, bold?: boolean }) => (
  <li className="flex items-start gap-3">
    <div className="mt-0.5" style={{ color: "#3B82F6" }}>
      <CheckIcon />
    </div>
    <span
      className="text-[15px] font-medium"
      style={{ color: bold ? "#F8FAFC" : "#CBD5E1", fontWeight: bold ? 700 : 500 }}
    >
      {text}
    </span>
  </li>
);

const BuyButton = ({ onClick }: { onClick: () => void }) => (
  <button
    className="w-full py-4 rounded-xl text-white font-bold text-lg transition-all hover:scale-[1.02] hover:-translate-y-0.5"
    style={{
      backgroundColor: "#2563EB",
      boxShadow: "0 10px 30px -8px rgba(37,99,235,0.35)",
    }}
    onMouseEnter={e => e.currentTarget.style.backgroundColor = "#1D4ED8"}
    onMouseLeave={e => e.currentTarget.style.backgroundColor = "#2563EB"}
    onClick={onClick}
  >
    Buy Now
  </button>
);

export default function PricingPage() {
  const [resumeCount, setResumeCount] = useState(2);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  const increment = () => setResumeCount((prev) => prev + 1);
  const decrement = () => setResumeCount((prev) => (prev > 1 ? prev - 1 : 1));

  const handleCheckout = (plan: string, price: number, extraDetails: string = "") => {
    const text = `Hello, I am interested in purchasing the ₹${price} ${plan} Plan${extraDetails ? " " + extraDetails : ""}.\n\nName: \nPhone Number: \n\nPlease assist me with the payment details and further process.`;
    window.open(`https://wa.me/918989973328?text=${encodeURIComponent(text)}`, "_blank");
  };

  const proMaxPrice = Math.round((resumeCount * 800) * (1 - Math.min((resumeCount - 1) * 0.1, 0.5)));

  const pricingSchema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
      {
        "@type": "Question",
        "name": "What's included in the free plan?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "The free plan includes core resume building features, ATS compatibility checking, and basic template access. Perfect for getting started with ROZGAR 24X7."
        }
      },
      {
        "@type": "Question",
        "name": "Can I upgrade or downgrade my plan anytime?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes! You can upgrade or downgrade your plan anytime. Changes take effect immediately on your next billing cycle."
        }
      },
      {
        "@type": "Question",
        "name": "Is there a money-back guarantee?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes, we offer a 7-day money-back guarantee on all premium plans. If you're not satisfied, we'll refund your purchase completely."
        }
      },
      {
        "@type": "Question",
        "name": "Do you offer discounts for students?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Yes! Students get 50% off any plan. Just verify your student email during signup to access the discount."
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
      },
      {
        "@type": "ListItem",
        "position": 2,
        "name": "Pricing",
        "item": "https://www.rozgar24x7.com/pricing"
      }
    ]
  };

  return (
    <>
      <SEO
        title="Pricing Plans – Affordable Resume Builder & ATS Checker | Rozgar24x7"
        description="Affordable pricing for ROZGAR 24X7 (Rozgar24x7) resume builder and ATS checker. Free plan includes all basic features. Premium plans start at ₹500. Expert mentor calls, priority support, and more. No hidden charges. Start free on rozgar24x7."
        keywords="rozgar24x7 pricing, rozgar24x7, rozgar 24x7, resume builder pricing India, free resume maker, resume service cost, ATS checker free, resume builder subscription, cheap resume writing service, affordable CV maker India, premium resume builder, resume builder plans, resume service pricing, job seeker budget, affordable ATS checker, free resume tools, resume builder cost, paid resume service, professional resume package"
        url="https://www.rozgar24x7.com/pricing"
        image="https://www.rozgar24x7.com/og-pricing.png"
        jsonLd={[pricingSchema, breadcrumbSchema]}
      />
    <main className="min-h-screen flex flex-col" style={{ backgroundColor: "#0F172A" }}>
      <Header />
      
      <div className="flex-1 pt-12 md:pt-16 pb-24 relative overflow-hidden" style={{ backgroundColor: "#0F172A" }}>

        {/* Soft background glow */}
        <div
          className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[800px] h-[600px] rounded-full blur-[120px] -z-10"
          style={{ backgroundColor: "rgba(37,99,235,0.05)" }}
        />

        <div className="max-w-7xl mx-auto px-6 relative z-10">

          {/* Header */}
          <div className="text-center mb-16">
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-semibold mb-6"
              style={{ backgroundColor: "rgba(37,99,235,0.08)", color: "#3B82F6" }}
            >
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-4 h-4">
                <path fillRule="evenodd" d="M9 4.5a.75.75 0 0 1 .721.544l.813 2.846a3.75 3.75 0 0 0 2.576 2.576l2.846.813a.75.75 0 0 1 0 1.442l-2.846.813a3.75 3.75 0 0 0-2.576 2.576l-.813 2.846a.75.75 0 0 1-1.442 0l-.813-2.846a3.75 3.75 0 0 0-2.576-2.576l-2.846-.813a.75.75 0 0 1 0-1.442l2.846-.813A3.75 3.75 0 0 0 7.466 7.89l.813-2.846A.75.75 0 0 1 9 4.5Z" clipRule="evenodd" />
              </svg>
              Simple, transparent pricing
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-5xl md:text-6xl font-extrabold mb-4 tracking-tight"
              style={{ color: "#F8FAFC" }}
            >
              Invest in your career.
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="text-lg font-medium"
              style={{ color: "#94A3B8" }}
            >
              Join professionals who landed their dream jobs using ROZGAR 24X7.
            </motion.p>
          </div>

          {/* Pricing Cards */}
          <div className="flex flex-col lg:flex-row justify-center items-stretch gap-8 mt-12">

            {/* PRO CARD */}
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="flex-1 w-full max-w-md mx-auto rounded-[2rem] p-8 shadow-sm flex flex-col"
              style={{ backgroundColor: "#0F172A", border: "1px solid #1E293B" }}
            >
              <div className="mb-6">
                <h2 className="text-2xl font-bold mb-1" style={{ color: "#F8FAFC" }}>Pro</h2>
                <p className="text-sm font-medium mb-4" style={{ color: "#94A3B8" }}>For serious job seekers</p>

                <span className="inline-block px-2.5 py-1 text-xs font-bold rounded mb-4"
                  style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6" }}>
                  SAVE 67%
                </span>

                <div className="flex items-end gap-2 mb-1">
                  <span className="text-5xl font-extrabold tracking-tighter font-display" style={{ color: "#F8FAFC" }}>₹500</span>
                  <span className="text-xl font-bold text-red-500 line-through mb-1">₹1500</span>
                </div>
                <p className="text-sm font-medium" style={{ color: "#94A3B8" }}>Limited time offer</p>
              </div>

              <div className="flex-grow">
                <ul className="space-y-4 mb-8">
                  {["Unlimited ATS score analysis", "ATS-optimized resume formats", "Early bird offers access", "Help desk access"].map((f) => (
                    <FeatureItem key={f} text={f} />
                  ))}
                </ul>
              </div>
              <BuyButton onClick={() => handleCheckout("Pro", 500, "(ATS Resume Services)")} />
            </motion.div>

            {/* MAX CARD — featured */}
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
              className="flex-1 w-full max-w-md mx-auto rounded-[2rem] p-8 shadow-xl flex flex-col relative mt-4 lg:mt-0 lg:-mt-4"
              style={{
                backgroundColor: "#0F172A",
                border: "2px solid #3B82F6",
                boxShadow: "0 20px 60px -15px rgba(37,99,235,0.2)",
              }}
            >
              {/* MOST POPULAR BADGE */}
              <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2">
                <span className="text-white text-[11px] font-black tracking-widest uppercase px-4 py-1.5 rounded-full shadow-md"
                  style={{ backgroundColor: "#3B82F6" }}>
                  Most Popular
                </span>
              </div>

              <div className="mb-6">
                <h2 className="text-2xl font-bold mb-1" style={{ color: "#F8FAFC" }}>Max</h2>
                <p className="text-sm font-medium mb-4" style={{ color: "#94A3B8" }}>White-glove career strategy</p>

                <span className="inline-block px-2.5 py-1 text-xs font-bold rounded mb-4"
                  style={{ backgroundColor: "rgba(37,99,235,0.1)", color: "#3B82F6" }}>
                  SAVE 73%
                </span>

                <div className="flex items-end gap-2 mb-1">
                  <span className="text-5xl font-extrabold tracking-tighter font-display" style={{ color: "#F8FAFC" }}>₹800</span>
                  <span className="text-xl font-bold text-red-500 line-through mb-1">₹3000</span>
                </div>
                <p className="text-sm font-medium" style={{ color: "#94A3B8" }}>Limited time offer</p>
              </div>

              <div className="flex-grow">
                <ul className="space-y-4 mb-8">
                  {["Get your resume within 24 hrs", "1:1 Mentor Calls", "Expert-crafted ATS-optimized resume", "Personalized mentor guidance", "Early bird offers access", "Help desk access"].map((f) => (
                    <FeatureItem key={f} text={f} />
                  ))}
                </ul>
              </div>
              <BuyButton onClick={() => handleCheckout("Max", 800, "(Premium Resume & Career Guidance)")} />
            </motion.div>

            {/* PRO MAX CARD */}
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
              className="flex-1 w-full max-w-md mx-auto rounded-[2rem] p-8 shadow-xl flex flex-col relative"
              style={{ backgroundColor: "#0F172A", border: "1px solid #1E293B" }}
            >
              <div className="mb-6">
                <h2 className="text-2xl font-bold mb-1" style={{ color: "#F8FAFC" }}>Pro Max</h2>
                <p className="text-sm font-medium mb-4" style={{ color: "#94A3B8" }}>Ultimate plan for multiple profiles</p>

                <span className="inline-block px-2.5 py-1 text-xs font-bold rounded mb-4"
                  style={{ backgroundColor: "rgba(20,184,166,0.1)", color: "#14B8A6" }}>
                  CUSTOM PLAN
                </span>

                <div className="flex items-end gap-2 mb-1">
                  <span className="text-5xl font-extrabold tracking-tighter font-display" style={{ color: "#F8FAFC" }}>
                    ₹{proMaxPrice}
                  </span>
                  <span className="text-xl font-bold text-red-500 line-through mb-1">₹{resumeCount * 3000}</span>
                </div>
                <p className="text-sm font-medium" style={{ color: "#94A3B8" }}>
                  {resumeCount > 1 ? `Includes ${Math.min((resumeCount - 1) * 10, 50)}% bulk discount` : "Limited time offer"}
                </p>
              </div>

              <div className="flex-grow">
                <ul className="space-y-4 mb-8">
                  <FeatureItem text={`${resumeCount} Resumes`} bold />
                  {["Get your resume within 24 hrs", "1:1 Mentor Calls", "Expert-crafted ATS-optimized resume", "Personalized mentor guidance", "Early bird offers access", "Help desk access"].map((f) => (
                    <FeatureItem key={f} text={f} />
                  ))}
                </ul>
              </div>

              <div className="flex items-center gap-3 mt-auto">
                <div className="flex items-center justify-between rounded-xl p-2 w-[120px]"
                  style={{ backgroundColor: "#1E293B", border: "1px solid #334155" }}>
                  <button
                    onClick={decrement}
                    className="w-8 h-8 rounded-lg flex items-center justify-center font-bold text-xl transition-colors"
                    style={{ backgroundColor: "#0F172A", color: "#F8FAFC" }}
                    onMouseEnter={e => e.currentTarget.style.backgroundColor = "#3B82F6"}
                    onMouseLeave={e => e.currentTarget.style.backgroundColor = "#0F172A"}
                  >−</button>
                  <span className="font-bold text-lg" style={{ color: "#F8FAFC" }}>{resumeCount}</span>
                  <button
                    onClick={increment}
                    className="w-8 h-8 rounded-lg flex items-center justify-center font-bold text-xl transition-colors"
                    style={{ backgroundColor: "#0F172A", color: "#F8FAFC" }}
                    onMouseEnter={e => e.currentTarget.style.backgroundColor = "#3B82F6"}
                    onMouseLeave={e => e.currentTarget.style.backgroundColor = "#0F172A"}
                  >+</button>
                </div>
                <div className="flex-1"><BuyButton onClick={() => handleCheckout("Pro Max", proMaxPrice, `for ${resumeCount} resumes`)} /></div>
              </div>
            </motion.div>

          </div>

          {/* Feature Comparison Section */}
          <ComparisonTable />
        </div>
      </div>
      <Footer />
    </main>
    </>
  );
};

const ComparisonTable = () => {
  const features = [
    { name: "ATS-optimized resume formats", pro: true, max: true, promax: true },
    { name: "Unlimited ATS score analysis", pro: true, max: true, promax: true },
    { name: "Help desk access", pro: true, max: true, promax: true },
    { name: "Early bird offers access", pro: true, max: true, promax: true },
    { name: "1:1 Mentor Calls", pro: false, max: true, promax: true },
    { name: "Expert-crafted ATS-optimized resume", pro: false, max: true, promax: true },
    { name: "Personalized mentor guidance", pro: false, max: true, promax: true },
    { name: "24-hour delivery", pro: false, max: true, promax: true },
    { name: "Multiple profile support", pro: false, max: false, promax: true },
    { name: "Bulk discounts", pro: false, max: false, promax: true },
  ];

  const Check = () => <svg className="w-5 h-5 mx-auto" style={{ color: "#14B8A6" }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" /></svg>;
  const Dash = () => <svg className="w-5 h-5 mx-auto" style={{ color: "#94A3B8", opacity: 0.3 }} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}><path strokeLinecap="round" strokeLinejoin="round" d="M20 12H4" /></svg>;

  return (
    <div className="mt-32 max-w-5xl mx-auto">
      <div className="text-center mb-16">
        <h2 className="text-3xl md:text-4xl font-extrabold mb-4" style={{ color: "#F8FAFC" }}>Compare Plans</h2>
        <p className="text-lg font-medium" style={{ color: "#94A3B8" }}>Find the perfect tier for your career goals.</p>
      </div>

      <div className="overflow-x-auto rounded-[2rem] p-8 shadow-sm" style={{ backgroundColor: "#0F172A", border: "1px solid #1E293B" }}>
        <table className="w-full min-w-[600px] border-collapse">
          <thead>
            <tr>
              <th className="text-left py-4 px-6 font-bold text-lg" style={{ color: "#F8FAFC", borderBottom: "2px solid #1E293B" }}>Features</th>
              <th className="py-4 px-6 font-bold text-lg text-center" style={{ color: "#F8FAFC", borderBottom: "2px solid #1E293B" }}>Pro</th>
              <th className="py-4 px-6 font-bold text-lg text-center" style={{ color: "#3B82F6", borderBottom: "2px solid #3B82F6" }}>Max</th>
              <th className="py-4 px-6 font-bold text-lg text-center" style={{ color: "#F8FAFC", borderBottom: "2px solid #1E293B" }}>Pro Max</th>
            </tr>
          </thead>
          <tbody>
            {features.map((f, i) => (
              <tr key={i} className="transition-colors" style={{ borderBottom: i === features.length - 1 ? "none" : "1px solid #1E293B" }} onMouseEnter={e => e.currentTarget.style.backgroundColor = "#1E293B"} onMouseLeave={e => e.currentTarget.style.backgroundColor = "transparent"}>
                <td className="py-4 px-6 font-medium text-sm md:text-base" style={{ color: "#CBD5E1" }}>{f.name}</td>
                <td className="py-4 px-6 text-center">{f.pro ? <Check /> : <Dash />}</td>
                <td className="py-4 px-6 text-center" style={{ backgroundColor: "rgba(37,99,235,0.02)" }}>{f.max ? <Check /> : <Dash />}</td>
                <td className="py-4 px-6 text-center">{f.promax ? <Check /> : <Dash />}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
