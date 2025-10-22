"use client"

import { useState, useEffect } from "react"
import { useQuery, useQueryClient } from "@tanstack/react-query"
import { api, handleApiError } from "@/lib/api"
import ApplicationCard from "@/components/applications/ApplicationCard"
import { ApplicationPipeline } from "@/components/applications/ApplicationPipeline"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { EmptyState } from "@/components/ui/empty-state"
import { ErrorState } from "@/components/ui/error-state"
import { useToast } from "@/hooks/use-toast"
import { useSocket } from "@/hooks/use-socket"
import { LayoutGrid, List, FileText } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"

interface MyApplication {
  id: string
  job_id: string
  status: string
  applied_at: string
  job: {
    id: string
    title: string
    job_type: string
    location?: string
    salary_min?: number
    salary_max?: number
    employer_company_name?: string
  }
}

export default function ApplicationsPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const router = useRouter()
  const [viewMode, setViewMode] = useState<'pipeline' | 'list'>('pipeline')

  // Fetch applications from API
  const { data: applications = [], isLoading, error, refetch } = useQuery<MyApplication[]>({
    queryKey: ["my-applications"],
    queryFn: async () => {
      const response = await api.get("/api/applications/me")
      return response.data
    },
  })

  // Listen for real-time status updates
  useSocket('application_status_changed', (data) => {
    console.log('Application status changed:', data)
    
    // Invalidate and refetch applications
    queryClient.invalidateQueries({ queryKey: ['my-applications'] })
    
    // Show toast notification
    toast({
      title: 'Application Status Updated',
      description: data.message || `Your application for ${data.job_title} is now ${data.new_status}`,
    })
  })

  // Show error toast when error changes
  useEffect(() => {
    if (error) {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      })
    }
  }, [error, toast])

  // Show error state
  if (error) {
    return (
      <ErrorState
        error={error as Error}
        title="Unable to load applications"
        onRetry={refetch}
      />
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">My Applications</h1>
          <p className="text-muted-foreground">Track your job application status</p>
        </div>
        
        {!isLoading && applications.length > 0 && (
          <div className="flex gap-2">
            <Button
              variant={viewMode === 'pipeline' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setViewMode('pipeline')}
            >
              <LayoutGrid className="h-4 w-4 mr-2" />
              Pipeline
            </Button>
            <Button
              variant={viewMode === 'list' ? 'default' : 'outline'}
              size="sm"
              onClick={() => setViewMode('list')}
            >
              <List className="h-4 w-4 mr-2" />
              List
            </Button>
          </div>
        )}
      </div>

      {isLoading ? (
        <div className="space-y-4">
          {/* Skeleton for pipeline/list toggle */}
          <div className="grid gap-4 md:grid-cols-3">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="space-y-3">
                <Skeleton className="h-32 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            ))}
          </div>
        </div>
      ) : applications.length === 0 ? (
        <EmptyState
          icon={FileText}
          title="No applications yet"
          description="You haven't applied to any jobs yet. Browse our job listings to find opportunities that match your skills and interests."
          action={{
            label: "Browse Jobs",
            onClick: () => router.push('/student/jobs')
          }}
        />
      ) : viewMode === 'pipeline' ? (
        <ApplicationPipeline applications={applications} />
      ) : (
        <div className="space-y-4">
          {applications.map((app) => (
            <ApplicationCard
              key={app.id}
              application={app}
              jobDetails={{
                title: app.job.title,
                company_name: app.job.employer_company_name || "",
                job_type: app.job.job_type,
                location: app.job.location,
                salary_min: app.job.salary_min,
                salary_max: app.job.salary_max
              }}
              viewType="student"
            />
          ))}
        </div>
      )}
    </div>
  )
}

