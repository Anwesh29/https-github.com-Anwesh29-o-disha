"use client"

import { useState, useRef, useEffect } from "react"
import { useQuery } from "@tanstack/react-query"
import { api, handleApiError } from "@/lib/api"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Skeleton } from "@/components/ui/skeleton"
import { EmptyState } from "@/components/ui/empty-state"
import { ErrorState } from "@/components/ui/error-state"
import JobCard from "@/components/jobs/JobCard"
import { Search, Filter, ArrowUpDown, Briefcase } from "lucide-react"
import { useToast } from "@/hooks/use-toast"
import { motion, useReducedMotion } from "framer-motion"

interface Job {
  id: string
  title: string
  job_type: string
  location?: string
  remote_allowed: boolean
  salary_min?: number
  salary_max?: number
  applications_count: number
  created_at: string
  employer_company_name?: string
}

interface JobMatch {
  job_id: string
  match_score: number
  explanation: any
}

export default function JobsPage() {
  const { toast } = useToast()
  const shouldReduceMotion = useReducedMotion()
  const searchInputRef = useRef<HTMLInputElement>(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [jobType, setJobType] = useState("all")
  const [location, setLocation] = useState("")
  const [remoteOnly, setRemoteOnly] = useState(false)
  const [sortBy, setSortBy] = useState<"match" | "date">("match")

  // Keyboard shortcut: Press '/' to focus search
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't trigger if user is already typing in an input/textarea
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
        return
      }
      
      if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault()
        searchInputRef.current?.focus()
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Fetch jobs from API
  const { data: jobsData, isLoading, error, refetch } = useQuery({
    queryKey: ["jobs", searchQuery, jobType, location, remoteOnly],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (searchQuery) params.append("search_query", searchQuery)
      if (jobType && jobType !== "all") params.append("job_type", jobType)
      if (location) params.append("location", location)
      if (remoteOnly) params.append("remote_only", "true")
      
      const response = await api.get(`/api/jobs?${params.toString()}`)
      return response.data
    },
  })

  // Fetch match scores for jobs
  const { data: matchData } = useQuery({
    queryKey: ["job-matches"],
    queryFn: async () => {
      try {
        const response = await api.post("/api/matching/student-jobs", {
          top_k: 50
        })
        return response.data
      } catch (error) {
        console.error("Failed to fetch match scores:", error)
        return null
      }
    },
  })

  // Defensive API shape handling - normalize different possible response structures
  const jobs: Job[] = jobsData?.jobs || jobsData?.items || jobsData?.results || []
  const matchScores: Record<string, { score: number; explanation: any }> = {}
  
  // Build map of job_id -> {score, explanation}
  if (matchData?.matches) {
    matchData.matches.forEach((match: JobMatch) => {
      matchScores[match.job_id] = {
        score: match.match_score,
        explanation: match.explanation
      }
    })
  }

  // Sort jobs based on selected criteria
  const sortedJobs = [...jobs].sort((a, b) => {
    if (sortBy === "match") {
      const scoreA = matchScores[a.id]?.score || 0
      const scoreB = matchScores[b.id]?.score || 0
      return scoreB - scoreA
    } else {
      return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    }
  })

  const clearFilters = () => {
    setSearchQuery("")
    setJobType("all")
    setLocation("")
    setRemoteOnly(false)
  }

  // Animation variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.05,
      },
    },
  }

  const itemVariants = {
    hidden: { opacity: 0, y: shouldReduceMotion ? 0 : 10 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: shouldReduceMotion ? 0 : 0.2,
      },
    },
  }

  if (error) {
    return (
      <ErrorState
        error={error as Error}
        title="Unable to load jobs"
        onRetry={refetch}
      />
    )
  }

  return (
    <motion.div 
      className="space-y-6"
      initial="hidden"
      animate="visible"
      variants={containerVariants}
    >
      <motion.div variants={itemVariants}>
        <h1 className="text-3xl font-bold">Find Jobs & Internships</h1>
        <p className="text-muted-foreground">Discover opportunities that match your skills</p>
      </motion.div>

      {/* Results count announcement for screen readers */}
      {!isLoading && (
        <div className="sr-only" aria-live="polite" aria-atomic="true">
          {sortedJobs.length} {sortedJobs.length === 1 ? 'job' : 'jobs'} found
        </div>
      )}

      {isLoading && (
        <>
          <div className="space-y-4">
            <Skeleton className="h-12 w-full" />
            <div className="flex gap-4">
              <Skeleton className="h-10 w-32" />
              <Skeleton className="h-10 w-32" />
            </div>
          </div>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {[...Array(6)].map((_, i) => (
              <Skeleton key={i} className="h-64 w-full" />
            ))}
          </div>
        </>
      )}

      {/* Search and Filters */}
      {!isLoading && <motion.div className="space-y-4" variants={itemVariants}>
        {/* Visible results count */}
        <div className="text-sm text-muted-foreground">
          Showing {sortedJobs.length} {sortedJobs.length === 1 ? 'result' : 'results'}
          {(searchQuery || jobType !== 'all') && (
            <Button 
              variant="link" 
              size="sm" 
              onClick={clearFilters}
              className="ml-2 h-auto p-0"
            >
              Clear filters
            </Button>
          )}
        </div>

        <div className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
            <Input
              ref={searchInputRef}
              placeholder="Search jobs by title, company, or skills... (Press '/' to focus)"
              className="pl-10"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Search jobs"
            />
          </div>
          
          <Select value={jobType} onValueChange={setJobType}>
            <SelectTrigger className="w-[180px]" aria-label="Filter by job type">
              <SelectValue placeholder="Job Type" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Types</SelectItem>
              <SelectItem value="internship">Internship</SelectItem>
              <SelectItem value="full_time">Full Time</SelectItem>
              <SelectItem value="contract">Contract</SelectItem>
            </SelectContent>
          </Select>

          <Button variant="outline" aria-label="More filters">
            <Filter className="h-4 w-4 mr-2" />
            More Filters
          </Button>
        </div>

        <div className="flex items-center gap-2">
          <ArrowUpDown className="h-4 w-4 text-muted-foreground" />
          <span className="text-sm text-muted-foreground">Sort by:</span>
          <Button
            variant={sortBy === "match" ? "default" : "outline"}
            size="sm"
            onClick={() => setSortBy("match")}
          >
            Best Match
          </Button>
          <Button
            variant={sortBy === "date" ? "default" : "outline"}
            size="sm"
            onClick={() => setSortBy("date")}
          >
          Most Recent
        </Button>
      </div>
    </motion.div>}

    {/* Job Listings */}
      {!isLoading && (
        <>
          {sortedJobs.length === 0 ? (
            <motion.div variants={itemVariants}>
              <EmptyState
                icon={Briefcase}
                title="No jobs found"
                description="Try adjusting your filters or check back later for new opportunities"
                action={{
                  label: "Clear Filters",
                  onClick: clearFilters
                }}
              />
            </motion.div>
          ) : (
            <motion.div 
              className="grid gap-4 md:grid-cols-2 lg:grid-cols-3"
              variants={containerVariants}
            >
              {sortedJobs.map((job, index) => (
                <motion.div key={job.id} variants={itemVariants}>
                  <JobCard 
                    job={job}
                    matchScore={matchScores[job.id]?.score}
                    matchExplanation={matchScores[job.id]?.explanation}
                    showMatchScore={true}
                  />
                </motion.div>
              ))}
            </motion.div>
          )}
        </>
      )}
    </motion.div>
  )
}

