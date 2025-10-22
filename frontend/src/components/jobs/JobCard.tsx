"use client"

import { useState } from "react"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { MapPin, DollarSign, Briefcase, Calendar } from "lucide-react"
import { MatchScoreBadge } from "@/components/matching/MatchScoreBadge"
import { MatchExplanationDialog } from "@/components/matching/MatchExplanationDialog"
import Link from "next/link"
import { formatDistanceToNow } from "date-fns"

interface JobCardProps {
  job: {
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
  matchScore?: number
  matchExplanation?: any
  showMatchScore?: boolean
  onApply?: () => void
  showActions?: boolean
}

export default function JobCard({ job, matchScore, matchExplanation, showMatchScore = false, onApply, showActions = true }: JobCardProps) {
  const [showExplanation, setShowExplanation] = useState(false)
  // Format salary range
  const formatSalary = () => {
    if (!job.salary_min && !job.salary_max) return "Not disclosed"
    if (job.salary_min && job.salary_max) {
      return `₹${(job.salary_min / 100000).toFixed(1)}-${(job.salary_max / 100000).toFixed(1)} LPA`
    }
    if (job.salary_min) return `₹${(job.salary_min / 100000).toFixed(1)}+ LPA`
    return `Up to ₹${(job.salary_max! / 100000).toFixed(1)} LPA`
  }

  // Format job type badge color
  const getJobTypeBadgeVariant = () => {
    switch (job.job_type) {
      case "internship":
        return "default"
      case "full_time":
        return "secondary"
      case "contract":
        return "outline"
      default:
        return "default"
    }
  }

  // Format relative date
  const postedAgo = formatDistanceToNow(new Date(job.created_at), { addSuffix: true })

  return (
    <>
      <Card className="hover:shadow-lg transition-shadow">
        <Link href={`/student/jobs/${job.id}`} className="cursor-pointer">
          <CardHeader>
            <div className="flex justify-between items-start gap-2">
              <div className="flex-1">
                <CardTitle className="text-lg">{job.title}</CardTitle>
                <p className="text-sm text-muted-foreground mt-1">{job.employer_company_name || "Company"}</p>
              </div>
              <div className="flex flex-col items-end gap-2">
                <Badge variant={getJobTypeBadgeVariant() as any}>
                  {job.job_type.replace("_", " ").toUpperCase()}
                </Badge>
                {showMatchScore && matchScore !== undefined && (
                  <div 
                    onClick={(e) => {
                      e.preventDefault()
                      e.stopPropagation()
                      if (matchExplanation) {
                        setShowExplanation(true)
                      }
                    }}
                  >
                    <MatchScoreBadge score={matchScore} size="sm" className={matchExplanation ? "cursor-pointer hover:opacity-80" : ""} />
                  </div>
                )}
              </div>
            </div>
          </CardHeader>
        
        <CardContent className="space-y-2">
          {/* Location */}
          <div className="flex items-center text-sm text-muted-foreground">
            <MapPin className="h-4 w-4 mr-2" />
            {job.remote_allowed ? (
              <div className="flex items-center gap-2">
                <span>{job.location || "Remote"}</span>
                <Badge variant="outline" className="text-xs">Remote</Badge>
              </div>
            ) : (
              <span>{job.location || "Location not specified"}</span>
            )}
          </div>

          {/* Salary */}
          <div className="flex items-center text-sm text-muted-foreground">
            <DollarSign className="h-4 w-4 mr-2" />
            <span>{formatSalary()}</span>
          </div>

          {/* Applications count */}
          <div className="flex items-center text-sm text-muted-foreground">
            <Briefcase className="h-4 w-4 mr-2" />
            <span>{job.applications_count} applicants</span>
          </div>

          {/* Posted date */}
          <div className="flex items-center text-sm text-muted-foreground">
            <Calendar className="h-4 w-4 mr-2" />
            <span>Posted {postedAgo}</span>
          </div>
        </CardContent>

        </Link>

        {showActions && (
          <CardFooter className="flex gap-2">
            <Button variant="default" className="flex-1" asChild>
              <Link href={`/student/jobs/${job.id}`}>View Details</Link>
            </Button>
            {onApply && (
              <Button variant="outline" onClick={(e) => {
                e.preventDefault()
                onApply()
              }}>
                Apply Now
              </Button>
            )}
          </CardFooter>
        )}
      </Card>

      {/* Match Explanation Dialog */}
      {matchExplanation && matchScore !== undefined && (
        <MatchExplanationDialog
          isOpen={showExplanation}
          onClose={() => setShowExplanation(false)}
          studentName="You"
          jobTitle={job.title}
          matchScore={matchScore}
          explanation={matchExplanation}
        />
      )}
    </>
  )
}

