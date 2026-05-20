"use client";

import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { toast } from "sonner";
import { Mail } from "lucide-react";

const fadeUp = {
  hidden: { opacity: 0, y: 20 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.1 },
  }),
};

export function Footer() {
  const [pos, setPos] = useState({ x: 0, y: 0 });
  const [email, setEmail] = useState("");
  const [isSubscribing, setIsSubscribing] = useState(false);

  useEffect(() => {
    const move = (e: MouseEvent) => setPos({ x: e.clientX, y: e.clientY });
    window.addEventListener("mousemove", move);
    return () => window.removeEventListener("mousemove", move);
  }, []);

  const handleSubscribe = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) {
      toast.error("Please enter an email address.");
      return;
    }

    setIsSubscribing(true);
    try {
      const response = await fetch("http://localhost:8000/api/v1/subscribe", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email }),
      });

      if (!response.ok) {
        throw new Error("Failed to subscribe");
      }

      toast.success("Subscribed successfully!");
      setEmail("");
    } catch (error) {
      toast.error("Failed to subscribe. Please try again.");
    } finally {
      setIsSubscribing(false);
    }
  };

  return (
    <motion.footer
      className="w-full px-6 md:px-16 py-16 relative overflow-hidden text-white"
      style={{ backgroundColor: "#0F172A", borderTop: "1px solid #1E293B" }}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true }}
    >
      {/* SOFT CURSOR GLOW */}
      <motion.div
        className="pointer-events-none absolute top-0 left-0 z-0 hidden md:block"
        animate={{ x: pos.x - 120, y: pos.y - 120 }}
        transition={{ type: "tween", ease: "backOut", duration: 0.5 }}
      >
        <div className="w-[240px] h-[240px] rounded-full blur-3xl" style={{ backgroundColor: "rgba(37,99,235,0.05)" }} />
      </motion.div>

      {/* NOISE TEXTURE */}
      <div className="absolute inset-0 opacity-[0.03] bg-[url('https://grainy-gradients.vercel.app/noise.svg')] pointer-events-none z-0" />

      <div className="relative z-10 flex flex-col md:flex-row flex-wrap justify-between gap-12">
        {/* BRAND */}
        <motion.div className="max-w-xs" variants={fadeUp} custom={0}>
          <div className="flex items-center gap-2 mb-4">
            <Link to="/">
              <img src="/assets/logo.PNG" alt="Rozgar24x7" className="h-10 w-10 object-contain rounded-lg shadow-md" />
            </Link>
            <span className="font-semibold text-lg tracking-tight">ROZGAR <span className="text-teal-400">24X7</span></span>
          </div>
          <p className="text-lg text-slate-400 mt-5 leading-relaxed font-medium">
            Bangalore, India
          </p>
          <div className="flex items-center gap-5 mt-6 text-slate-400">
            <a href="https://www.linkedin.com/company/rozgar-24x7" target="_blank" rel="noopener noreferrer" className="hover:text-white transition">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-6 h-6"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/></svg>
            </a>
            <a href="https://www.instagram.com/rozgar24x7" target="_blank" rel="noopener noreferrer" className="hover:text-white transition">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-6 h-6"><rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/></svg>
            </a>
            <a href="mailto:connect@rozgar24x7.com" target="_blank" rel="noopener noreferrer" className="hover:text-white transition">
              <Mail className="w-6 h-6" />
            </a>
          </div>
        </motion.div>

        {/* PRODUCT */}
        <motion.div variants={fadeUp} custom={1}>
          <p className="font-medium mb-3 text-white">Product</p>
          <ul className="space-y-2 text-sm text-slate-400">
            <li><Link to="/ats-analysis" className="hover:text-white transition">ATS Checker</Link></li>
            <li><Link to="/pricing" className="hover:text-white transition">Pricing</Link></li>
          </ul>
        </motion.div>

        {/* COMPANY */}
        <motion.div variants={fadeUp} custom={2}>
          <p className="font-medium mb-3 text-white">Company</p>
          <ul className="space-y-2 text-sm text-slate-400">
            <li><Link to="/about" className="hover:text-white transition">About</Link></li>
          </ul>
        </motion.div>

        {/* NEWSLETTER */}
        <motion.div className="max-w-xs" variants={fadeUp} custom={3}>
          <p className="font-medium text-white">Stay Updated</p>
          <p className="mt-3 text-sm text-slate-400">
            Get resume tips and updates.
          </p>
          <form className="flex items-center mt-4" onSubmit={handleSubscribe}>
            <input
              type="email"
              placeholder="Your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="h-10 px-3 rounded-l-lg outline-none w-full text-white placeholder-slate-500 text-sm"
              style={{ backgroundColor: "rgba(255,255,255,0.06)", border: "1px solid #334155" }}
              required
            />
            <button
              type="submit"
              disabled={isSubscribing}
              className="h-10 px-4 rounded-r-lg font-medium hover:scale-[1.03] transition text-white text-sm disabled:opacity-50"
              style={{ backgroundColor: "#2563EB" }}
              onMouseEnter={e => e.currentTarget.style.backgroundColor = "#1D4ED8"}
              onMouseLeave={e => e.currentTarget.style.backgroundColor = "#2563EB"}
            >
              {isSubscribing ? "..." : "→"}
            </button>
          </form>
        </motion.div>
      </div>

      {/* DIVIDER */}
      <motion.hr
        className="mt-12 relative z-10"
        style={{ borderColor: "#1E293B" }}
        variants={fadeUp}
        custom={4}
      />

      {/* BOTTOM */}
      <motion.div
        className="relative z-10 flex flex-col md:flex-row justify-between items-center pt-6 text-sm text-slate-500"
        variants={fadeUp}
        custom={5}
      >
        <p>© {new Date().getFullYear()} ROZGAR 24X7. All rights reserved.</p>
        <div className="flex gap-5 mt-3 md:mt-0">
          <Link to="/privacy-policy" className="hover:text-white transition">Privacy Policy</Link>
          <Link to="/terms" className="hover:text-white transition">Terms of Service</Link>
        </div>
      </motion.div>
    </motion.footer>
  );
}

export default Footer;