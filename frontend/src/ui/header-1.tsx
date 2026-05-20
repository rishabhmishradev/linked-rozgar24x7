'use client';

import React, { useEffect, useState, useRef } from 'react';
import { Button, buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import { MenuToggleIcon } from '@/components/ui/menu-toggle-icon';
import { useScroll } from '@/components/ui/use-scroll';
import { createPortal } from 'react-dom';
import { Link, useLocation } from "react-router-dom";
import { useAuth } from '@/lib/auth-context';
import { SignInModal } from '@/components/auth/SignInModal';
import { LogOut, LayoutDashboard, FileText, BarChart2, ChevronDown } from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";

export function Header() {
	const [open, setOpen] = useState(false);
	const [profileOpen, setProfileOpen] = useState(false);
	const scrolled = useScroll(10);
	const { user, signOut, openModal } = useAuth();
	const profileRef = useRef<HTMLDivElement>(null);
	const pathname = useLocation().pathname;
	const [pos, setPos] = useState({ x: 0, y: 0 });

	const links = [
		{ label: 'Features', href: '/#features' },
		{ label: 'Pricing', href: '/pricing' },
		{ label: 'ATS Checker', href: '/ats-analysis' },
	];

	useEffect(() => {
		const move = (e: MouseEvent) => setPos({ x: e.clientX, y: e.clientY });
		window.addEventListener("mousemove", move);
		return () => window.removeEventListener("mousemove", move);
	}, []);

	useEffect(() => {
		if (open) {
			document.body.style.overflow = 'hidden';
		} else {
			document.body.style.overflow = '';
		}
		return () => {
			document.body.style.overflow = '';
		};
	}, [open]);

	useEffect(() => {
		const handler = (e: MouseEvent) => {
			if (profileRef.current && !profileRef.current.contains(e.target as Node)) {
				setProfileOpen(false);
			}
		};
		document.addEventListener("mousedown", handler);
		return () => document.removeEventListener("mousedown", handler);
	}, []);

	return (
		<>
			<SignInModal />
			<header
				className={cn('sticky top-0 z-50 w-full text-white transition-all duration-300 overflow-hidden', {
					'shadow-lg': scrolled,
				})}
				style={{
					backgroundColor: scrolled ? "rgba(15, 23, 42, 0.85)" : "#0F172A",
					borderBottom: "1px solid #1E293B",
					backdropFilter: scrolled ? "blur(12px)" : "none"
				}}
			>
				{/* SOFT CURSOR GLOW (Header bounded) */}
				<motion.div
					className="pointer-events-none absolute top-0 left-0 z-0 hidden md:block opacity-50"
					animate={{ x: pos.x - 120, y: pos.y - 40 }}
					transition={{ type: "tween", ease: "backOut", duration: 0.5 }}
				>
					<div className="w-[240px] h-[240px] rounded-full blur-3xl" style={{ backgroundColor: "rgba(37,99,235,0.15)" }} />
				</motion.div>

				{/* NOISE TEXTURE */}
				<div className="absolute inset-0 opacity-[0.03] bg-[url('https://grainy-gradients.vercel.app/noise.svg')] pointer-events-none z-0" />

				<nav className="relative z-10 flex h-16 w-full items-center px-4 sm:px-8 lg:px-12">
					<div className="flex items-center flex-1">
						{/* Logo */}
						<Link to="/" className="flex items-center gap-2 group mr-10">
							<div className="flex h-10 w-10 items-center justify-center overflow-hidden rounded-lg shadow-md group-hover:scale-105 transition-transform">
								<img src="/assets/logo.PNG" alt="Rozgar 24x7 logo" className="h-full w-full object-contain" />
							</div>
							<span className="font-semibold text-2xl tracking-tight hidden sm:block text-white">
								ROZGAR <span className="font-semibold text-teal-400">24X7</span>
							</span>
						</Link>

						{/* Links grouped next to Logo */}
						<div className="hidden items-center gap-8 md:flex">
							{links.map((link) => (
								<Link
									key={link.label}
									className={cn(
										"text-[15px] font-medium text-slate-300 hover:text-white transition-colors flex items-center gap-1.5",
										pathname === link.href && "text-teal-400"
									)}
									to={link.href}
								>
									{link.label}
								</Link>
							))}
						</div>
					</div>

					{/* Global Right Actions */}
					<div className="hidden ml-auto md:flex items-center gap-4">
						{user ? (
							<div className="relative" ref={profileRef}>
								<button
									onClick={() => setProfileOpen(!profileOpen)}
									className="flex items-center gap-2 pl-1 pr-3 py-1.5 rounded-full border border-slate-700 hover:border-teal-500/50 bg-slate-800/50 hover:bg-slate-800 transition-all"
								>
									<img src={user.avatar} className="w-7 h-7 rounded-full bg-slate-700" alt={user.name} />
									<span className="text-sm font-medium hidden sm:block max-w-[120px] truncate text-slate-200">{user.name}</span>
									<ChevronDown className={`w-3.5 h-3.5 text-slate-400 transition-transform ${profileOpen ? "rotate-180" : ""}`} />
								</button>

								<AnimatePresence>
									{profileOpen && (
										<motion.div
											initial={{ opacity: 0, y: 8, scale: 0.96 }}
											animate={{ opacity: 1, y: 0, scale: 1 }}
											exit={{ opacity: 0, y: 8, scale: 0.96 }}
											className="absolute right-0 top-full mt-2 w-56 bg-[#0F172A] rounded-xl border border-slate-800 shadow-xl shadow-black/50 py-2 z-50 overflow-hidden"
										>
											{/* Dropdown background glow */}
											<div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 rounded-full blur-2xl -z-10" />

											<div className="px-4 py-2.5 border-b border-slate-800/80 mb-1">
												<p className="text-sm font-semibold text-white">{user.name}</p>
												<p className="text-xs text-slate-400 truncate">{user.email}</p>
											</div>
											{[
												{ icon: BarChart2, label: "ATS Analysis", href: "/ats-analysis" },
											].map(({ icon: Icon, label, href }) => (
												<Link
													key={href}
													to={href}
													onClick={() => setProfileOpen(false)}
													className="flex items-center gap-3 px-4 py-2 text-sm text-slate-300 hover:text-white hover:bg-slate-800/80 transition-colors"
												>
													<Icon className="w-4 h-4 text-slate-400" /> {label}
												</Link>
											))}
											<div className="border-t border-slate-800/80 mt-1 pt-1">
												<button
													onClick={() => { signOut(); setProfileOpen(false) }}
													className="flex items-center gap-3 px-4 py-2 w-full text-sm text-rose-400 hover:text-rose-300 hover:bg-rose-950/30 transition-colors"
												>
													<LogOut className="w-4 h-4" /> Sign Out
												</button>
											</div>
										</motion.div>
									)}
								</AnimatePresence>
							</div>
						) : (
							<>
								<Button className="font-medium text-slate-300 border-slate-700 hover:bg-slate-800 hover:text-white" variant="outline" onClick={openModal}>Sign In</Button>
								<Button className="font-medium bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-500/20 border-none" onClick={openModal}>Get Started</Button>
							</>
						)}
					</div>

					<Button
						size="icon"
						variant="outline"
						onClick={() => setOpen(!open)}
						className="md:hidden ml-auto border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white bg-transparent"
						aria-expanded={open}
						aria-controls="mobile-menu"
						aria-label="Toggle menu"
					>
						<MenuToggleIcon open={open} className="size-5" duration={300} />
					</Button>
				</nav>

				<MobileMenu open={open} className="flex flex-col justify-between gap-2 bg-[#0F172A] border-t border-slate-800 pt-2 relative z-50">
					{/* Mobile Menu Noise & Glow */}
					<div className="absolute inset-0 opacity-[0.03] bg-[url('https://grainy-gradients.vercel.app/noise.svg')] pointer-events-none z-[-1]" />
					<div className="absolute top-0 right-0 w-64 h-64 bg-teal-500/5 rounded-full blur-3xl pointer-events-none z-[-1]" />

					<div className="grid gap-y-2 relative z-10">
						{links.map((link) => (
							<Link
								key={link.label}
								className={cn(buttonVariants({
									variant: 'ghost',
									className: 'justify-start text-slate-300 hover:text-white hover:bg-slate-800',
								}), pathname === link.href && "text-teal-400 bg-slate-800/50")}
								to={link.href}
								onClick={() => setOpen(false)}
							>
								{link.label}
							</Link>
						))}

						{user && [
							{ icon: LayoutDashboard, label: "Dashboard", href: "/dashboard" },
							{ icon: BarChart2, label: "ATS Analysis", href: "/ats-analysis" },
						].map(({ icon: Icon, label, href }) => (
							<Link
								key={href}
								to={href}
								onClick={() => setOpen(false)}
								className={cn(buttonVariants({
									variant: 'ghost',
									className: 'justify-start text-slate-300 hover:text-white hover:bg-slate-800',
								}))}
							>
								<Icon className="w-4 h-4 mr-2 text-slate-400" /> {label}
							</Link>
						))}
					</div>

					<div className="flex flex-col gap-2 mt-4 border-t border-slate-800 pt-4 relative z-10">
						{user ? (
							<Button variant="destructive" onClick={() => { signOut(); setOpen(false); }} className="w-full bg-rose-600 hover:bg-rose-500 text-white">
								Sign Out
							</Button>
						) : (
							<>
								<Button variant="outline" className="w-full bg-transparent border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white" onClick={() => { setOpen(false); openModal(); }}>
									Sign In
								</Button>
								<Button className="w-full bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-500/20 border-none" onClick={() => { setOpen(false); openModal(); }}>
									Get Started
								</Button>
							</>
						)}
					</div>
				</MobileMenu>
			</header>
		</>
	);
}

type MobileMenuProps = React.ComponentProps<'div'> & {
	open: boolean;
};

function MobileMenu({ open, children, className, ...props }: MobileMenuProps) {
	if (!open || typeof window === 'undefined') return null;

	return createPortal(
		<div
			id="mobile-menu"
			className={cn(
				'bg-[#0F172A]/95 supports-[backdrop-filter]:bg-[#0F172A]/80 backdrop-blur-xl',
				'fixed top-16 right-0 bottom-0 left-0 z-[45] flex flex-col overflow-y-auto px-4 md:hidden',
			)}
		>
			<div
				data-slot={open ? 'open' : 'closed'}
				className={cn(
					'ease-out transition-all animate-in slide-in-from-top-2 fade-in duration-300',
					'w-full pt-4 pb-12',
					className,
				)}
				{...props}
			>
				{children}
			</div>
		</div>,
		document.body,
	);
}