"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Button } from "@/components/ui/button"
import { Info, RefreshCw, ChevronDown, ChevronUp } from "lucide-react"
import { useState } from "react"

interface CRSComponentBreakdown {
  score: number
  max_score: number
  percentage: number
  metrics: Record<string, any>
  explanation: string
  suggestions: string[]
}

interface CRSData {
  overall_score: number
  technical_skills: CRSComponentBreakdown
  academic: CRSComponentBreakdown
  soft_skills: CRSComponentBreakdown
  industry_alignment: CRSComponentBreakdown
  profile_quality: CRSComponentBreakdown
  calculated_at: string
  cached: boolean
}

interface CRSCardProps {
  crsData: CRSData | null
  isLoading: boolean
  onRecalculate?: () => void
}

export function CRSCard({ crsData, isLoading, onRecalculate }: CRSCardProps) {
  const [showBreakdown, setShowBreakdown] = useState(false)
  const [expandedComponents, setExpandedComponents] = useState<Set<string>>(new Set())

  const toggleComponent = (componentName: string) => {
    const newExpanded = new Set(expandedComponents)
    if (newExpanded.has(componentName)) {
      newExpanded.delete(componentName)
    } else {
      newExpanded.add(componentName)
    }
    setExpandedComponents(newExpanded)
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-green-600"
    if (score >= 60) return "text-yellow-600"
    if (score >= 40) return "text-orange-600"
    return "text-red-600"
  }

  const getProgressColor = (percentage: number) => {
    if (percentage >= 80) return "bg-green-500"
    if (percentage >= 60) return "bg-yellow-500"
    if (percentage >= 40) return "bg-orange-500"
    return "bg-red-500"
  }

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Career Readiness Score</CardTitle>
          <CardDescription>Loading...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-48 animate-pulse">
            <div className="w-32 h-32 bg-gray-200 rounded-full"></div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!crsData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Career Readiness Score</CardTitle>
          <CardDescription>Not calculated yet</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center justify-center h-48 space-y-4">
            <Info className="w-12 h-12 text-gray-400" />
            <p className="text-center text-gray-600">
              Career Readiness Score not calculated yet. Complete your profile to get your score.
            </p>
            {onRecalculate && (
              <Button onClick={onRecalculate} variant="outline">
                <RefreshCw className="w-4 h-4 mr-2" />
                Calculate Now
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    )
  }

  const components = [
    { name: "Technical Skills", key: "technical_skills", data: crsData.technical_skills },
    { name: "Academic", key: "academic", data: crsData.academic },
    { name: "Soft Skills", key: "soft_skills", data: crsData.soft_skills },
    { name: "Industry Alignment", key: "industry_alignment", data: crsData.industry_alignment },
    { name: "Profile Quality", key: "profile_quality", data: crsData.profile_quality },
  ]

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Career Readiness Score</CardTitle>
            <CardDescription>
              Last updated: {new Date(crsData.calculated_at).toLocaleDateString()}
              {crsData.cached && <span className="ml-2 text-xs">(Cached)</span>}
            </CardDescription>
          </div>
          {onRecalculate && (
            <Button onClick={onRecalculate} variant="outline" size="sm">
              <RefreshCw className="w-4 h-4 mr-2" />
              Recalculate
            </Button>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Overall Score Display */}
        <div className="flex flex-col items-center justify-center py-8">
          <div className={`text-6xl font-bold ${getScoreColor(crsData.overall_score)}`}>
            {crsData.overall_score}
          </div>
          <div className="text-2xl text-gray-600 mt-2">/ 100</div>
          <div className="text-sm text-gray-500 mt-4">
            {crsData.overall_score >= 80 && "Excellent career readiness!"}
            {crsData.overall_score >= 60 && crsData.overall_score < 80 && "Good career readiness"}
            {crsData.overall_score >= 40 && crsData.overall_score < 60 && "Fair career readiness"}
            {crsData.overall_score < 40 && "Needs improvement"}
          </div>
        </div>

        {/* Why this score button */}
        <Button
          onClick={() => setShowBreakdown(!showBreakdown)}
          variant="outline"
          className="w-full"
        >
          {showBreakdown ? (
            <>
              <ChevronUp className="w-4 h-4 mr-2" />
              Hide Breakdown
            </>
          ) : (
            <>
              <Info className="w-4 h-4 mr-2" />
              Why this score?
            </>
          )}
        </Button>

        {/* Component Breakdown */}
        {showBreakdown && (
          <div className="space-y-4 pt-4">
            {components.map((component) => (
              <div key={component.key} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <span className="font-medium">{component.name}</span>
                    <button
                      onClick={() => toggleComponent(component.key)}
                      className="text-gray-500 hover:text-gray-700"
                    >
                      {expandedComponents.has(component.key) ? (
                        <ChevronUp className="w-4 h-4" />
                      ) : (
                        <ChevronDown className="w-4 h-4" />
                      )}
                    </button>
                  </div>
                  <span className="text-sm font-medium">
                    {component.data.score.toFixed(1)} / {component.data.max_score}
                  </span>
                </div>
                
                <div className="relative">
                  <Progress value={component.data.percentage} className="h-2" />
                  <div
                    className={`absolute top-0 left-0 h-2 rounded-full transition-all ${getProgressColor(component.data.percentage)}`}
                    style={{ width: `${component.data.percentage}%` }}
                  />
                </div>
                
                <div className="text-xs text-gray-600">
                  {component.data.percentage.toFixed(0)}% of maximum
                </div>

                {/* Expanded Details */}
                {expandedComponents.has(component.key) && (
                  <div className="mt-4 p-4 bg-gray-50 rounded-lg space-y-3">
                    <div>
                      <h4 className="font-medium text-sm mb-1">Explanation</h4>
                      <p className="text-sm text-gray-700">{component.data.explanation}</p>
                    </div>
                    
                    {component.data.suggestions && component.data.suggestions.length > 0 && (
                      <div>
                        <h4 className="font-medium text-sm mb-1">Suggestions for Improvement</h4>
                        <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
                          {component.data.suggestions.map((suggestion, idx) => (
                            <li key={idx}>{suggestion}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

