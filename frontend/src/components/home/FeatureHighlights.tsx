"use client";

import { motion, useReducedMotion } from "framer-motion";
import { GraduationCap, Briefcase, Building } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

/**
 * Feature highlights component showcasing key features
 * for students, employers, and universities in a 3-column grid
 */
export function FeatureHighlights() {
  const shouldReduceMotion = useReducedMotion();

  const features = [
    {
      icon: GraduationCap,
      title: "AI-Powered Career Guidance",
      description:
        "Get personalized career recommendations, skill gap analysis, and intelligent job matching based on your unique profile.",
      items: [
        "Career Readiness Score (0-100)",
        "Personalized Learning Roadmaps",
        "AI Job Matching (95% accuracy)",
        "Mock Interview Practice",
      ],
      gradient: "from-blue-500 to-purple-500",
    },
    {
      icon: Briefcase,
      title: "Intelligent Candidate Matching",
      description:
        "Find the best candidates with AI-powered ranking, semantic search, and automated screening.",
      items: [
        "Smart Candidate Ranking",
        "Natural Language Search",
        "80% Time Savings",
        "Application Analytics",
      ],
      gradient: "from-purple-500 to-pink-500",
    },
    {
      icon: Building,
      title: "Data-Driven Placement Analytics",
      description:
        "Track placement metrics, identify at-risk students, and implement targeted interventions with real-time analytics.",
      items: [
        "Real-time Placement Metrics",
        "At-Risk Student Identification",
        "Intervention Recommendations",
        "Automated Reporting",
      ],
      gradient: "from-pink-500 to-red-500",
    },
  ];

  return (
    <section className="py-20 px-4">
      <div className="max-w-6xl mx-auto">
        {/* Section Title */}
        <h2 className="text-3xl md:text-4xl font-bold text-center mb-12">
          Why Choose O-Disha?
        </h2>

        {/* Feature Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <motion.article
                key={feature.title}
                initial={shouldReduceMotion ? {} : { opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: shouldReduceMotion ? 0 : index * 0.1 }}
                whileHover={
                  shouldReduceMotion
                    ? {}
                    : { scale: 1.05, transition: { duration: 0.2 } }
                }
              >
                <Card className="glass-card h-full hover:shadow-xl transition-shadow duration-200">
                  <CardHeader>
                    {/* Icon with gradient background */}
                    <div
                      className={`w-16 h-16 rounded-full bg-gradient-to-br ${feature.gradient} flex items-center justify-center mb-4`}
                    >
                      <Icon className="h-8 w-8 text-white" aria-hidden="true" />
                    </div>
                    <CardTitle className="text-2xl mb-3">
                      {feature.title}
                    </CardTitle>
                    <CardDescription className="text-sm">
                      {feature.description}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {feature.items.map((item) => (
                        <li
                          key={item}
                          className="flex items-center text-sm text-muted-foreground"
                        >
                          <span className="mr-2">•</span>
                          {item}
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </motion.article>
            );
          })}
        </div>
      </div>
    </section>
  );
}

