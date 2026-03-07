"use client"
import { formatDistanceToNow } from "date-fns";
import { useState, useEffect } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Accordion, AccordionItem, AccordionTrigger, AccordionContent } from '@/components/ui/accordion'
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuItem } from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Plus, ChevronDown, Menu, Ellipsis, Upload, X } from "lucide-react";
import { div } from "motion/react-client";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:5000';

interface Application {
        companyName: string;
        role: string;
        resumeLink: string;
        appliedAt: string;
}

// GenAI is handled server-side via the Flask API to avoid exposing keys and handle rate limits.

const applications = [
        {
                companyName: "Google",
                role: "Software Engineer",
                resumeLink: "https://yourserver.com/resumes/resume_Google.pdf",
                appliedAt: "2025-04-24T10:30:00Z",
        },
        {
                companyName: "Microsoft",
                role: "Backend Developer",
                resumeLink: "https://yourserver.com/resumes/resume_Microsoft.pdf",
                appliedAt: "2025-04-25T14:45:00Z",
        },
        {
                companyName: "Amazon",
                role: "Cloud Engineer",
                resumeLink: "https://yourserver.com/resumes/resume_Amazon.pdf",
                appliedAt: "2025-04-23T09:00:00Z",
        },
        {
                companyName: "Meta",
                role: "Frontend Developer",
                resumeLink: "https://yourserver.com/resumes/resume_Meta.pdf",
                appliedAt: "2025-04-26T07:15:00Z",
        },
];

export function ApplicationTable() {
        const [companyNames, setCompanyNames] = useState<string[]>([]);
        const [applications, setApplications] = useState([]);
        const [apiData, setApiData] = useState([]);
        const [loading, setLoading] = useState(true);
        const [questions, setQuestions] = useState<{ [key: string]: any }[]>([]);

        useEffect(() => {
                const fetchData = async () => {
                        try {
                                setLoading(true);
                                const response = await fetch(`${API_BASE}/api/logs`);
                                const data = await response.json();
                                
                                // Use actual data from logs
                                const generatedApplications = data.map((app: any) => ({
                                        companyName: app.company_name || "Unknown",
                                        role: "Software Engineer", // You could extract this from job_description if needed
                                        resumeLink: `${API_BASE}/resumes/${app.pdf_filename || `resume_${app.company_name}.pdf`}`,
                                        appliedAt: app.timestamp ? new Date(app.timestamp).toISOString() : new Date().toISOString(),
                                }));

                                setApplications(generatedApplications);
                                setApiData(data);
                        } catch (e) {
                                console.error("Error fetching resume logs:", e);
                                setApplications([]);
                                setApiData([]);
                        } finally {
                                setLoading(false);
                        }
                };

                fetchData();
        }, []);

        const enrichApplication = async (index: number) => {
                const application = apiData[index];
                if (!application) return;

                try {
                        const res = await fetch(`${API_BASE}/api/enrich`, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                        job_description: application['job_description'],
                                        yaml_content: application['yaml_content'],
                                }),
                        });
                        const out = await res.json();
                        
                        // Update only this application's data
                        const updatedData = [...apiData];
                        updatedData[index] = {
                                ...application,
                                questions: out?.questions ?? [],
                                areasOfInterest: out?.areasOfInterest ?? [],
                        };
                        setApiData(updatedData);
                } catch (e) {
                        console.error("Error enriching application:", e);
                }
        };

        if (loading) {
                return (
                        <div className="flex items-center justify-center py-10">
                                <p className="text-muted-foreground">Loading generated resumes...</p>
                        </div>
                );
        }

        if (applications.length === 0) {
                return (
                        <div className="text-center py-10">
                                <p className="text-muted-foreground">No resumes generated yet.</p>
                                <p className="text-sm text-muted-foreground mt-2">Go to "Job Listings" tab to generate resumes for jobs.</p>
                        </div>
                );
        }

        return (
                <div className="overflow-x-auto">
                        <Table>
                                <TableHeader>
                                        <TableRow>
                                                <TableHead>Company Name</TableHead>
                                                <TableHead>Role</TableHead>
                                                <TableHead>Posted</TableHead>
                                                <TableHead>Resume</TableHead>
                                                <TableHead>Options</TableHead>
                                        </TableRow>
                                </TableHeader>
                                <TableBody>
                                        {applications.map((application, index) => (
                                                <TableRow key={index}>
                                                        <TableCell>{application.companyName}</TableCell>
                                                        <TableCell>{application.role}</TableCell>
                                                        <TableCell>{formatDistanceToNow(new Date(application.appliedAt))} ago</TableCell>
                                                        <TableCell>
                                                                <Button asChild target="_blank" variant="link">
                                                                        <Link href={`${API_BASE}/resumes/resume_${application.companyName}.pdf`}>
                                                                                Download Resume
                                                                        </Link>
                                                                </Button>
                                                        </TableCell>
                                                        <TableCell>
                                                                <Dialog>
                                                                        <DialogTrigger asChild>
                                                                                <Button 
                                                                                        variant={"ghost"} 
                                                                                        size={"icon"}
                                                                                        onClick={() => {
                                                                                                // Load enrichment data when dialog is opened
                                                                                                if (!apiData[index]?.questions) {
                                                                                                        enrichApplication(index);
                                                                                                }
                                                                                        }}
                                                                                >
                                                                                        <Ellipsis />
                                                                                </Button>
                                                                        </DialogTrigger>
                                                                        <DialogContent>
                                                                                <h3 className="font-bold text-lg">{apiData[index]?.company_name || "Company"}</h3>
                                                                                <div className="flex flex-col">
                                                                                        <Accordion type="single" collapsible className="w-full">
                                                                                                <AccordionItem value="item-1">
                                                                                                        <AccordionTrigger className="text-sm font-bold">Questions to prepare</AccordionTrigger>
                                                                                                        <AccordionContent className="text-sm">
                                                                                                                <div className="flex flex-col">
                                                                                                                        {!apiData[index]?.questions ? (
                                                                                                                                <p className="text-muted-foreground text-xs">Loading questions...</p>
                                                                                                                        ) : apiData[index]?.questions?.length > 0 ? (
                                                                                                                                apiData[index].questions.map((question: string, qIndex: number) => (
                                                                                                                                        <div key={qIndex} className="mb-2">
                                                                                                                                                {qIndex + 1}. {question}
                                                                                                                                        </div>
                                                                                                                                ))
                                                                                                                        ) : (
                                                                                                                                <p className="text-muted-foreground text-xs">No questions available</p>
                                                                                                                        )}
                                                                                                                </div>
                                                                                                        </AccordionContent>
                                                                                                </AccordionItem>
                                                                                                <AccordionItem value="item-2">
                                                                                                        <AccordionTrigger className="text-sm font-bold">Potential Areas of Interest</AccordionTrigger>
                                                                                                        <AccordionContent className="text-sm">
                                                                                                                <div className="flex flex-col">
                                                                                                                        {!apiData[index]?.areasOfInterest ? (
                                                                                                                                <p className="text-muted-foreground text-xs">Loading areas...</p>
                                                                                                                        ) : apiData[index]?.areasOfInterest?.length > 0 ? (
                                                                                                                                apiData[index].areasOfInterest.map((area: string, aIndex: number) => (
                                                                                                                                        <div key={aIndex} className="mb-2">
                                                                                                                                                {aIndex + 1}. {area}
                                                                                                                                        </div>
                                                                                                                                ))
                                                                                                                        ) : (
                                                                                                                                <p className="text-muted-foreground text-xs">No areas available</p>
                                                                                                                        )}
                                                                                                                </div>
                                                                                                        </AccordionContent>
                                                                                                </AccordionItem>
                                                                                        </Accordion>
                                                                                </div>
                                                                        </DialogContent>
                                                                </Dialog>
                                                        </TableCell>
                                                </TableRow>
                                        ))}
                                </TableBody>
                        </Table>
                </div>
        );
};

function Navbar() {
        const [isOpen, setIsOpen] = useState(false);

        return (
                <nav className="flex items-center justify-between px-6 md:px-[10%] h-32">
                        <h3 className="text-lg font-extrabold text-black dark:text-white">
                                MatchMy<span className="text-primary">Resume</span>
                        </h3>

                        {/* Desktop Nav Links */}
                        {/* // <ul className="hidden md:flex items-center space-x-8"> */}
                        {/* //         <li>Home</li> */}
                        {/* //         <li>Features</li> */}
                        {/* //         <li>Pricing</li> */}
                        {/* //         <li>Blog</li> */}
                        {/* //         <li>Contact</li> */}
                        {/* // </ul> */}

                        {/* CTA */}
                        <div className="hidden md:flex gap-3 items-center">
                                <DropdownMenu>
                                        <DropdownMenuTrigger>
                                <Button variant={"outline"} className="font-semibold flex" asChild>
                                        <div className="flex justify-between items-center">
                                                Ayush
                                                <ChevronDown />                                                        </div>
                                                </Button>
                                        </DropdownMenuTrigger>
                                        <DropdownMenuContent>
                                                <DropdownMenuItem>
                                                        My Profile
                                                </DropdownMenuItem>
                                                <DropdownMenuItem className="cursor-pointer text-red-500 font-semibold" asChild>
                                                        <Link href="/">
                                                                Log Out
                                                        </Link>
                                                </DropdownMenuItem>
                                        </DropdownMenuContent>

                                </DropdownMenu>
                        </div>

                        {/* Mobile Menu Button */}
                        <button className="md:hidden" aria-label="Toggle menu" onClick={() => setIsOpen(!isOpen)}>
                                <Menu className="w-6 h-6" />
                        </button>

                        {/* Mobile Dropdown */}
                        {isOpen && (
                                <div className="absolute top-20 left-0 w-full bg-white shadow-md py-5 flex flex-col items-center space-y-4 md:hidden">
                                        <ul className="flex flex-col items-center space-y-4">
                                                <li>Home</li>
                                                <li>Features</li>
                                                <li>Pricing</li>
                                                <li>Blog</li>
                                                <li>Contact</li>
                                        </ul>
                                        <Button className="font-semibold border-2 bg-inherit" variant={"outline"}>
                                                Contact Sales
                                        </Button>
                                        <Button className="font-semibold">Sign Up</Button>
                                </div>
                        )}
                </nav>
        );
}

function AppliedJobs() {
        return (
                <div className="">
                        <h3 className="text-3xl font-extrabold text-black dark:text-white mb-8">
                                Resumes Generated
                        </h3>
                        <ApplicationTable />
                </div>
        )
}

export default function DashboardPage() {
        return (
                <>
                        <Navbar />
                        {/* Add tabs */}
                        <Tabs defaultValue="applied" className="mx-[10%]">
                                <TabsList className="justify-center">
                                        <TabsTrigger value="applied" className="">
                                                Generated Resumes
                                        </TabsTrigger>
                                        <TabsTrigger value="saved" className="">
                                                Job Listings
                                        </TabsTrigger>
                                </TabsList>
                                <TabsContent value="applied">
                                        <AppliedJobs />
                                </TabsContent>
                                <TabsContent value="saved">
                                        <JobListings />
                                </TabsContent>
                        </Tabs>
                </>
        )
}

interface MatchedJob {
        title: string;
        company: string;
        location: string;
        link: string;
        description: string;
        skills: string;
        skill_similarity_percentage: number;
        description_similarity_percentage: number;
        final_score: number;
}

function JobListings() {
        const [matchedJobs, setMatchedJobs] = useState<MatchedJob[]>([]);
        const [loading, setLoading] = useState(false);
        const [scraping, setScraping] = useState(false);
        const [generatingResume, setGeneratingResume] = useState<{ [key: number]: boolean }>({});
        const [error, setError] = useState<string>("");
        const [successMessage, setSuccessMessage] = useState<string>("");
        const [totalJobs, setTotalJobs] = useState<number>(0);
        const [userUploadedResume, setUserUploadedResume] = useState<string>("");
        const [showResumeSource, setShowResumeSource] = useState(false);
        const [sendingWhatsApp, setSendingWhatsApp] = useState(false);
        const [phoneNumber, setPhoneNumber] = useState("+919773800601");

        // Check for uploaded resume on component mount
        useEffect(() => {
                const uploadedResume = localStorage.getItem('userResume');
                if (uploadedResume) {
                        setUserUploadedResume(uploadedResume);
                }
                
                // Load saved phone number if exists
                const savedPhone = localStorage.getItem('whatsappPhone');
                if (savedPhone) {
                        setPhoneNumber(savedPhone);
                }
        }, []);

        // Candidate info - FALLBACK when no resume is uploaded
        const candidateInfo = `
My Name is Ayush Singh
My Age is 21
I am a student studying in 2nd year @ Jaypee University, Noida
I am pursuing B.Tech in Computer Science and Engineering

I did my schooling from Father Agnel School, New Delhi 

My email is singh.ayush2804@gmail.com
My phone number is +91 98990040000
My github profile is: https://github.com/AyushSingh
My LinkedIn profile is: https://www.linkedin.com/in/Ayush2804/
My Twitter profile is: https://twitter.com/Ayush_2804

My skills are:
Python
JavaScript
React.js
Node.js
Express.js
Web Scraping

I am working as a mobile developer at a startup called "SageAI" for 1 month (March 2025 - Present), using react native to build the frontend and express.js and nest.js for the backend.

A few of my projects are:
1. A manga downloader that scrapes mangafox and mangaplus and downloads the manga in pdf format. Using python and beautifulsoup4.
2. A trainer for Hollow Knight, a game that helps you to get all the charms and upgrades in the game. Using python and pyautogui.
3. A web app that connects with WhatsApp and helps you monitor your daily Blood Pressure and suggests further steps. Using Next.js, Supabase, and Twilio.
4. A web app that allows job recruiters to list jobs with their requirements, it then generates a test for the candidates and evaluates them. Using Next.js, Supabase, and Gemini API.

I am fluent in English and Hindi and know a bit of french (conversational)
`.trim();

        const handleClearUploadedResume = () => {
                localStorage.removeItem('userResume');
                setUserUploadedResume("");
                setSuccessMessage("Switched back to default resume. Upload a new one on the landing page.");
        };

        const fetchMatchedJobs = async () => {
                setLoading(true);
                setError("");
                try {
                        // Use uploaded resume if available, otherwise use hardcoded candidateInfo
                        const resumeYaml = userUploadedResume || candidateInfo;

                        // Call the match-jobs endpoint
                        const res = await fetch(`${API_BASE}/api/match-jobs`, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                        resume_text: resumeYaml,
                                        top_k: 20
                                }),
                        });

                        if (!res.ok) {
                                const errorData = await res.json();
                                throw new Error(errorData.error || "Failed to match jobs");
                        }

                        const data = await res.json();
                        setMatchedJobs(data.matched_jobs || []);
                        setTotalJobs(data.total_jobs || 0);
                } catch (e: any) {
                        setError(e.message || "Failed to fetch matched jobs. Is the API running?");
                        console.error("Error fetching matched jobs:", e);
                } finally {
                        setLoading(false);
                }
        }

        const handleScrapeJobs = async () => {
                setScraping(true);
                setError("");
                setSuccessMessage("");
                try {
                        const res = await fetch(`${API_BASE}/api/scrape-jobs`, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                        interests: ["machine learning", "web development", "software development"],
                                        max_per_source: 10
                                }),
                        });

                        const data = await res.json();
                        
                        if (data.success) {
                                setSuccessMessage(data.message || `Successfully scraped ${data.jobs_scraped} jobs!`);
                                // Refresh matched jobs after scraping
                                setTimeout(() => {
                                        fetchMatchedJobs();
                                }, 1000);
                        } else {
                                setError(data.error || data.message || "Failed to scrape jobs");
                        }
                } catch (e: any) {
                        setError(e.message || "Failed to scrape jobs. Is the API running?");
                        console.error("Error scraping jobs:", e);
                } finally {
                        setScraping(false);
                }
        };

        const handleSendWhatsAppAlert = async () => {
                if (matchedJobs.length === 0) {
                        setError("No matched jobs to send. Please match jobs first.");
                        return;
                }

                if (!phoneNumber || phoneNumber.trim() === "") {
                        setError("Please enter a valid phone number.");
                        return;
                }

                setSendingWhatsApp(true);
                setError("");
                setSuccessMessage("");

                try {
                        // Save phone number for future use
                        localStorage.setItem('whatsappPhone', phoneNumber);

                        // Get top 2 jobs
                        const topJobs = matchedJobs.slice(0, 2);

                        const res = await fetch(`${API_BASE}/api/send-whatsapp-alert`, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                        phone_number: phoneNumber,
                                        top_jobs: topJobs
                                }),
                        });

                        const data = await res.json();

                        if (data.success) {
                                setSuccessMessage(`✅ WhatsApp alert sent successfully to ${phoneNumber}!`);
                        } else {
                                setError(data.error || "Failed to send WhatsApp alert");
                        }
                } catch (e: any) {
                        setError(e.message || "Failed to send WhatsApp alert. Is the API running?");
                        console.error("Error sending WhatsApp alert:", e);
                } finally {
                        setSendingWhatsApp(false);
                }
        };

        const handleGenerateResume = async (job: MatchedJob, index: number) => {
                setGeneratingResume(prev => ({ ...prev, [index]: true }));
                setError("");
                setSuccessMessage("");
                try {
                        // Use uploaded resume if available, otherwise fall back to default
                        const resumeToUse = userUploadedResume || candidateInfo;
                        
                        const res = await fetch(`${API_BASE}/api/generate-resume`, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                        candidate_info: resumeToUse,
                                        job_description: job.description,
                                        company_name: job.company || "Company"
                                }),
                        });

                        const data = await res.json();
                        
                        if (data.success) {
                                setSuccessMessage(`Resume generated for ${job.company}! Check the "Generated Resumes" tab.`);
                                if (data.warning) {
                                        setSuccessMessage(prev => `${prev} Note: ${data.warning}`);
                                }
                        } else {
                                // Check if it's a rate limit error
                                if (res.status === 429) {
                                        setError(`⚠️ API Rate Limit Reached: ${data.error || "You've hit the daily limit for resume generation. Please try again later."}`);
                                } else {
                                        setError(data.error || "Failed to generate resume");
                                }
                        }
                } catch (e: any) {
                        setError(e.message || "Failed to generate resume. Is the API running?");
                        console.error("Error generating resume:", e);
                } finally {
                        setGeneratingResume(prev => ({ ...prev, [index]: false }));
                }
        };

        // Removed auto-fetch on mount - user must click "Match Jobs" button to trigger matching
        // This prevents unnecessary API calls every time the page loads
        // useEffect(() => {
        //         fetchMatchedJobs();
        // }, []);

        const getScoreColor = (score: number) => {
                if (score >= 70) return "text-green-600 dark:text-green-400";
                if (score >= 50) return "text-yellow-600 dark:text-yellow-400";
                return "text-red-600 dark:text-red-400";
        };

        return (
                <div>
                        <div className="flex justify-between items-center">
                                <div className="mt-5">
                                        <h3 className="text-3xl font-extrabold text-black dark:text-white">
                                                Matched Job Listings
                                        </h3>
                                        <p className="text-muted-foreground font-medium mt-1">
                                                AI-powered job matching based on your resume. Showing top matches ranked by similarity score.
                                        </p>
                                        {totalJobs > 0 && (
                                                <p className="text-sm text-muted-foreground mt-1">
                                                        Matched {matchedJobs.length} of {totalJobs} total jobs
                                                </p>
                                        )}
                                        {userUploadedResume && (
                                                <div className="mt-2 flex items-center gap-2">
                                                        <span className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">
                                                                <Upload className="h-3 w-3" /> Using Your Uploaded Resume
                                                        </span>
                                                        <Button 
                                                                variant="ghost" 
                                                                size="sm"
                                                                onClick={handleClearUploadedResume}
                                                                className="h-6 px-2 text-xs"
                                                        >
                                                                <X className="mr-1 h-3 w-3" /> Clear
                                                        </Button>
                                                </div>
                                        )}
                                </div>

                                <div className="flex gap-2 items-center">
                                        {matchedJobs.length > 0 && (
                                                <div className="flex gap-2 items-center mr-2">
                                                        <input
                                                                type="tel"
                                                                value={phoneNumber}
                                                                onChange={(e) => setPhoneNumber(e.target.value)}
                                                                placeholder="+919773800601"
                                                                className="h-10 rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring w-40"
                                                        />
                                                        <Button
                                                                variant="default"
                                                                className="bg-green-600 hover:bg-green-700 font-bold w-14 h-10 p-0 flex items-center justify-center"
                                                                onClick={handleSendWhatsAppAlert}
                                                                disabled={sendingWhatsApp}
                                                                title="Send Top 2 Jobs to WhatsApp"
                                                        >
                                                                {sendingWhatsApp ? (
                                                                        <span className="text-xs">...</span>
                                                                ) : (
                                                                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-6 h-6">
                                                                                <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>
                                                                        </svg>
                                                                )}
                                                        </Button>
                                                </div>
                                        )}
                                        <TooltipProvider>
                                                <Tooltip>
                                                        <TooltipTrigger asChild>
                                                                <Button 
                                                                        className="font-bold" 
                                                                        onClick={fetchMatchedJobs}
                                                                        disabled={loading}
                                                                >
                                                                        {loading ? "Matching..." : <><Plus /> Match Jobs</>}
                                                                </Button>
                                                        </TooltipTrigger>
                                                        <TooltipContent>
                                                                Match jobs with your resume using AI
                                                        </TooltipContent>
                                                </Tooltip>
                                        </TooltipProvider>
                                        <TooltipProvider>
                                                <Tooltip>
                                                        <TooltipTrigger asChild>
                                                                <Button 
                                                                        variant="outline"
                                                                        className="font-bold" 
                                                                        onClick={handleScrapeJobs}
                                                                        disabled={scraping}
                                                                >
                                                                        {scraping ? "Scraping..." : <><Plus /> Scrape New Jobs</>}
                                                                </Button>
                                                        </TooltipTrigger>
                                                        <TooltipContent>
                                                                Scrape fresh jobs from Internshala and Remotive
                                                        </TooltipContent>
                                                </Tooltip>
                                        </TooltipProvider>
                                </div>
                        </div>

                        {error && (
                                <div className="mt-5 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                                        <p className="text-red-600 dark:text-red-400">{error}</p>
                                </div>
                        )}

                        {successMessage && (
                                <div className="mt-5 p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg">
                                        <p className="text-green-600 dark:text-green-400">{successMessage}</p>
                                </div>
                        )}

                        <div className="mt-5 border-1 border-t pb-12">
                                {loading ? (
                                        <div className="mt-5 text-center py-10">
                                                <p className="text-muted-foreground">Matching jobs with your resume...</p>
                                        </div>
                                ) : matchedJobs.length > 0 ? (
                                        <div className="overflow-x-auto mt-5">
                                                <Table>
                                                        <TableHeader>
                                                                <TableRow>
                                                                        <TableHead>Rank</TableHead>
                                                                        <TableHead>Title</TableHead>
                                                                        <TableHead>Company</TableHead>
                                                                        <TableHead>Location</TableHead>
                                                                        <TableHead>Match Score</TableHead>
                                                                        <TableHead>Skill Match</TableHead>
                                                                        <TableHead>Description Match</TableHead>
                                                                        <TableHead>Actions</TableHead>
                                                                </TableRow>
                                                        </TableHeader>
                                                        <TableBody>
                                                                {matchedJobs.map((job, index) => (
                                                                        <TableRow key={index}>
                                                                                <TableCell className="font-medium">{index + 1}</TableCell>
                                                                                <TableCell className="font-semibold">{job.title}</TableCell>
                                                                                <TableCell>{job.company || "N/A"}</TableCell>
                                                                                <TableCell>{job.location || "N/A"}</TableCell>
                                                                                <TableCell>
                                                                                        <span className={`font-bold ${getScoreColor(job.final_score)}`}>
                                                                                                {job.final_score.toFixed(1)}%
                                                                                        </span>
                                                                                </TableCell>
                                                                                <TableCell>
                                                                                        <span className={getScoreColor(job.skill_similarity_percentage)}>
                                                                                                {job.skill_similarity_percentage.toFixed(1)}%
                                                                                        </span>
                                                                                </TableCell>
                                                                                <TableCell>
                                                                                        <span className={getScoreColor(job.description_similarity_percentage)}>
                                                                                                {job.description_similarity_percentage.toFixed(1)}%
                                                                                        </span>
                                                                                </TableCell>
                                                                                <TableCell>
                                                                                        <div className="flex gap-2">
                                                                                                {job.link && (
                                                                                                        <Button asChild variant="link" size="sm">
                                                                                                                <Link href={job.link} target="_blank">
                                                                                                                        View Job
                                                                                                                </Link>
                                                                                                        </Button>
                                                                                                )}
                                                                                                <Button 
                                                                                                        variant="default" 
                                                                                                        size="sm"
                                                                                                        onClick={() => handleGenerateResume(job, index)}
                                                                                                        disabled={generatingResume[index]}
                                                                                                >
                                                                                                        {generatingResume[index] ? "Generating..." : "Generate Resume"}
                                                                                                </Button>
                                                                                        </div>
                                                                                </TableCell>
                                                                        </TableRow>
                                                                ))}
                                                        </TableBody>
                                                </Table>
                                        </div>
                                ) : !error && (
                                        <div className="mt-5 text-center py-10">
                                                <p className="text-muted-foreground mb-4">No matched jobs found.</p>
                                                <p className="text-sm text-muted-foreground">
                                                        Click "Scrape New Jobs" to get fresh job listings, then click "Match Jobs" to see your matches.
                                                </p>
                                        </div>
                                )}
                        </div>
                </div>
        )
}
