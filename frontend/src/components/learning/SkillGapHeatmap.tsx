"use client"

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { AlertCircle, CheckCircle, Clock, TrendingUp } from 'lucide-react'

interface SkillGapItem {
  skill_name: string
  priority: string  // critical, important, optional
  estimated_hours: number
  difficulty: string  // beginner, intermediate, advanced
  has_prerequisites: boolean
  current_proficiency: number
  target_proficiency: number
}

interface SkillStrength {
  skill_name: string
  proficiency_level: number
  verified: boolean
}

interface SkillGapHeatmapProps {
  skillGaps: SkillGapItem[]
  strengths: SkillStrength[]
  matchPercentage: number
  totalHours: number
  onSkillClick?: (skill: SkillGapItem) => void
}

export default function SkillGapHeatmap({
  skillGaps,
  strengths,
  matchPercentage,
  totalHours,
  onSkillClick
}: SkillGapHeatmapProps) {
  const [selectedSkill, setSelectedSkill] = useState<string | null>(null)
  const [filterPriority, setFilterPriority] = useState<string | null>(null)

  // Group skills by category (simple categorization based on skill name patterns)
  const categorizeSkill = (skillName: string): string => {
    const skill = skillName.toLowerCase()
    if (['python', 'javascript', 'java', 'c++', 'go', 'rust', 'typescript'].some(lang => skill.includes(lang))) {
      return 'Programming Languages'
    }
    if (['react', 'angular', 'vue', 'django', 'flask', 'node', 'express', 'next'].some(fw => skill.includes(fw))) {
      return 'Web Development'
    }
    if (['sql', 'mongodb', 'postgres', 'mysql', 'redis', 'elasticsearch'].some(db => skill.includes(db))) {
      return 'Databases'
    }
    if (['docker', 'kubernetes', 'ci/cd', 'terraform', 'ansible'].some(tool => skill.includes(tool))) {
      return 'DevOps'
    }
    if (['aws', 'azure', 'gcp'].some(cloud => skill.includes(cloud))) {
      return 'Cloud'
    }
    if (['machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch', 'pandas'].some(ml => skill.includes(ml))) {
      return 'Data Science & ML'
    }
    return 'Other Skills'
  }

  // Group skills
  const groupedSkills = skillGaps.reduce((acc, gap) => {
    const category = categorizeSkill(gap.skill_name)
    if (!acc[category]) acc[category] = []
    acc[category].push(gap)
    return acc
  }, {} as Record<string, SkillGapItem[]>)

  // Get priority color
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'critical': return 'bg-red-500'
      case 'important': return 'bg-orange-500'
      case 'optional': return 'bg-yellow-500'
      default: return 'bg-gray-500'
    }
  }

  // Get priority badge variant
  const getPriorityBadgeVariant = (priority: string): "default" | "destructive" | "warning" | "secondary" => {
    switch (priority) {
      case 'critical': return 'destructive'
      case 'important': return 'warning'
      default: return 'secondary'
    }
  }

  // Get difficulty badge color
  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'beginner': return 'bg-green-100 text-green-800'
      case 'intermediate': return 'bg-blue-100 text-blue-800'
      case 'advanced': return 'bg-purple-100 text-purple-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  // Filter skills by priority
  const filteredGaps = filterPriority
    ? skillGaps.filter(gap => gap.priority === filterPriority)
    : skillGaps

  return (
    <div className="space-y-6">
      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-muted-foreground">Match Score</p>
                <h3 className="text-2xl font-bold">{matchPercentage.toFixed(0)}%</h3>
              </div>
              <TrendingUp className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-muted-foreground">Skills to Learn</p>
                <h3 className="text-2xl font-bold">{skillGaps.length}</h3>
              </div>
              <AlertCircle className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-muted-foreground">Total Learning Hours</p>
                <h3 className="text-2xl font-bold">{totalHours}h</h3>
              </div>
              <Clock className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filter Controls */}
      <div className="flex gap-2">
        <button
          onClick={() => setFilterPriority(null)}
          className={`px-3 py-1 rounded-md text-sm ${!filterPriority ? 'bg-primary text-white' : 'bg-gray-200'}`}
        >
          All
        </button>
        <button
          onClick={() => setFilterPriority('critical')}
          className={`px-3 py-1 rounded-md text-sm ${filterPriority === 'critical' ? 'bg-red-500 text-white' : 'bg-gray-200'}`}
        >
          Critical
        </button>
        <button
          onClick={() => setFilterPriority('important')}
          className={`px-3 py-1 rounded-md text-sm ${filterPriority === 'important' ? 'bg-orange-500 text-white' : 'bg-gray-200'}`}
        >
          Important
        </button>
        <button
          onClick={() => setFilterPriority('optional')}
          className={`px-3 py-1 rounded-md text-sm ${filterPriority === 'optional' ? 'bg-yellow-500 text-white' : 'bg-gray-200'}`}
        >
          Optional
        </button>
      </div>

      {/* Skill Gap Heatmap */}
      <Card>
        <CardHeader>
          <CardTitle>Skill Gap Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-6">
            {Object.entries(groupedSkills).map(([category, gaps]) => (
              <div key={category}>
                <h4 className="font-semibold text-lg mb-3">{category}</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                  {gaps
                    .filter(gap => !filterPriority || gap.priority === filterPriority)
                    .map((gap) => (
                      <div
                        key={gap.skill_name}
                        onClick={() => {
                          setSelectedSkill(gap.skill_name)
                          onSkillClick?.(gap)
                        }}
                        className={`
                          p-4 rounded-lg border-2 cursor-pointer transition-all
                          ${selectedSkill === gap.skill_name ? 'border-primary bg-primary/5' : 'border-gray-200'}
                          hover:shadow-md hover:border-primary/50
                        `}
                      >
                        <div className="flex items-start justify-between mb-2">
                          <p className="font-medium text-sm">{gap.skill_name}</p>
                          <Badge variant={getPriorityBadgeVariant(gap.priority)}>
                            {gap.priority}
                          </Badge>
                        </div>
                        
                        <div className="space-y-2">
                          <div className="flex items-center justify-between text-xs text-muted-foreground">
                            <span>Proficiency</span>
                            <span className="font-medium">{gap.current_proficiency}/{gap.target_proficiency}</span>
                          </div>
                          
                          {/* Proficiency bar */}
                          <div className="w-full bg-gray-200 rounded-full h-2">
                            <div
                              className={`h-2 rounded-full ${getPriorityColor(gap.priority)}`}
                              style={{ width: `${(gap.current_proficiency / gap.target_proficiency) * 100}%` }}
                            />
                          </div>

                          <div className="flex items-center justify-between text-xs">
                            <span className={`px-2 py-1 rounded ${getDifficultyColor(gap.difficulty)}`}>
                              {gap.difficulty}
                            </span>
                            <span className="text-muted-foreground">{gap.estimated_hours}h</span>
                          </div>

                          {!gap.has_prerequisites && (
                            <p className="text-xs text-orange-600">⚠️ Prerequisites needed</p>
                          )}
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Strengths Section */}
      {strengths.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-green-500" />
              Your Strengths ({strengths.length} skills)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {strengths.map((strength) => (
                <Badge key={strength.skill_name} variant="success">
                  {strength.skill_name} ({strength.proficiency_level}/5)
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Legend */}
      <Card>
        <CardHeader>
          <CardTitle>Legend</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h5 className="font-medium mb-2">Priority Levels</h5>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded bg-red-500" />
                  <span className="text-sm">Critical - Required for the role</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded bg-orange-500" />
                  <span className="text-sm">Important - Highly recommended</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded bg-yellow-500" />
                  <span className="text-sm">Optional - Nice to have</span>
                </div>
              </div>
            </div>
            <div>
              <h5 className="font-medium mb-2">Difficulty Levels</h5>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <div className="px-2 py-1 rounded bg-green-100 text-green-800 text-xs">Beginner</div>
                  <span className="text-sm">No prior experience needed</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="px-2 py-1 rounded bg-blue-100 text-blue-800 text-xs">Intermediate</div>
                  <span className="text-sm">Some experience required</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="px-2 py-1 rounded bg-purple-100 text-purple-800 text-xs">Advanced</div>
                  <span className="text-sm">Significant experience needed</span>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

