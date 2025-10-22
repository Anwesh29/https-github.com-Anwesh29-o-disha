"use client";

import { motion, useReducedMotion } from "framer-motion";
import Link from "next/link";
import { User, Briefcase, Building } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

/**
 * User type CTA section with 3 cards (Students, Employers, Universities)
 * Each card has a "View Dashboard" button that takes users directly to their respective dashboard
 */
export function UserTypeCTAs() {
  const shouldReduceMotion = useReducedMotion();

  const userTypes = [
    {
      icon: User,
      title: "For Students",
      description:
        "Discover your career path, build skills, and land your dream job with AI-powered guidance.",
      dashboardLink: "/student/dashboard",
      gradient: "from-blue-500 to-purple-500",
    },
    {
      icon: Briefcase,
      title: "For Employers",
      description:
        "Find the best candidates with intelligent matching, semantic search, and automated screening.",
      dashboardLink: "/employer/dashboard",
      gradient: "from-purple-500 to-pink-500",
    },
    {
      icon: Building,
      title: "For Universities",
      description:
        "Track placement metrics, identify at-risk students, and improve outcomes with data-driven insights.",
      dashboardLink: "/university/dashboard",
      gradient: "from-pink-500 to-red-500",
    },
  ];

  return (
    <section className="py-20 px-4 bg-muted/30">
      <div className="max-w-6xl mx-auto">
        {/* Section Title */}
        <h2 className="text-3xl font-bold text-center mb-8">Explore Dashboards</h2>

        {/* CTA Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {userTypes.map((userType, index) => {
            const Icon = userType.icon;
            return (
              <motion.div
                key={userType.title}
                initial={shouldReduceMotion ? {} : { opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: shouldReduceMotion ? 0 : index * 0.1 }}
                whileHover={
                  shouldReduceMotion
                    ? {}
                    : { scale: 1.03, transition: { duration: 0.2 } }
                }
                role="region"
                aria-label={`${userType.title} sign in options`}
              >
                <Card className="glass-card h-full hover:shadow-xl transition-shadow duration-200">
                  <CardHeader>
                    {/* Icon with gradient background */}
                    <div
                      className={`w-16 h-16 rounded-full bg-gradient-to-br ${userType.gradient} flex items-center justify-center mb-4 mx-auto`}
                    >
                      <Icon className="h-8 w-8 text-white" aria-hidden="true" />
                    </div>
                    <CardTitle className="text-2xl mb-2 text-center">
                      {userType.title}
                    </CardTitle>
                    <CardDescription className="text-sm text-center mb-6">
                      {userType.description}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {/* Dashboard access button */}
                    <Link
                      href={userType.dashboardLink}
                      className="w-full"
                      aria-label={`View ${userType.title.replace("For ", "")} dashboard`}
                    >
                      <Button variant="default" className="w-full">
                        View Dashboard
                      </Button>
                    </Link>
                  </CardContent>
                </Card>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

