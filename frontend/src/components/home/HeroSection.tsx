"use client";

import { motion, useReducedMotion } from "framer-motion";
import Image from "next/image";
import { useTheme } from "next-themes";

/**
 * Hero section component for the home page
 * Displays logo, headline, subheadline, and value proposition
 */
export function HeroSection() {
  const shouldReduceMotion = useReducedMotion();
  const { theme } = useTheme();

  // Animation variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.2,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: shouldReduceMotion ? 0 : 20 },
    visible: { opacity: 1, y: 0 },
  };

  return (
    <section
      className="gradient-bg-hero min-h-screen flex items-center justify-center"
      aria-label="Hero section"
    >
      <motion.div
        className="max-w-6xl mx-auto px-4 text-center"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        {/* Logo - theme aware */}
        <motion.div variants={itemVariants} className="mb-8">
          <Image
            src="/images/O-Disha_dark.png"
            alt="O-Disha Logo"
            width={300}
            height={100}
            className="dark:hidden mx-auto"
            priority
          />
          <Image
            src="/images/O-Disha_White.png"
            alt="O-Disha Logo"
            width={300}
            height={100}
            className="hidden dark:block mx-auto"
            priority
          />
        </motion.div>

        {/* Headline */}
        <motion.h1
          variants={itemVariants}
          className="text-5xl md:text-6xl lg:text-7xl font-bold mb-6 gradient-text-primary"
        >
          Empower Your Career with AI
        </motion.h1>

        {/* Subheadline */}
        <motion.p
          variants={itemVariants}
          className="text-xl md:text-2xl text-muted-foreground mb-4"
        >
          Smart Pathways for Every BPUT Student
        </motion.p>

        {/* Value Proposition */}
        <motion.p
          variants={itemVariants}
          className="text-lg text-muted-foreground max-w-3xl mx-auto mb-12"
        >
          Transform your career journey with AI-powered recommendations,
          intelligent job matching, and data-driven insights. Join 10,000+
          students already using O-Disha.
        </motion.p>

        {/* Trust Indicators */}
        <motion.div
          variants={itemVariants}
          className="flex flex-wrap gap-8 justify-center text-sm text-muted-foreground"
        >
          <span>10,000+ Students</span>
          <span className="hidden md:inline">|</span>
          <span>100+ Colleges</span>
          <span className="hidden md:inline">|</span>
          <span>25% Placement Improvement</span>
        </motion.div>
      </motion.div>
    </section>
  );
}

