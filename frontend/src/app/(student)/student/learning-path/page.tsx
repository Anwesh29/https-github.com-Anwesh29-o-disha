"use client"

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'next/navigation'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import SkillGapHeatmap from '@/components/learning/SkillGapHeatmap'
import RoadmapTimeline from '@/components/learning/RoadmapTimeline'
import { api } from '@/lib/api'
import { Loader2, TrendingUp, BookOpen } from 'lucide-react'
import Link from 'next/link'

interface CareerRecommendation {
  career_path: {
    id: string
    name: string
  }
  match_score: number
  rank: number
}

// Aligned with backend schemas/learning.py
interface SkillGapItem {
  skill_name: string
  priority: string  // critical, important, optional
  estimated_hours: number
  difficulty: string  // beginner, intermediate, advanced
  has_prerequisites: boolean
  current_proficiency: number  // 0 if not present
  target_proficiency: number
  missing_prerequisites?: string[]  // Optional, present if has_prerequisites is false
}

interface SkillStrength {
  skill_name: string
  proficiency_level: number  // 1-5
  verified: boolean
}

interface SkillGapAnalysisResponse {
  career_path_name: string
  total_required_skills: number
  matching_skills_count: number
  missing_required_count: number
  missing_preferred_count: number
  match_percentage: number
  overall_readiness: string  // ready, nearly_ready, needs_preparation, significant_gaps
  skill_gaps: SkillGapItem[]
  strengths: SkillStrength[]
  estimated_total_hours: number
  generated_at: string  // ISO timestamp
}

interface LearningResourceInfo {
  id: string
  title: string
  platform: string
  url: string
  resource_type: string  // video, course, tutorial, article, documentation
  difficulty_level: string  // beginner, intermediate, advanced
  estimated_duration_hours: number
  is_free: boolean
  rating?: number  // 0-5 scale
}

interface WeeklyPlan {
  week_number: number
  title: string
  skills_to_learn: string[]
  resources: LearningResourceInfo[]
  practice_tasks: string[]
  checkpoint: string
  estimated_hours: number
}

interface ProjectMilestone {
  week: number
  title: string
  description: string
  skills_demonstrated: string[]
  estimated_time_hours: number
  difficulty: string  // beginner, intermediate, advanced
}

interface LearningRoadmapResponse {
  roadmap_id: string
  career_path_name: string
  total_weeks: number
  total_hours: number
  estimated_completion_date: string  // ISO date
  weeks: WeeklyPlan[]
  milestones: ProjectMilestone[]
  skill_gaps_addressed: string[]
  generated_at: string
}

export default function LearningPathPage() {
  const searchParams = useSearchParams()
  const careerFromUrl = searchParams?.get('career')
  
  const [selectedCareerPath, setSelectedCareerPath] = useState<string | null>(careerFromUrl)
  const [weeklyHours, setWeeklyHours] = useState<number>(10)

  // Fetch career recommendations for dropdown
  const { data: recommendationsData, isLoading: recommendationsLoading } = useQuery({
    queryKey: ['career-recommendations'],
    queryFn: async () => {
      const response = await api.post('/api/recommendations/career-paths', { top_k: 5 })
      return response.data
    }
  })

  // Fetch skill gap analysis
  const { data: skillGapData, isLoading: gapLoading } = useQuery<SkillGapAnalysisResponse>({
    queryKey: ['skill-gaps', selectedCareerPath],
    queryFn: async () => {
      if (!selectedCareerPath) return null
      const response = await api.post('/api/recommendations/skill-gaps', {
        career_path_id: selectedCareerPath
      })
      return response.data
    },
    enabled: !!selectedCareerPath
  })

  // Fetch learning roadmap
  const { data: roadmapData, isLoading: roadmapLoading } = useQuery<LearningRoadmapResponse>({
    queryKey: ['learning-roadmap', selectedCareerPath, weeklyHours],
    queryFn: async () => {
      if (!selectedCareerPath || !skillGapData) return null
      const response = await api.post('/api/recommendations/learning-roadmap', {
        career_path_id: selectedCareerPath,
        weekly_hours: weeklyHours
      })
      return response.data
    },
    enabled: !!selectedCareerPath && !!skillGapData
  })

  const careerOptions = recommendationsData?.recommendations || []

  const getReadinessColor = (readiness: string) => {
    switch (readiness) {
      case 'ready': return 'text-green-600'
      case 'nearly_ready': return 'text-blue-600'
      case 'needs_preparation': return 'text-orange-600'
      case 'significant_gaps': return 'text-red-600'
      default: return 'text-gray-600'
    }
  }

  const getReadinessText = (readiness: string) => {
    switch (readiness) {
      case 'ready': return '✅ Ready for the role'
      case 'nearly_ready': return '🟦 Nearly ready'
      case 'needs_preparation': return '🟧 Needs preparation'
      case 'significant_gaps': return '🟥 Significant gaps'
      default: return readiness
    }
  }

  return (
    <div className="space-y-6 p-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
          <BookOpen className="h-8 w-8" />
          Your Learning Path
        </h1>
        <p className="text-muted-foreground mt-2">
          Analyze skill gaps and get a personalized week-by-week learning roadmap
        </p>
      </div>

      {/* Career Selection */}
      <Card>
        <CardContent className="pt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-2">
                Select Target Career Path
              </label>
              <select
                value={selectedCareerPath || ''}
                onChange={(e) => setSelectedCareerPath(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
                disabled={recommendationsLoading}
              >
                <option value="">Choose a career path...</option>
                {careerOptions.map((rec: CareerRecommendation) => (
                  <option key={rec.career_path.id} value={rec.career_path.id}>
                    {rec.career_path.name} (Match: {rec.match_score.toFixed(0)}%)
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                Hours You Can Dedicate Per Week
              </label>
              <input
                type="number"
                min="5"
                max="40"
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
              <p className="text-xs text-muted-foreground mt-1">
                Recommended: 10-15 hours/week
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Empty State */}
      {!selectedCareerPath && (
        <Card>
          <CardContent className="py-12 text-center">
            <TrendingUp className="h-16 w-16 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold mb-2">Select a Career Path to Begin</h3>
            <p className="text-muted-foreground mb-4">
              Choose a target career path to see your skill gaps and get a personalized learning roadmap
            </p>
            <p className="text-sm text-muted-foreground">
              Not sure which career to choose? Check your{' '}
              <Link href="/student/recommendations" className="text-primary hover:underline">
                career recommendations
              </Link>
              {' '}first
            </p>
          </CardContent>
        </Card>
      )}

      {/* Loading State */}
      {selectedCareerPath && (gapLoading || roadmapLoading) && (
        <Card>
          <CardContent className="py-12 text-center">
            <Loader2 className="h-12 w-12 mx-auto animate-spin text-primary mb-4" />
            <p className="text-muted-foreground">
              {gapLoading ? 'Analyzing skill gaps...' : 'Generating your personalized roadmap...'}
            </p>
          </CardContent>
        </Card>
      )}

      {/* Skill Gap Analysis */}
      {skillGapData && !gapLoading && (
        <div className="space-y-4">
          {/* Readiness Summary */}
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-xl font-semibold mb-1">
                    {skillGapData.career_path_name}
                  </h3>
                  <p className={`text-lg font-medium ${getReadinessColor(skillGapData.overall_readiness)}`}>
                    {getReadinessText(skillGapData.overall_readiness)}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-3xl font-bold">{skillGapData.match_percentage.toFixed(0)}%</p>
                  <p className="text-sm text-muted-foreground">Skills Matched</p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Skill Gap Heatmap */}
          <SkillGapHeatmap
            skillGaps={skillGapData.skill_gaps}
            strengths={skillGapData.strengths}
            matchPercentage={skillGapData.match_percentage}
            totalHours={skillGapData.estimated_total_hours}
          />
        </div>
      )}

      {/* Learning Roadmap */}
      {roadmapData && !roadmapLoading && (
        <div className="space-y-4">
          {/* Roadmap Header */}
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-2xl font-bold mb-1">Your Personalized Learning Roadmap</h2>
                  <p className="text-muted-foreground">
                    A structured {roadmapData.total_weeks}-week plan to bridge your skill gaps
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Roadmap Timeline */}
          <RoadmapTimeline
            weeks={roadmapData.weeks}
            milestones={roadmapData.milestones}
            totalWeeks={roadmapData.total_weeks}
            totalHours={roadmapData.total_hours}
            estimatedCompletionDate={roadmapData.estimated_completion_date}
            completionPercentage={0}
          />
        </div>
      )}
    </div>
  )
}

