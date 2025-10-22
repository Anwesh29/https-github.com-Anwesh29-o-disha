"use client"

import { useQuery } from "@tanstack/react-query"
import { api } from "@/lib/api"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { ErrorState } from "@/components/ui/error-state"
import { EmptyState } from "@/components/ui/empty-state"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { Briefcase, Users, Eye, TrendingUp, Award, BarChart3 } from "lucide-react"
import { motion, useReducedMotion } from "framer-motion"
import dynamic from "next/dynamic"
import { EmployerTour } from "@/components/onboarding/employer-tour"

// Lazy load chart component to reduce initial bundle size (~100KB)
const ApplicationStatusChart = dynamic(
  () => import("@/components/charts/ApplicationStatusChart"),
  { 
    ssr: false,
    loading: () => (
      <div className="h-[300px] flex items-center justify-center text-muted-foreground">
        Loading chart...
      </div>
    )
  }
)

interface EmployerProfile {
  total_jobs_posted: number
  active_jobs_count: number
  total_applications_received: number
}

interface Job {
  id: string
  title: string
  status: string
  views_count: number
  applications_count: number
}

interface AnalyticsOverview {
  total_applications: number
  status_distribution: Record<string, number>
  avg_match_score: number | null
  top_jobs: Array<{
    job_id: string
    job_title: string
    applications_count: number
    avg_match_score: number | null
  }>
}

export default function EmployerDashboardPage() {
  const router = useRouter()
  const shouldReduceMotion = useReducedMotion()

  // Fetch employer profile
  const { data: profile, isLoading: profileLoading, error: profileError, refetch: refetchProfile } = useQuery<EmployerProfile>({
    queryKey: ["employer-profile"],
    queryFn: async () => {
      const response = await api.get("/api/employers/me/profile")
      return response.data
    },
    retry: false, // Don't retry on auth failure
  })

  // Fetch jobs for total views calculation
  const { data: jobs = [], isLoading: jobsLoading, error: jobsError } = useQuery<Job[]>({
    queryKey: ["employer-jobs"],
    queryFn: async () => {
      const response = await api.get("/api/employers/me/jobs")
      return response.data
    },
    retry: false, // Don't retry on auth failure
  })

  // Fetch analytics overview
  const { data: analytics, isLoading: analyticsLoading } = useQuery<AnalyticsOverview>({
    queryKey: ["employer-analytics"],
    queryFn: async () => {
      const response = await api.get("/api/analytics/employer/overview")
      return response.data
    },
    staleTime: 5 * 60 * 1000, // 5 minutes - analytics data doesn't change frequently
  })

  const isLoading = profileLoading || jobsLoading
  const error = profileError || jobsError

  // Calculate total views
  const totalViews = jobs.reduce((sum, job) => sum + job.views_count, 0)

  // Prepare chart data from status distribution
  const chartData = analytics?.status_distribution
    ? Object.entries(analytics.status_distribution).map(([status, count]) => ({
        status: status.charAt(0).toUpperCase() + status.slice(1),
        count,
      }))
    : []

  // Handle loading state
  if (isLoading) {
    return (
      <div className="space-y-6" aria-label="Loading dashboard">
        <Skeleton className="h-10 w-64" />
        <p className="text-sm text-muted-foreground">Loading your recruitment activity...</p>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
        <div className="grid gap-6 md:grid-cols-2">
          <Skeleton className="h-80" />
          <Skeleton className="h-80" />
        </div>
      </div>
    )
  }

  // Demo mode - show mock data for unauthenticated users  
  if (error) {
    const demoProfile = {
      total_jobs_posted: 8,
      active_jobs_count: 5,
      total_applications_received: 142,
    };

    const demoJobs = [
      { id: "1", title: "Senior Full Stack Developer", status: "active", views_count: 245, applications_count: 32 },
      { id: "2", title: "Frontend React Developer", status: "active", views_count: 198, applications_count: 28 },
      { id: "3", title: "Backend Python Developer", status: "active", views_count: 176, applications_count: 24 },
      { id: "4", title: "DevOps Engineer", status: "active", views_count: 156, applications_count: 18 },
      { id: "5", title: "UI/UX Designer", status: "active", views_count: 134, applications_count: 22 },
    ];

    const totalViews = demoJobs.reduce((sum, job) => sum + job.views_count, 0);

    return (
      <div className="space-y-6">
        {/* Demo Banner */}
        <Card className="border-2 border-primary bg-primary/5">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <h3 className="text-lg font-semibold">🎯 Demo Mode - Showcasing O-Disha Employer Features</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  You're viewing sample recruitment data. Sign in to access your company dashboard.
                </p>
              </div>
              <div className="flex gap-2">
                <Link href="/login?type=employer">
                  <Button size="sm">Sign In</Button>
                </Link>
                <Link href="/signup-employer">
                  <Button size="sm" variant="outline">Create Account</Button>
                </Link>
              </div>
            </div>
          </CardContent>
        </Card>

        <div>
          <h1 className="text-3xl font-bold">Welcome back!</h1>
          <p className="text-muted-foreground">Here's an overview of your recruitment activity</p>
        </div>

        {/* Stats Grid */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Jobs</CardTitle>
              <Briefcase className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{demoProfile.total_jobs_posted}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Jobs</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{demoProfile.active_jobs_count}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Applications</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{demoProfile.total_applications_received}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Views</CardTitle>
              <Eye className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{totalViews}</div>
            </CardContent>
          </Card>
        </div>

        {/* Active Jobs */}
        <Card>
          <CardHeader>
            <CardTitle>Active Job Postings</CardTitle>
            <CardDescription>Your currently open positions</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {demoJobs.map((job) => (
                <div key={job.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div>
                    <h4 className="font-semibold">{job.title}</h4>
                    <p className="text-sm text-muted-foreground">
                      {job.views_count} views • {job.applications_count} applications
                    </p>
                  </div>
                  <Badge variant="secondary">Active</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Get Started with Your Recruitment</CardTitle>
            <CardDescription>Sign in to access all features</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Access AI-powered candidate matching, semantic search, automated screening, and more.
            </p>
            <div className="flex gap-4">
              <Link href="/login?type=employer">
                <Button>Sign In to Continue</Button>
              </Link>
              <Link href="/signup-employer">
                <Button variant="outline">Create Free Account</Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Handle empty state for new employers with no jobs
  if (jobs.length === 0 && !error) {
    return (
      <div className="space-y-6">
        <EmployerTour />
        <EmptyState
          icon={Briefcase}
          title="No jobs posted yet"
          description="Post your first job to start finding great candidates with AI-powered matching"
          action={{
            label: "Post Job",
            onClick: () => router.push('/employer/jobs/new'),
          }}
        />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Onboarding Tour */}
      <EmployerTour />
      
      <div>
        <h1 className="text-3xl font-bold">Welcome back!</h1>
        <p className="text-muted-foreground">Here's an overview of your recruitment activity</p>
      </div>

      <>
          {/* Stats Grid */}
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4" data-tour="dashboard-stats">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Jobs</CardTitle>
                <Briefcase className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{profile?.total_jobs_posted || 0}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Active Jobs</CardTitle>
                <TrendingUp className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{profile?.active_jobs_count || 0}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Applications</CardTitle>
                <Users className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{profile?.total_applications_received || 0}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Views</CardTitle>
                <Eye className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{totalViews}</div>
              </CardContent>
            </Card>
          </div>

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-4">
              <Button asChild data-tour="post-job">
                <Link href="/employer/jobs/new">Post New Job</Link>
              </Button>
              <Button variant="outline" asChild data-tour="applications">
                <Link href="/employer/applications">View Applications</Link>
              </Button>
              <Button variant="outline" asChild data-tour="semantic-search">
                <Link href="/employer/search">Search Candidates</Link>
              </Button>
              <Button variant="outline" asChild data-tour="pipeline">
                <Link href="/employer/pipeline">Candidate Pipeline</Link>
              </Button>
            </CardContent>
          </Card>

          {/* Analytics Section */}
          {analytics && (
            <div className="grid gap-6 md:grid-cols-2">
              {/* Application Status Distribution */}
              <Card>
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5" />
                    <CardTitle>Application Status Distribution</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  {chartData.length > 0 ? (
                    <ApplicationStatusChart data={chartData} />
                  ) : (
                    <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                      No application data yet
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Top Performing Jobs */}
              <Card>
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <TrendingUp className="h-5 w-5" />
                    <CardTitle>Top Performing Jobs</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  {analytics.top_jobs && analytics.top_jobs.length > 0 ? (
                    <div className="space-y-4">
                      {analytics.top_jobs.map((job, index) => (
                        <div
                          key={job.job_id}
                          className="flex items-center justify-between p-3 rounded-lg border hover:bg-muted/50 transition-colors"
                        >
                          <div className="flex items-center gap-3">
                            <div className="flex items-center justify-center w-8 h-8 rounded-full bg-primary text-primary-foreground font-bold">
                              {index + 1}
                            </div>
                            <div>
                              <p className="font-medium">{job.job_title}</p>
                              <div className="flex items-center gap-2 mt-1">
                                <Badge variant="secondary" className="text-xs">
                                  {job.applications_count} applicants
                                </Badge>
                                {job.avg_match_score && (
                                  <Badge variant="outline" className="text-xs" data-tour="match-score">
                                    <Award className="h-3 w-3 mr-1" />
                                    Avg: {job.avg_match_score.toFixed(1)}%
                                  </Badge>
                                )}
                              </div>
                            </div>
                          </div>
                          <Button variant="ghost" size="sm" asChild>
                            <Link href={`/employer/jobs/${job.job_id}/applications`}>
                              View
                            </Link>
                          </Button>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                      No job data yet
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          )}
        </>
    </div>
  )
}

