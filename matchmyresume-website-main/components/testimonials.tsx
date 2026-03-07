"use client";

import React from "react";
import { Card, CardContent } from "@/components/ui/card";
import {
        Carousel,
        CarouselContent,
        CarouselItem,
} from "@/components/ui/carousel";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import Autoplay from "embla-carousel-autoplay";

const testimonials = [
        {
                name: "Rina Kapoor",
                role: "Product Manager, RazorpayX",
                content:
                        "We wired MatchMyResume into our hiring Notion in a day. The AI similarity scores helped my team prioritise 30+ inbound resumes without bias.",
                image: "https://i.pravatar.cc/150?img=12",
        },
        {
                name: "Alex Martins",
                role: "Founding Engineer, YC W24",
                content:
                        "The scraper + matcher combo is lethal. I wake up to a ranked list of roles that actually need my stack, plus a resume link already tailored.",
                image: "https://i.pravatar.cc/150?img=33",
        },
        {
                name: "Sanya Deshmukh",
                role: "Talent Ops, SaaS Series A",
                content:
                        "Critical-skill guardrails saved us countless hours. If a Golang role lacks the necessary backend depth, it simply doesn’t hit our queue.",
                image: "https://i.pravatar.cc/150?img=45",
        },
        {
                name: "Miguel Alvarez",
                role: "Design Lead, Remote",
                content:
                        "Sending tracked resumes directly from the dashboard is gold. Interview prep prompts show up next to every job for coaching sessions.",
                image: "https://i.pravatar.cc/150?img=27",
        },
        {
                name: "Harini Iyer",
                role: "Career Coach",
                content:
                        "My cohort scrapes from Internshala nightly, runs matching in the morning, and we review the dashboard during standups. It just works.",
                image: "https://i.pravatar.cc/150?img=16",
        },
        {
                name: "Noah Bennett",
                role: "Full-stack Developer",
                content:
                        "Instead of copying descriptions into ChatGPT, I hit 'Match Jobs'. Best-fit roles surface with clear reasoning and a PDF ready to go.",
                image: "https://i.pravatar.cc/150?img=51",
        },
];


const TestimonialsCarousel = () => {
        return (
                <div className="mb-24 mt-24 rounded-[32px] border border-white/10 bg-white/5 px-6 py-12 shadow-2xl shadow-primary/20">
                        <h2 className="mb-4 text-center text-4xl font-black">
                                Operators shipping faster with MatchMyResume
                        </h2>
                        <p className="mb-8 text-center text-base text-zinc-300">
                                PMs, founders and indie hackers use our stack to scrape, tailor and share resumes without duct tape.
                        </p>

                        <Carousel
                                plugins={[
                                        Autoplay({
                                                delay: 2000,
                                        }),
                                ]}
                                className="mx-auto w-full"
                        >
                                <CarouselContent>
                                        {testimonials.map((testimonial, index) => (
                                                <CarouselItem key={index} className="md:basis-1/2 lg:basis-1/3">
                                                        <Card className="h-full border-white/10 bg-slate-950/70 text-white">
                                                                <CardContent className="flex h-full flex-col justify-between p-6">
                                                                        <p className="mb-4 text-sm text-zinc-300">
                                                                                &quot;{testimonial.content}&quot;
                                                                        </p>
                                                                        <div className="mt-4 flex items-center">
                                                                                <Avatar className="mr-4 h-12 w-12">
                                                                                        <AvatarImage
                                                                                                src={testimonial.image}
                                                                                                alt={testimonial.name}
                                                                                        />
                                                                                        <AvatarFallback>
                                                                                                {testimonial.name
                                                                                                        .split(" ")
                                                                                                        .map((n) => n[0])
                                                                                                        .join("")}
                                                                                        </AvatarFallback>
                                                                                </Avatar>
                                                                                <div className="space-y-1">
                                                                                        <p className="font-semibold text-white">{testimonial.name}</p>
                                                                                        <p className="text-xs uppercase tracking-wide text-zinc-400">{testimonial.role}</p>
                                                                                </div>
                                                                        </div>
                                                                </CardContent>
                                                        </Card>
                                                </CarouselItem>
                                        ))}
                                </CarouselContent>
                        </Carousel>
                </div>
        );
};

export default TestimonialsCarousel;

