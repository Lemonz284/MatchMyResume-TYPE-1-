"use client";

import { motion } from "motion/react";
import Link from "next/link";
import React, { useState } from "react";
import { Button } from "@/components/ui/button";
import TestimonialsCarousel from "@/components/testimonials";
import {
        ArrowRight,
        BarChart3,
        Briefcase,
        CheckCircle2,
        FileText,
        Menu,
        Send,
        ShieldCheck,
        Sparkles,
        Zap,
        Upload,
        X,
} from "lucide-react";

const navLinks = [
        { label: "Features", href: "#features" },
        { label: "Workflow", href: "#workflow" },
        { label: "Customers", href: "#voices" },
];

const heroStats = [
        { label: "Resumes Tailored", value: "12k+" },
        { label: "Jobs Ranked Weekly", value: "48k" },
        { label: "Avg. Match Boost", value: "4.6×" },
];

const featureCards = [
        {
                title: "Autopilot Scraping",
                description: "Pull live roles from Internshala, Remotive and Naukri without touching a spreadsheet.",
                icon: <Briefcase className="h-5 w-5" />,
        },
        {
                title: "AI Resume Tailor",
                description: "Context-aware resume rewrites aligned to every job description & company tone.",
                icon: <FileText className="h-5 w-5" />,
        },
        {
                title: "Precision Match Scores",
                description: "Sentence-transformer scoring blends skill overlap with semantic similarity.",
                icon: <BarChart3 className="h-5 w-5" />,
        },
        {
                title: "One-click Outreach",
                description: "Send pre-filled applications or share tracked resume links instantly.",
                icon: <Send className="h-5 w-5" />,
        },
];

const workflowSteps = [
        {
                title: "1. Scrape & Sync",
                description: "Trigger the scraper or schedule it. Jobs land in a clean datastore + CSV automatically.",
        },
        {
                title: "2. Tune Resume",
                description: "Drop in your YAML resume. We extract skills, inject missing context, and prep a PDF.",
        },
        {
                title: "3. Match & Rank",
                description: "Critical-skill guardrails ensure only relevant roles survive. Final score combines skills (70%) and description fit (30%).",
        },
        {
                title: "4. Share & Track",
                description: "Send tailored resumes, log links, and keep interview prep questions in one place.",
        },
];

export default function LandingPage() {
        return (
                <div className="relative min-h-screen overflow-hidden bg-slate-950 text-white">
                        <div className="pointer-events-none absolute inset-0 -z-10 opacity-60">
                                <div className="absolute inset-x-0 top-[-200px] mx-auto h-[500px] w-[700px] rounded-full bg-primary/30 blur-[180px]" />
                                <div className="absolute inset-x-0 bottom-[-250px] mx-auto h-[450px] w-[600px] rounded-full bg-purple-600/30 blur-[200px]" />
                        </div>
                        <Navbar />
                        <Hero />
                        <ResumeUpload />
                        <TrustedBy />
                        <Features />
                        <Workflow />
                        <AutomationShowcase />
                        <section id="voices" className="px-6 md:px-[10%]">
                                <TestimonialsCarousel />
                        </section>
                        <Cta />
                </div>
        );
}

function Navbar() {
        const [open, setOpen] = useState(false);

        return (
                <header className="sticky top-0 z-30 border-b border-white/10 bg-slate-950/80 backdrop-blur-xl">
                        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
                                <Link href="/" className="text-xl font-black tracking-tight">
                                        MatchMy<span className="text-primary">Resume</span>
                                </Link>
                                <nav className="hidden items-center gap-8 text-sm font-medium md:flex">
                                        {navLinks.map((link) => (
                                                <a key={link.label} href={link.href} className="text-zinc-300 transition hover:text-white">
                                                        {link.label}
                                                </a>
                                        ))}
                                        <Link href="/dashboard">
                                                <Button className="font-semibold">
                                                        Launch Dashboard
                                                </Button>
                                        </Link>
                                </nav>
                                <button
                                        className="rounded-lg border border-white/20 p-2 text-white md:hidden"
                                        onClick={() => setOpen((prev) => !prev)}
                                        aria-label="Toggle navigation menu"
                                >
                                        <Menu className="h-5 w-5" />
                                </button>
                        </div>
                        {open && (
                                <div className="border-t border-white/10 px-6 py-4 md:hidden">
                                        <div className="flex flex-col gap-4 text-sm">
                                                {navLinks.map((link) => (
                                                        <a
                                                                key={link.label}
                                                                href={link.href}
                                                                className="text-zinc-300 transition hover:text-white"
                                                                onClick={() => setOpen(false)}
                                                        >
                                                                {link.label}
                                                        </a>
                                                ))}
                                                <Link href="/dashboard" onClick={() => setOpen(false)}>
                                                        <Button className="w-full font-semibold">
                                                                Launch Dashboard
                                                        </Button>
                                                </Link>
                                        </div>
                                </div>
                        )}
                </header>
        );
}

function Hero() {
        return (
                <section className="relative mx-auto flex max-w-6xl flex-col gap-12 px-6 pb-16 pt-20 md:flex-row md:items-center md:pb-24">
                        <div className="flex-1 space-y-6 text-center md:text-left">
                                <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-primary">
                                        <Sparkles className="h-3.5 w-3.5" /> AI Talent Copilot
                                </div>
                                <div className="space-y-4">
                                        <h1 className="text-4xl font-black leading-tight md:text-5xl lg:text-6xl">
                                                Land interviews faster with end-to-end AI matching.
                                        </h1>
                                        <p className="text-lg text-zinc-300 md:text-xl">
                                                MatchMyResume scrapes fresh openings, tailors your resume automatically, and ranks every role with explainable scores—before you even copy the link.
                                        </p>
                                </div>
                                <div className="flex flex-col gap-3 sm:flex-row">
                                        <Button 
                                                size="lg" 
                                                className="h-12 gap-2 text-base"
                                                onClick={() => {
                                                        document.getElementById('resume-upload')?.scrollIntoView({ behavior: 'smooth' });
                                                }}
                                        >
                                                Upload Resume <ArrowRight className="h-4 w-4" />
                                        </Button>
                                        <Link href="/dashboard">
                                                <Button
                                                        size="lg"
                                                        variant="outline"
                                                        className="h-12 gap-2 border-white/20 text-white transition hover:bg-white/5"
                                                >
                                                        Launch Dashboard
                                                </Button>
                                        </Link>
                                </div>
                                <div className="grid gap-4 rounded-2xl border border-white/10 bg-white/5 p-6 sm:grid-cols-3">
                                        {heroStats.map((stat) => (
                                                <div key={stat.label} className="text-center sm:text-left">
                                                        <p className="text-2xl font-extrabold text-white">{stat.value}</p>
                                                        <p className="text-xs uppercase tracking-widest text-zinc-400">{stat.label}</p>
                                                </div>
                                        ))}
                                </div>
                        </div>
                        <div className="flex-1">
                                <motion.div
                                        initial={{ opacity: 0, y: 40 }}
                                        whileInView={{ opacity: 1, y: 0 }}
                                        transition={{ duration: 0.6 }}
                                        viewport={{ once: true }}
                                        className="relative rounded-[32px] border border-white/10 bg-gradient-to-br from-slate-900 to-slate-800 p-6 shadow-2xl shadow-primary/20"
                                >
                                        <div className="space-y-4">
                                                <div className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 p-4">
                                                        <div>
                                                                <p className="text-xs uppercase tracking-widest text-zinc-400">Current Role</p>
                                                                <p className="text-lg font-semibold">Product Engineer · Remote</p>
                                                        </div>
                                                        <div className="text-right">
                                                                <span className="text-xs text-zinc-400">Match Score</span>
                                                                <p className="text-3xl font-black text-emerald-400">86%</p>
                                                        </div>
                                                </div>
                                                <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
                                                        <div className="flex items-center gap-3">
                                                                <ShieldCheck className="h-10 w-10 text-emerald-400" />
                                                                <div>
                                                                        <p className="text-sm text-zinc-400">Critical skills satisfied</p>
                                                                        <p className="text-lg font-semibold">Python · React · AWS</p>
                                                                </div>
                                                        </div>
                                                        <div className="mt-4 grid gap-3 sm:grid-cols-2">
                                                                <ScoreCard label="Skill overlap" value="92%" accent="bg-emerald-500/30" />
                                                                <ScoreCard label="JD similarity" value="71%" accent="bg-blue-500/30" />
                                                        </div>
                                                </div>
                                                <div className="rounded-2xl border border-dashed border-white/10 p-4">
                                                        <p className="text-sm uppercase tracking-widest text-zinc-400">Next actions</p>
                                                        <ul className="mt-3 space-y-2 text-sm text-zinc-300">
                                                                <li className="flex items-center gap-2">
                                                                        <CheckCircle2 className="h-4 w-4 text-emerald-400" /> Send tailored resume to recruiter
                                                                </li>
                                                                <li className="flex items-center gap-2">
                                                                        <CheckCircle2 className="h-4 w-4 text-emerald-400" /> Prep for system design interview
                                                                </li>
                                                                <li className="flex items-center gap-2">
                                                                        <CheckCircle2 className="h-4 w-4 text-emerald-400" /> Follow-up reminders scheduled
                                                                </li>
                                                        </ul>
                                                </div>
                                        </div>
                                </motion.div>
                        </div>
                </section>
        );
}

function ScoreCard({ label, value, accent }: { label: string; value: string; accent: string }) {
        return (
                <div className={`rounded-xl ${accent} px-4 py-3`}>
                        <p className="text-xs uppercase tracking-widest text-white/70">{label}</p>
                        <p className="text-2xl font-black text-white">{value}</p>
                </div>
        );
}

function TrustedBy() {
        const logos = ["Accenture", "Cred", "Freshworks", "Razorpay", "CoinSwitch"];
        return (
                <section className="mx-auto w-full max-w-5xl px-6 pb-24">
                        <p className="text-center text-xs uppercase tracking-[0.5em] text-zinc-500">Trusted by builders hiring worldwide</p>
                        <div className="mt-6 grid grid-cols-2 gap-6 text-center text-zinc-400 sm:grid-cols-3 md:grid-cols-5">
                                {logos.map((logo) => (
                                        <div key={logo} className="rounded-xl border border-white/5 bg-white/5 py-3 text-sm font-semibold uppercase tracking-widest">
                                                {logo}
                                        </div>
                                ))}
                        </div>
                </section>
        );
}

function Features() {
        return (
                <section id="features" className="mx-auto max-w-6xl px-6 pb-24">
                        <div className="mb-12 flex flex-col gap-4 text-center">
                                <p className="text-xs uppercase tracking-[0.4em] text-primary">Why MatchMyResume</p>
                                <h2 className="text-3xl font-black md:text-4xl">Everything you need to go from scrape → shortlist.</h2>
                                <p className="text-lg text-zinc-300">
                                        Built for operators, not hobby projects. Every module is production-ready with audit trails, exports and API access.
                                </p>
                        </div>
                        <div className="grid gap-6 md:grid-cols-2">
                                {featureCards.map((feature) => (
                                        <motion.div
                                                key={feature.title}
                                                initial={{ opacity: 0, y: 30 }}
                                                whileInView={{ opacity: 1, y: 0 }}
                                                transition={{ duration: 0.4 }}
                                                viewport={{ once: true }}
                                                className="rounded-2xl border border-white/10 bg-white/5 p-6"
                                        >
                                                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/20 text-primary">
                                                        {feature.icon}
                                                </div>
                                                <h3 className="mt-6 text-xl font-semibold">{feature.title}</h3>
                                                <p className="mt-2 text-sm text-zinc-300">{feature.description}</p>
                                        </motion.div>
                                ))}
                        </div>
                </section>
        );
}

function Workflow() {
        return (
                <section id="workflow" className="bg-white/5 py-20">
                        <div className="mx-auto max-w-6xl px-6">
                                <div className="mb-12 flex flex-col gap-4 text-center md:text-left">
                                        <p className="text-xs uppercase tracking-[0.4em] text-primary">Shipping pipeline</p>
                                        <h2 className="text-3xl font-black md:text-4xl">Deploy a repeatable job-search engine in hours.</h2>
                                        <p className="text-lg text-zinc-300">
                                                Every step exposes APIs and logs so you can plug MatchMyResume into existing ATS or Notion setups effortlessly.
                                        </p>
                                </div>
                                <div className="grid gap-6 md:grid-cols-2">
                                        {workflowSteps.map((step) => (
                                                <div key={step.title} className="rounded-2xl border border-white/10 bg-slate-950/60 p-6 shadow-lg shadow-black/20">
                                                        <h3 className="text-lg font-semibold text-white">{step.title}</h3>
                                                        <p className="mt-2 text-sm text-zinc-300">{step.description}</p>
                                                </div>
                                        ))}
                                </div>
                        </div>
                </section>
        );
}

function AutomationShowcase() {
        return (
                <section className="mx-auto flex max-w-6xl flex-col gap-10 px-6 py-24 lg:flex-row">
                        <div className="flex-1 space-y-4">
                                <p className="text-xs uppercase tracking-[0.4em] text-primary">Ops ready</p>
                                <h2 className="text-3xl font-black md:text-4xl">Observability baked in.</h2>
                                <p className="text-lg text-zinc-300">
                                        Monitor scraping jobs, resume generations, match runs and enrich calls from a single command center. Export any table to CSV, or hit the Flask endpoints directly.
                                </p>
                                <ul className="space-y-3 text-sm text-zinc-300">
                                        <li className="flex items-center gap-2">
                                                <Zap className="h-4 w-4 text-primary" /> Real-time job scrape status with retry logic
                                        </li>
                                        <li className="flex items-center gap-2">
                                                <ShieldCheck className="h-4 w-4 text-primary" /> Critical skill validation prevents false positives
                                        </li>
                                        <li className="flex items-center gap-2">
                                                <CheckCircle2 className="h-4 w-4 text-primary" /> Health-check endpoint for uptime monitors
                                        </li>
                                </ul>
                                <div className="flex flex-wrap gap-3 pt-4">
                                        <span className="rounded-full border border-white/10 px-4 py-1 text-xs uppercase tracking-[0.3em] text-zinc-300">Flask API</span>
                                        <span className="rounded-full border border-white/10 px-4 py-1 text-xs uppercase tracking-[0.3em] text-zinc-300">Next.js 14</span>
                                        <span className="rounded-full border border-white/10 px-4 py-1 text-xs uppercase tracking-[0.3em] text-zinc-300">Sentence Transformers</span>
                                </div>
                        </div>
                        <div className="flex-1">
                                <motion.div
                                        initial={{ opacity: 0, scale: 0.95 }}
                                        whileInView={{ opacity: 1, scale: 1 }}
                                        transition={{ duration: 0.5 }}
                                        viewport={{ once: true }}
                                        className="rounded-[32px] border border-white/10 bg-gradient-to-br from-slate-900 to-slate-800 p-6 shadow-2xl shadow-primary/30"
                                >
                                        <div className="rounded-2xl border border-white/10 bg-slate-950/60 p-4">
                                                <div className="flex items-center justify-between text-xs text-zinc-400">
                                                        <span>/api/match-jobs</span>
                                                        <span>200 · 54ms</span>
                                                </div>
                                                <div className="mt-4 rounded-xl bg-black/40 p-4 font-mono text-xs text-emerald-300">
                                                        {"{"}
                                                        <br />
                                                        &nbsp;&nbsp;"title": "Backend Engineer @ Zeta",<br />
                                                        &nbsp;&nbsp;"skill_similarity": 0.89,<br />
                                                        &nbsp;&nbsp;"description_similarity": 0.71,<br />
                                                        &nbsp;&nbsp;"final_score": 82.3<br />
                                                        {"}"}
                                                </div>
                                        </div>
                                        <div className="mt-4 rounded-2xl border border-dashed border-white/10 bg-white/5 p-4 text-sm text-zinc-300">
                                                <p className="font-semibold text-white">"This dashboard finally replaced four spreadsheets and a Notion tracker."</p>
                                                <p className="mt-2 text-xs uppercase tracking-[0.4em] text-primary">— Founding PM, Series A SaaS</p>
                                        </div>
                                </motion.div>
                        </div>
                </section>
        );
}

function ResumeUpload() {
        const [uploadedFile, setUploadedFile] = useState<File | null>(null);
        const [resumeText, setResumeText] = useState("");
        const [uploadMode, setUploadMode] = useState<"file" | "text">("file");
        const [isProcessing, setIsProcessing] = useState(false);
        const [successMessage, setSuccessMessage] = useState("");
        const [errorMessage, setErrorMessage] = useState("");

        const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
                const file = e.target.files?.[0];
                if (!file) return;

                setUploadedFile(file);
                setIsProcessing(true);
                setErrorMessage("");
                setSuccessMessage("");

                try {
                        if (file.type === "application/pdf") {
                                // Send PDF to backend for parsing
                                const formData = new FormData();
                                formData.append('file', file);

                                try {
                                        const response = await fetch('http://localhost:5000/api/parse-pdf', {
                                                method: 'POST',
                                                body: formData,
                                        });

                                        const data = await response.json();

                                        if (data.success) {
                                                const text = data.text;
                                                localStorage.setItem('userResume', text);
                                                setResumeText(text);
                                                setSuccessMessage(`✅ PDF uploaded successfully! Extracted ${data.char_count} characters from ${data.num_pages} page(s).`);
                                        } else {
                                                throw new Error(data.error || "Failed to parse PDF");
                                        }
                                } catch (error: any) {
                                        console.error("PDF parsing error:", error);
                                        setErrorMessage(error.message || "Failed to parse PDF. Make sure the Flask API is running on port 5000.");
                                } finally {
                                        setIsProcessing(false);
                                }
                        } else if (file.type === "text/plain") {
                                // Handle text file
                                const reader = new FileReader();
                                reader.onerror = () => {
                                        setErrorMessage("Failed to read text file.");
                                        setIsProcessing(false);
                                };
                                reader.onload = (event) => {
                                        const text = event.target?.result as string;
                                        if (text && text.trim().length > 0) {
                                                localStorage.setItem('userResume', text);
                                                setResumeText(text);
                                                setSuccessMessage("✅ Resume uploaded successfully!");
                                        } else {
                                                setErrorMessage("Text file is empty.");
                                        }
                                        setIsProcessing(false);
                                };
                                reader.readAsText(file);
                        } else {
                                setErrorMessage("Please upload a PDF or TXT file only.");
                                setUploadedFile(null);
                                setIsProcessing(false);
                        }
                } catch (error) {
                        console.error("File upload error:", error);
                        setErrorMessage("Failed to process file. Please try again.");
                        setIsProcessing(false);
                }
        };

        const handleTextSubmit = () => {
                if (!resumeText.trim()) {
                        setErrorMessage("Please enter your resume text.");
                        return;
                }
                localStorage.setItem('userResume', resumeText.trim());
                setSuccessMessage("Resume saved successfully!");
        };

        const handleClear = () => {
                setUploadedFile(null);
                setResumeText("");
                setSuccessMessage("");
                setErrorMessage("");
                localStorage.removeItem('userResume');
                // Clear the file input
                const fileInput = document.querySelector('input[type="file"]') as HTMLInputElement;
                if (fileInput) fileInput.value = '';
        };

        return (
                <section id="resume-upload" className="mx-auto max-w-5xl px-6 py-16">
                        <motion.div
                                initial={{ opacity: 0, y: 20 }}
                                whileInView={{ opacity: 1, y: 0 }}
                                transition={{ duration: 0.6 }}
                                viewport={{ once: true }}
                                className="rounded-[32px] border border-white/10 bg-gradient-to-br from-slate-900 to-slate-800 p-8 shadow-2xl"
                        >
                                <div className="text-center">
                                        <div className="inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-primary">
                                                <Upload className="h-3.5 w-3.5" /> Upload Your Resume
                                        </div>
                                        <h2 className="mt-4 text-2xl font-black md:text-3xl">Get Started in Seconds</h2>
                                        <p className="mx-auto mt-2 max-w-xl text-zinc-300">
                                                Upload your resume or paste your details to start matching with the best job opportunities.
                                        </p>
                                </div>

                                <div className="mt-8 flex justify-center gap-4">
                                        <Button
                                                variant={uploadMode === "file" ? "default" : "outline"}
                                                onClick={() => setUploadMode("file")}
                                                className={uploadMode === "file" ? "" : "border-white/20 text-white hover:bg-white/5"}
                                        >
                                                <Upload className="mr-2 h-4 w-4" /> Upload File
                                        </Button>
                                        <Button
                                                variant={uploadMode === "text" ? "default" : "outline"}
                                                onClick={() => setUploadMode("text")}
                                                className={uploadMode === "text" ? "" : "border-white/20 text-white hover:bg-white/5"}
                                        >
                                                <FileText className="mr-2 h-4 w-4" /> Paste Text
                                        </Button>
                                </div>

                                {uploadMode === "file" ? (
                                        <div className="mt-6">
                                                <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-white/20 bg-white/5 p-12 transition hover:border-primary/50 hover:bg-white/10">
                                                        <Upload className="h-12 w-12 text-zinc-400" />
                                                        <p className="mt-4 text-sm font-semibold text-white">
                                                                {uploadedFile ? uploadedFile.name : "Click to upload or drag and drop"}
                                                        </p>
                                                        <p className="mt-1 text-xs text-zinc-400">PDF or TXT (Max 10MB)</p>
                                                        <input
                                                                type="file"
                                                                accept=".pdf,.txt"
                                                                onChange={handleFileUpload}
                                                                className="hidden"
                                                                disabled={isProcessing}
                                                        />
                                                </label>
                                        </div>
                                ) : (
                                        <div className="mt-6">
                                                <textarea
                                                        value={resumeText}
                                                        onChange={(e) => setResumeText(e.target.value)}
                                                        placeholder="Paste your resume text here..."
                                                        className="w-full rounded-2xl border border-white/10 bg-slate-950/60 p-4 text-sm text-white placeholder-zinc-500 focus:border-primary/50 focus:outline-none focus:ring-2 focus:ring-primary/20"
                                                        rows={10}
                                                />
                                                <div className="mt-4 flex justify-end gap-3">
                                                        <Button variant="outline" onClick={handleClear} className="border-white/20 text-white hover:bg-white/5">
                                                                Clear
                                                        </Button>
                                                        <Button onClick={handleTextSubmit}>
                                                                Save Resume
                                                        </Button>
                                                </div>
                                        </div>
                                )}

                                {isProcessing && (
                                        <div className="mt-4 text-center text-sm text-zinc-400">
                                                Processing your resume...
                                        </div>
                                )}

                                {successMessage && (
                                        <div className="mt-4 flex items-center justify-center gap-2 rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm text-emerald-400">
                                                <CheckCircle2 className="h-5 w-5" />
                                                {successMessage}
                                        </div>
                                )}

                                {errorMessage && (
                                        <div className="mt-4 flex items-center justify-between gap-2 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-400">
                                                <span>{errorMessage}</span>
                                                <button onClick={() => setErrorMessage("")} aria-label="Close error message">
                                                        <X className="h-4 w-4" />
                                                </button>
                                        </div>
                                )}

                                {successMessage && (
                                        <div className="mt-6 text-center">
                                                <Link href="/dashboard">
                                                        <Button size="lg" className="gap-2">
                                                                Continue to Dashboard <ArrowRight className="h-4 w-4" />
                                                        </Button>
                                                </Link>
                                        </div>
                                )}
                        </motion.div>
                </section>
        );
}

function Cta() {
        return (
                <section className="mx-auto max-w-5xl px-6 pb-24">
                        <div className="rounded-[32px] border border-white/10 bg-gradient-to-br from-primary/20 via-purple-600/30 to-primary/20 p-10 text-center shadow-2xl shadow-primary/30">
                                <p className="text-xs uppercase tracking-[0.4em] text-white/80">Ready when you are</p>
                                <h2 className="mt-4 text-3xl font-black md:text-4xl">Spin up your AI job-search stack today.</h2>
                                <p className="mx-auto mt-3 max-w-2xl text-lg text-white/80">
                                        Deploy locally, wire into your existing workflow, and start ranking roles in under an hour. No waitlist, no mystery pricing.
                                </p>
                                <div className="mt-8 flex flex-col items-center justify-center gap-4 sm:flex-row">
                                        <Link href="/dashboard" className="w-full sm:w-auto">
                                                <Button size="lg" className="h-12 w-full gap-2 text-base font-semibold">
                                                        Launch Dashboard
                                                </Button>
                                        </Link>
                                        <Button
                                                size="lg"
                                                variant="outline"
                                                className="h-12 w-full border-white/40 bg-white/10 text-base font-semibold text-white hover:bg-white/20 sm:w-auto"
                                        >
                                                Book a walkthrough
                                        </Button>
                                </div>
                        </div>
                </section>
        );
}
