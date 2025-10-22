"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { CheckCircle, AlertCircle, Info, ChevronDown, ChevronUp } from "lucide-react"
import { useState } from "react"

interface ScoreBreakdown {
  component_name: string
  score: number
  weight: number
  issues?: string[]
  recommendations?: string[]
  details?: Record<string, any>
}

interface ATSAnalysis {
  overall_score: number
  breakdown: {
    format_score: number
    keyword_score: number
    structure_score: number
    readability_score: number
  }
  recommendations: string[]
  keyword_analysis: {
    found_keywords: string[]
    missing_keywords: string[]
    keyword_density: number
  }
  format_issues: string[]
}

interface QualityAnalysis {
  overall_score: number
  breakdown: {
    content_quality: number
    action_verbs: number
    quantification: number
    formatting_consistency: number
  }
  strengths?: string[]
  weaknesses?: string[]
  improvement_suggestions?: string[]
}

interface ResumeAnalysisData {
  ats_analysis: ATSAnalysis
  quality_analysis: QualityAnalysis
  extracted_data?: Record<string, any>
  generated_at?: string
}

interface ResumeAnalysisCardProps {
  analysisData: ResumeAnalysisData | null
  isLoading: boolean
}

export function ResumeAnalysisCard({ analysisData, isLoading }: ResumeAnalysisCardProps) {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set())

  const toggleSection = (sectionName: string) => {
    const newExpanded = new Set(expandedSections)
    if (newExpanded.has(sectionName)) {
      newExpanded.delete(sectionName)
    } else {
      newExpanded.add(sectionName)
    }
    setExpandedSections(newExpanded)
  }

  const getScoreColor = (score: number) => {
    if (score >= 90) return "text-green-600"
    if (score >= 75) return "text-blue-600"
    if (score >= 60) return "text-yellow-600"
    return "text-red-600"
  }

  const getProgressColor = (score: number) => {
    if (score >= 90) return "bg-green-500"
    if (score >= 75) return "bg-blue-500"
    if (score >= 60) return "bg-yellow-500"
    return "bg-red-500"
  }

  const getGradeBadgeColor = (grade: string) => {
    switch (grade) {
      case "Excellent":
        return "bg-green-100 text-green-800"
      case "Good":
        return "bg-blue-100 text-blue-800"
      case "Fair":
        return "bg-yellow-100 text-yellow-800"
      default:
        return "bg-red-100 text-red-800"
    }
  }

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Resume Analysis</CardTitle>
          <CardDescription>Analyzing your resume...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-48 animate-pulse">
            <div className="w-full h-4 bg-gray-200 rounded"></div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!analysisData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Resume Analysis</CardTitle>
          <CardDescription>No analysis data available</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Upload a resume or click "Analyze Resume" to see detailed analysis.
          </p>
        </CardContent>
      </Card>
    )
  }

  const { ats_analysis, quality_analysis } = analysisData
  
  // Calculate grade from score
  const getGrade = (score: number) => {
    if (score >= 90) return "Excellent"
    if (score >= 75) return "Good"
    if (score >= 60) return "Fair"
    return "Needs Improvement"
  }
  
  const atsGrade = getGrade(ats_analysis.overall_score)

  return (
    <div className="space-y-4">
      {/* ATS Analysis Section */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                ATS Compatibility Score
                <Badge className={getGradeBadgeColor(atsGrade)}>
                  {atsGrade}
                </Badge>
              </CardTitle>
              <CardDescription>
                How well your resume performs with Applicant Tracking Systems
              </CardDescription>
            </div>
            <div className="text-right">
              <div className={`text-4xl font-bold ${getScoreColor(ats_analysis.overall_score)}`}>
                {ats_analysis.overall_score}
              </div>
              <div className="text-sm text-muted-foreground">out of 100</div>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Component Breakdown */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold">Score Breakdown</h4>
            
            {[
              { key: 'format_score', label: 'Format', score: ats_analysis.breakdown.format_score },
              { key: 'keyword_score', label: 'Keywords', score: ats_analysis.breakdown.keyword_score },
              { key: 'structure_score', label: 'Structure', score: ats_analysis.breakdown.structure_score },
              { key: 'readability_score', label: 'Readability', score: ats_analysis.breakdown.readability_score }
            ].map(({ key, label, score }) => (
              <div key={key} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">{label}</span>
                  </div>
                  <span className={`text-sm font-semibold ${getScoreColor(score)}`}>
                    {Math.round(score)}/100
                  </span>
                </div>
                <Progress
                  value={score}
                  className="h-2"
                />
              </div>
            ))}
          </div>

          {/* Format Issues */}
          {ats_analysis.format_issues && ats_analysis.format_issues.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-red-600">Format Issues to Fix</h4>
              <ul className="space-y-1">
                {ats_analysis.format_issues.map((issue, idx) => (
                  <li key={idx} className="flex gap-2 text-sm">
                    <AlertCircle className="h-4 w-4 text-red-500 flex-shrink-0 mt-0.5" />
                    <span>{issue}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Recommendations */}
          {ats_analysis.recommendations && ats_analysis.recommendations.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-blue-600">Recommendations</h4>
              <ul className="space-y-1">
                {ats_analysis.recommendations.slice(0, 5).map((rec, idx) => (
                  <li key={idx} className="flex gap-2 text-sm">
                    <CheckCircle className="h-4 w-4 text-blue-500 flex-shrink-0 mt-0.5" />
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Quality Analysis Section */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Content Quality Score</CardTitle>
              <CardDescription>
                Analysis of your resume content and writing quality
              </CardDescription>
            </div>
            <div className="text-right">
              <div className={`text-4xl font-bold ${getScoreColor(quality_analysis.overall_score)}`}>
                {quality_analysis.overall_score}
              </div>
              <div className="text-sm text-muted-foreground">out of 100</div>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Component Breakdown */}
          <div className="space-y-4">
            <h4 className="text-sm font-semibold">Score Breakdown</h4>
            
            {[
              { key: 'content_quality', label: 'Content Quality', score: quality_analysis.breakdown.content_quality },
              { key: 'action_verbs', label: 'Action Verbs', score: quality_analysis.breakdown.action_verbs },
              { key: 'quantification', label: 'Quantification', score: quality_analysis.breakdown.quantification },
              { key: 'formatting', label: 'Formatting Consistency', score: quality_analysis.breakdown.formatting_consistency }
            ].map(({ key, label, score }) => (
              <div key={key} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">{label}</span>
                  </div>
                  <span className={`text-sm font-semibold ${getScoreColor(score)}`}>
                    {Math.round(score)}/100
                  </span>
                </div>
                <Progress
                  value={score}
                  className="h-2"
                />
              </div>
            ))}
          </div>

          {/* Strengths */}
          {quality_analysis.strengths && quality_analysis.strengths.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-green-600">Strengths</h4>
              <ul className="space-y-1">
                {quality_analysis.strengths.map((strength, idx) => (
                  <li key={idx} className="flex gap-2 text-sm">
                    <CheckCircle className="h-4 w-4 text-green-500 flex-shrink-0 mt-0.5" />
                    <span>{strength}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Weaknesses */}
          {quality_analysis.weaknesses && quality_analysis.weaknesses.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-yellow-600">Areas for Improvement</h4>
              <ul className="space-y-1">
                {quality_analysis.weaknesses.map((weakness, idx) => (
                  <li key={idx} className="flex gap-2 text-sm">
                    <AlertCircle className="h-4 w-4 text-yellow-500 flex-shrink-0 mt-0.5" />
                    <span>{weakness}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Improvement Suggestions */}
          {quality_analysis.improvement_suggestions && quality_analysis.improvement_suggestions.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-sm font-semibold text-blue-600">Improvement Suggestions</h4>
              <ul className="space-y-1">
                {quality_analysis.improvement_suggestions.slice(0, 5).map((suggestion, idx) => (
                  <li key={idx} className="flex gap-2 text-sm">
                    <Info className="h-4 w-4 text-blue-500 flex-shrink-0 mt-0.5" />
                    <span>{suggestion}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

