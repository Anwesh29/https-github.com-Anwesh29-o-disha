"use client"

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { CheckCircle2, Info, TrendingUp, AlertCircle } from "lucide-react"
import { MatchScoreBadge } from "./MatchScoreBadge"

interface MatchComponentBreakdown {
  component_name: string
  score: number
  max_score: number
  percentage: number
  details: Record<string, any>
}

interface MatchExplanation {
  overall_match_level: string
  match_score: number
  components: MatchComponentBreakdown[]
  strengths: string[]
  areas_for_improvement: string[]
  recommendation: string
}

interface MatchExplanationDialogProps {
  isOpen: boolean
  onClose: () => void
  studentName: string
  jobTitle: string
  matchScore: number
  explanation: MatchExplanation
}

export function MatchExplanationDialog({
  isOpen,
  onClose,
  studentName,
  jobTitle,
  matchScore,
  explanation
}: MatchExplanationDialogProps) {
  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-3xl max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-2xl">
            Match Explanation
          </DialogTitle>
          <DialogDescription>
            Understanding the match between <span className="font-semibold">{studentName}</span> and{" "}
            <span className="font-semibold">{jobTitle}</span>
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Overall Match Score */}
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold">Overall Match Score</h3>
                  <p className="text-sm text-muted-foreground">
                    {explanation.overall_match_level} Match
                  </p>
                </div>
                <MatchScoreBadge score={matchScore} size="lg" />
              </div>
              <p className="text-sm text-muted-foreground">
                {explanation.recommendation}
              </p>
            </CardContent>
          </Card>

          {/* Component Breakdown */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold">Component Breakdown</h3>
            {explanation.components.map((component, index) => (
              <Card key={index} className="border-l-4 border-l-blue-500">
                <CardContent className="pt-4">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-medium">{component.component_name}</h4>
                    <Badge variant="secondary">
                      {component.score.toFixed(1)} / {component.max_score}
                    </Badge>
                  </div>
                  <Progress value={component.percentage} className="h-2 mb-2" />
                  <p className="text-xs text-muted-foreground">
                    {component.percentage.toFixed(0)}% of maximum score
                  </p>
                  
                  {/* Component-specific details */}
                  {component.component_name === "Skill Matching" && component.details && (
                    <div className="mt-3 space-y-2">
                      {component.details.matching_skills && component.details.matching_skills.length > 0 && (
                        <div className="text-xs">
                          <span className="font-medium text-green-700">Matching Skills:</span>{" "}
                          {component.details.matching_skills.join(", ")}
                        </div>
                      )}
                      {component.details.missing_skills && component.details.missing_skills.length > 0 && (
                        <div className="text-xs">
                          <span className="font-medium text-orange-700">Skills to Develop:</span>{" "}
                          {component.details.missing_skills.join(", ")}
                        </div>
                      )}
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Strengths */}
          {explanation.strengths.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <CheckCircle2 className="text-green-600" size={20} />
                Key Strengths
              </h3>
              <ul className="space-y-2">
                {explanation.strengths.map((strength, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <TrendingUp className="text-green-600 mt-0.5" size={16} />
                    <span className="text-sm">{strength}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Areas for Improvement */}
          {explanation.areas_for_improvement.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-lg font-semibold flex items-center gap-2">
                <AlertCircle className="text-orange-600" size={20} />
                Areas for Improvement
              </h3>
              <ul className="space-y-2">
                {explanation.areas_for_improvement.map((area, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <Info className="text-orange-600 mt-0.5" size={16} />
                    <span className="text-sm">{area}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  )
}

