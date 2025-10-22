"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion"
import { MatchScoreBadge } from "@/components/matching/MatchScoreBadge"
import Link from "next/link"
import { formatDistanceToNow } from "date-fns"

interface ApplicationCardProps {
  application: {
    id: string
    job_id: string
    status: string
    match_score?: number
    cover_letter?: string
    applied_at: string
  }
  jobDetails?: {
    title: string
    company_name: string
    job_type: string
    location?: string
    salary_min?: number
    salary_max?: number
  }
  viewType: "student" | "employer"
  studentDetails?: {
    first_name: string
    last_name: string
    branch: string
    year: number
    cgpa?: number
    career_readiness_score?: number
    skills?: Array<{ skill_name: string; proficiency: number }>
  }
}

export default function ApplicationCard({ application, jobDetails, viewType, studentDetails }: ApplicationCardProps) {
  // Get status badge color
  const getStatusBadgeVariant = () => {
    switch (application.status) {
      case "offered":
        return "default"
      case "shortlisted":
      case "interviewed":
        return "secondary"
      case "screening":
        return "outline"
      case "rejected":
        return "destructive"
      default:
        return "outline"
    }
  }

  // Format application date
  const appliedAgo = formatDistanceToNow(new Date(application.applied_at), { addSuffix: true })

  return (
    <Card className="border-l-4" style={{
      borderLeftColor: application.status === "offered" ? "hsl(var(--primary))" :
                      application.status === "rejected" ? "hsl(var(--destructive))" :
                      "hsl(var(--border))"
    }}>
      <CardHeader>
        <div className="flex justify-between items-start">
          <div className="flex-1">
            {viewType === "student" && jobDetails && (
              <>
                <CardTitle className="text-lg">{jobDetails.title}</CardTitle>
                <p className="text-sm text-muted-foreground mt-1">{jobDetails.company_name}</p>
              </>
            )}
            {viewType === "employer" && studentDetails && (
              <>
                <CardTitle className="text-lg">
                  {studentDetails.first_name} {studentDetails.last_name}
                </CardTitle>
                <p className="text-sm text-muted-foreground mt-1">
                  {studentDetails.branch} • Year {studentDetails.year}
                  {studentDetails.cgpa && ` • CGPA: ${studentDetails.cgpa}`}
                </p>
              </>
            )}
          </div>
          <div className="flex flex-col items-end gap-2">
            <Badge variant={getStatusBadgeVariant() as any}>
              {application.status.toUpperCase()}
            </Badge>
            {application.match_score && (
              <MatchScoreBadge score={application.match_score} size="sm" />
            )}
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-3">
        {/* Student view - Job details */}
        {viewType === "student" && jobDetails && (
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-sm">
              <Badge variant="outline">{jobDetails.job_type.replace("_", " ")}</Badge>
              {jobDetails.location && <span className="text-muted-foreground">{jobDetails.location}</span>}
            </div>
            {(jobDetails.salary_min || jobDetails.salary_max) && (
              <p className="text-sm text-muted-foreground">
                Salary: ₹{jobDetails.salary_min ? (jobDetails.salary_min / 100000).toFixed(1) : "?"}-
                {jobDetails.salary_max ? (jobDetails.salary_max / 100000).toFixed(1) : "?"} LPA
              </p>
            )}
          </div>
        )}

        {/* Employer view - Student details */}
        {viewType === "employer" && studentDetails && (
          <div className="space-y-2">
            {studentDetails.career_readiness_score && (
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium">CRS:</span>
                <Badge variant="secondary">{studentDetails.career_readiness_score}</Badge>
              </div>
            )}
            {studentDetails.skills && studentDetails.skills.length > 0 && (
              <div className="flex flex-wrap gap-1">
                {studentDetails.skills.slice(0, 5).map((skill, idx) => (
                  <Badge key={idx} variant="outline" className="text-xs">
                    {skill.skill_name}
                  </Badge>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Application metadata */}
        <div className="flex items-center justify-between text-sm text-muted-foreground">
          <span>Applied {appliedAgo}</span>
        </div>

        {/* Cover letter */}
        {application.cover_letter && (
          <Accordion type="single" collapsible className="w-full">
            <AccordionItem value="cover-letter">
              <AccordionTrigger className="text-sm">View Cover Letter</AccordionTrigger>
              <AccordionContent>
                <p className="text-sm whitespace-pre-wrap">{application.cover_letter}</p>
              </AccordionContent>
            </AccordionItem>
          </Accordion>
        )}

        {/* Actions */}
        <div className="flex gap-2 pt-2">
          {viewType === "student" && (
            <Button variant="outline" size="sm" asChild>
              <Link href={`/student/jobs/${application.job_id}`}>View Job</Link>
            </Button>
          )}
          {viewType === "employer" && studentDetails && (
            <>
              <Button variant="outline" size="sm">View Profile</Button>
              {studentDetails && (
                <Button variant="outline" size="sm">Download Resume</Button>
              )}
            </>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

