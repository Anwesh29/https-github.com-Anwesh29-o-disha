"use client";

import { useQuery, useMutation } from "@tanstack/react-query";
import api from "@/lib/api";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/ui/error-state";
import { CRSCard } from "@/components/crs/CRSCard";
import { StudentTour } from "@/components/onboarding/student-tour";
import { useToast } from "@/hooks/use-toast";
import Link from "next/link";
import { User, Briefcase, Award, FileText, MessageSquare } from "lucide-react";
import dynamic from "next/dynamic";
import { motion, useReducedMotion } from "framer-motion";

// Lazy load heavy chart components to reduce initial bundle size
const CRSTrendChart = dynamic(() => import("@/components/crs/CRSTrendChart").then(mod => ({ default: mod.CRSTrendChart })), {
  loading: () => (
    <Card>
      <CardHeader>
        <Skeleton className="h-4 w-32" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-64 w-full" />
      </CardContent>
    </Card>
  ),
  ssr: false,
});

const SalaryPredictionCard = dynamic(() => import("@/components/predictions/SalaryPredictionCard").then(mod => ({ default: mod.SalaryPredictionCard })), {
  loading: () => (
    <Card>
      <CardHeader>
        <Skeleton className="h-4 w-32" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-48 w-full" />
      </CardContent>
    </Card>
  ),
  ssr: false,
});

const PlacementProbabilityCard = dynamic(() => import("@/components/predictions/PlacementProbabilityCard").then(mod => ({ default: mod.PlacementProbabilityCard })), {
  loading: () => (
    <Card>
      <CardHeader>
        <Skeleton className="h-4 w-32" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-48 w-full" />
      </CardContent>
    </Card>
  ),
  ssr: false,
});

const InterviewScoreCard = dynamic(() => import("@/components/interview/InterviewScoreCard"), {
  loading: () => (
    <Card>
      <CardHeader>
        <Skeleton className="h-4 w-32" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-48 w-full" />
      </CardContent>
    </Card>
  ),
  ssr: false,
});

interface StudentProfile {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  profile_completeness: number;
  career_readiness_score: number | null;
  skills: Array<any>;
  certifications: Array<any>;
  projects: Array<any>;
}

export default function DashboardPage() {
  const { toast } = useToast();
  const shouldReduceMotion = useReducedMotion();

  // Animation variants - defined early to be used in demo mode
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: shouldReduceMotion ? 0 : 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: shouldReduceMotion ? 0 : 0.3,
      },
    },
  };

  const cardHoverVariants = shouldReduceMotion ? {} : {
    scale: 1.02,
    transition: { duration: 0.2 },
  };

  const cardTapVariants = shouldReduceMotion ? {} : {
    scale: 0.98,
  };

  const { data: profile, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["student-profile"],
    queryFn: async () => {
      const response = await api.get<StudentProfile>(
        "/api/students/me/profile"
      );
      return response.data;
    },
    retry: false, // Don't retry on auth failure
  });

  const { data: crsData, isLoading: crsLoading, refetch: refetchCRS } = useQuery({
    queryKey: ["student-crs"],
    queryFn: async () => {
      const response = await api.get("/api/students/me/career-readiness-score");
      return response.data;
    },
    enabled: !!profile,
  });

  const { data: crsTrend, isLoading: trendLoading } = useQuery({
    queryKey: ["student-crs-trend"],
    queryFn: async () => {
      const response = await api.get("/api/students/me/career-readiness-score/trend");
      return response.data;
    },
    enabled: !!profile,
    staleTime: 5 * 60 * 1000, // 5 minutes - trend data doesn't change frequently
  });

  const { data: salaryData, isLoading: salaryLoading } = useQuery({
    queryKey: ["salary-prediction"],
    queryFn: async () => {
      const response = await api.post("/api/predictions/salary", { include_confidence: true });
      return response.data;
    },
    enabled: !!profile,
    staleTime: 5 * 60 * 1000, // 5 minutes - predictions can be cached longer
  });

  const { data: placementData, isLoading: placementLoading } = useQuery({
    queryKey: ["placement-probability"],
    queryFn: async () => {
      const response = await api.post("/api/predictions/placement-probability");
      return response.data;
    },
    enabled: !!profile,
    staleTime: 5 * 60 * 1000, // 5 minutes - predictions can be cached longer
  });

  const { data: interviewStats, isLoading: interviewLoading } = useQuery({
    queryKey: ["interview-stats"],
    queryFn: async () => {
      const response = await api.get("/api/interview-bot/sessions/history");
      return response.data;
    },
    enabled: !!profile,
  });

  const recalculateMutation = useMutation({
    mutationFn: async () => {
      const response = await api.post("/api/students/me/career-readiness-score/recalculate");
      return response.data;
    },
    onSuccess: () => {
      toast({
        title: "Success",
        description: "CRS recalculation triggered. This may take a few moments.",
      });
      setTimeout(() => refetchCRS(), 5000);
    },
    onError: () => {
      toast({
        title: "Error",
        description: "Failed to trigger CRS recalculation.",
        variant: "destructive",
      });
    },
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Skeleton key={i} className="h-32 w-full" />
          ))}
        </div>
        <Skeleton className="h-64 w-full" />
        <div className="grid gap-6 md:grid-cols-2">
          <Skeleton className="h-80 w-full" />
          <Skeleton className="h-80 w-full" />
        </div>
      </div>
    );
  }

  // Demo mode - show mock data for unauthenticated users
  if (isError) {
    // Mock demo profile for showcase
    const demoProfile = {
      id: "demo",
      email: "demo@student.com",
      first_name: "Demo",
      last_name: "Student",
      profile_completeness: 75,
      career_readiness_score: 68,
      skills: [
        { name: "Python" }, { name: "JavaScript" }, { name: "React" },
        { name: "SQL" }, { name: "Git" }
      ],
      certifications: [
        { name: "AWS Certified" }, { name: "Google Analytics" }
      ],
      projects: [
        { name: "E-commerce Platform" },
        { name: "ML Prediction Model" },
        { name: "Mobile App" }
      ],
    };

    const demoCrsData = {
      total_score: 68,
      technical_skills_score: 72,
      soft_skills_score: 65,
      certifications_score: 70,
      projects_score: 68,
      experience_score: 60,
    };

    return (
      <motion.div
        className="space-y-6"
        initial="hidden"
        animate="visible"
        variants={containerVariants}
      >
        {/* Demo Banner */}
        <Card className="border-2 border-primary bg-primary/5">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold">🎯 Demo Mode - Showcasing O-Disha Features</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  You're viewing sample data. Sign in to access your personalized dashboard.
                </p>
              </div>
              <div className="flex gap-2">
                <Link href="/login?type=student">
                  <Button size="sm">Sign In</Button>
                </Link>
                <Link href="/signup">
                  <Button size="sm" variant="outline">Create Account</Button>
                </Link>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Welcome Section */}
        <motion.div variants={itemVariants}>
          <h1 className="text-3xl font-bold">
            Welcome to O-Disha, {demoProfile.first_name}!
          </h1>
          <p className="text-muted-foreground">
            Here&apos;s an overview of your profile and activities
          </p>
        </motion.div>

        {/* Stats Cards */}
        <motion.div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4" variants={itemVariants}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Profile Completeness
              </CardTitle>
              <User className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {demoProfile.profile_completeness}%
              </div>
              <div className="mt-2 h-2 bg-muted rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary"
                  style={{ width: `${demoProfile.profile_completeness}%` }}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Career Readiness
              </CardTitle>
              <Award className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {demoProfile.career_readiness_score}/100
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Good progress! Keep building skills
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Skills</CardTitle>
              <Award className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{demoProfile.skills.length}</div>
              <p className="text-xs text-muted-foreground mt-1">
                Skills added to your profile
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Projects</CardTitle>
              <Briefcase className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{demoProfile.projects.length}</div>
              <p className="text-xs text-muted-foreground mt-1">
                Projects showcased
              </p>
            </CardContent>
          </Card>
        </motion.div>

        {/* CRS Demo Card */}
        <motion.div variants={itemVariants}>
          <Card>
            <CardHeader>
              <CardTitle>Career Readiness Score (CRS)</CardTitle>
              <CardDescription>
                AI-powered assessment of your job readiness
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-bold">{demoCrsData.total_score}/100</span>
                  <Badge variant="secondary">Good Standing</Badge>
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Technical Skills</span>
                    <span className="font-semibold">{demoCrsData.technical_skills_score}/100</span>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div className="h-full bg-blue-500" style={{ width: `${demoCrsData.technical_skills_score}%` }} />
                  </div>

                  <div className="flex justify-between text-sm">
                    <span>Soft Skills</span>
                    <span className="font-semibold">{demoCrsData.soft_skills_score}/100</span>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div className="h-full bg-green-500" style={{ width: `${demoCrsData.soft_skills_score}%` }} />
                  </div>

                  <div className="flex justify-between text-sm">
                    <span>Projects</span>
                    <span className="font-semibold">{demoCrsData.projects_score}/100</span>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div className="h-full bg-purple-500" style={{ width: `${demoCrsData.projects_score}%` }} />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Quick Actions */}
        <motion.div variants={itemVariants}>
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
              <CardDescription>
                Manage your profile and career journey
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground mb-4">
                Sign in to access all features including profile editing, skill management, interview prep, and more.
              </p>
              <div className="flex gap-4">
                <Link href="/login?type=student">
                  <Button>Sign In to Continue</Button>
                </Link>
                <Link href="/signup">
                  <Button variant="outline">Create Free Account</Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </motion.div>
    );
  }

  if (!profile) {
    return (
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Welcome to O-Disha</CardTitle>
            <CardDescription>
              Please sign in to access your student dashboard
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/login?type=student">
              <Button>Sign In</Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <motion.div
      className="space-y-6"
      initial="hidden"
      animate="visible"
      variants={containerVariants}
    >
      {/* Onboarding Tour */}
      <StudentTour />
      
      {/* Welcome Section */}
      <motion.div variants={itemVariants}>
        <h1 className="text-3xl font-bold">
          Welcome back, {profile.first_name}!
        </h1>
        <p className="text-muted-foreground">
          Here&apos;s an overview of your profile and activities
        </p>
      </motion.div>

      {/* Stats Cards */}
      <motion.div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4" variants={itemVariants}>
        <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Profile Completeness
              </CardTitle>
              <User className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {profile.profile_completeness}%
              </div>
              <div className="mt-2 h-2 bg-muted rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary"
                  style={{ width: `${profile.profile_completeness}%` }}
                />
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                Career Readiness
              </CardTitle>
              <Award className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {profile.career_readiness_score
                  ? `${profile.career_readiness_score}/100`
                  : "Not calculated"}
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Complete your profile to calculate
              </p>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Skills</CardTitle>
              <Award className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{profile.skills.length}</div>
              <p className="text-xs text-muted-foreground mt-1">
                Skills added to your profile
              </p>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Projects</CardTitle>
              <Briefcase className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{profile.projects.length}</div>
              <p className="text-xs text-muted-foreground mt-1">
                Projects showcased
              </p>
            </CardContent>
          </Card>
        </motion.div>
      </motion.div>

      {/* Career Readiness Score Section */}
      <motion.div className="grid gap-6 md:grid-cols-2" variants={itemVariants}>
        <div data-tour="crs-card">
          <CRSCard
            crsData={crsData}
            isLoading={crsLoading}
            onRecalculate={() => recalculateMutation.mutate()}
          />
        </div>
        <CRSTrendChart trendData={crsTrend} isLoading={trendLoading} />
      </motion.div>

      {/* Predictive Analytics Section */}
      <motion.div data-tour="predictive-analytics" variants={itemVariants}>
        <h2 className="text-2xl font-bold mb-4">Predictive Analytics</h2>
        <div className="grid gap-6 md:grid-cols-2">
          <SalaryPredictionCard
            salaryData={salaryData}
            isLoading={salaryLoading}
            studentId={profile?.id || ""}
          />
          <PlacementProbabilityCard
            probabilityData={placementData}
            isLoading={placementLoading}
          />
        </div>
      </motion.div>

      {/* Interview Preparation Section */}
      <motion.div data-tour="interview-preparation" variants={itemVariants}>
        <h2 className="text-2xl font-bold mb-4">Interview Preparation</h2>
        <div className="grid gap-6 md:grid-cols-2">
          <InterviewScoreCard
            scoreData={interviewStats}
            isLoading={interviewLoading}
          />
          <Card>
            <CardHeader>
              <CardTitle>Practice Interview</CardTitle>
              <CardDescription>
                Improve your interview skills with AI-powered feedback
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-gray-600">
                Practice technical, behavioral, and HR interviews with real-time feedback
                from our AI interviewer.
              </p>
              <Link href="/student/interview">
                <Button className="w-full gap-2">
                  <MessageSquare className="w-4 h-4" />
                  Start Practice Interview
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </motion.div>

      {/* Quick Actions */}
      <motion.div variants={itemVariants}>
        <Card data-tour="quick-actions">
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>
              Manage your profile and career journey
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              <Link href="/student/profile">
                <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
                  <Button variant="outline" className="w-full">
                    <User className="mr-2 h-4 w-4" />
                    Edit Profile
                  </Button>
                </motion.div>
              </Link>
              <Link href="/student/skills">
                <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
                  <Button variant="outline" className="w-full">
                    <Award className="mr-2 h-4 w-4" />
                    Manage Skills
                  </Button>
                </motion.div>
              </Link>
              <Link href="/student/projects">
                <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
                  <Button variant="outline" className="w-full">
                    <Briefcase className="mr-2 h-4 w-4" />
                    View Projects
                  </Button>
                </motion.div>
              </Link>
              <Link href="/student/resume">
                <motion.div whileHover={cardHoverVariants} whileTap={cardTapVariants}>
                  <Button variant="outline" className="w-full">
                    <FileText className="mr-2 h-4 w-4" />
                    Upload Resume
                  </Button>
                </motion.div>
              </Link>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Recent Activity */}
      <motion.div variants={itemVariants}>
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>Your latest profile updates</CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              No recent activity to display
            </p>
          </CardContent>
        </Card>
      </motion.div>
    </motion.div>
  );
}

