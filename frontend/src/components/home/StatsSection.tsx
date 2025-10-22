"use client";

import { useEffect, useRef } from "react";
import { motion, useInView, useMotionValue, useSpring, animate } from "framer-motion";
import { Users, Building, TrendingUp, Clock } from "lucide-react";

interface StatProps {
  icon: React.ElementType;
  value: number;
  suffix?: string;
  label: string;
}

/**
 * Animated counter component
 */
function AnimatedStat({ icon: Icon, value, suffix = "", label }: StatProps) {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true });
  const count = useMotionValue(0);
  const rounded = useSpring(count, { stiffness: 100, damping: 20 });
  const displayValue = useMotionValue("0");

  useEffect(() => {
    if (isInView) {
      animate(count, value, { duration: 2 });
    }
  }, [isInView, value, count]);

  useEffect(() => {
    const unsubscribe = rounded.on("change", (latest) => {
      displayValue.set(Math.round(latest).toLocaleString());
    });
    return unsubscribe;
  }, [rounded, displayValue]);

  return (
    <motion.div
      ref={ref}
      className="text-center"
      whileHover={{ scale: 1.05 }}
      role="group"
    >
      <Icon className="h-8 w-8 text-primary mx-auto mb-4" aria-hidden="true" />
      <motion.div className="text-4xl font-bold mb-2">
        {isInView ? (
          <motion.span>{displayValue}</motion.span>
        ) : (
          "0"
        )}
        {suffix}
      </motion.div>
      <p className="text-sm text-muted-foreground">{label}</p>
    </motion.div>
  );
}

/**
 * Social proof statistics section with animated counters
 */
export function StatsSection() {
  const stats: StatProps[] = [
    {
      icon: Users,
      value: 10000,
      suffix: "+",
      label: "Active Students",
    },
    {
      icon: Building,
      value: 100,
      suffix: "+",
      label: "Partner Colleges",
    },
    {
      icon: TrendingUp,
      value: 25,
      suffix: "%",
      label: "Placement Improvement",
    },
    {
      icon: Clock,
      value: 80,
      suffix: "%",
      label: "Employer Time Savings",
    },
  ];

  return (
    <section className="bg-muted/30 py-16" aria-label="Platform statistics">
      <div className="max-w-6xl mx-auto px-4">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          {stats.map((stat) => (
            <AnimatedStat key={stat.label} {...stat} />
          ))}
        </div>
      </div>
    </section>
  );
}

