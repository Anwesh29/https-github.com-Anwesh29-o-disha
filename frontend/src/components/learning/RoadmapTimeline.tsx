"use client"

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Button } from '@/components/ui/button'
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion'
import { Calendar, BookOpen, Code, CheckCircle, ExternalLink, Clock } from 'lucide-react'

interface LearningResourceInfo {
  id: string
  title: string
  platform: string
  url: string
  resource_type: string
  difficulty_level: string
  estimated_duration_hours: number
  is_free: boolean
  rating?: number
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
  difficulty: string
}

interface RoadmapTimelineProps {
  weeks: WeeklyPlan[]
  milestones: ProjectMilestone[]
  totalWeeks: number
  totalHours: number
  estimatedCompletionDate: string
  completionPercentage?: number
}

export default function RoadmapTimeline({
  weeks,
  milestones,
  totalWeeks,
  totalHours,
  estimatedCompletionDate,
  completionPercentage = 0
}: RoadmapTimelineProps) {
  const [expandedWeek, setExpandedWeek] = useState<string>('week-1')
  const [completedTasks, setCompletedTasks] = useState<Set<string>>(new Set())

  const toggleTaskCompletion = (weekNumber: number, taskIndex: number) => {
    const taskId = `${weekNumber}-${taskIndex}`
    const newCompleted = new Set(completedTasks)
    if (newCompleted.has(taskId)) {
      newCompleted.delete(taskId)
    } else {
      newCompleted.add(taskId)
    }
    setCompletedTasks(newCompleted)
  }

  const isTaskCompleted = (weekNumber: number, taskIndex: number) => {
    return completedTasks.has(`${weekNumber}-${taskIndex}`)
  }

  const getWeekCompletion = (week: WeeklyPlan) => {
    const completedCount = week.practice_tasks.filter((_, idx) =>
      isTaskCompleted(week.week_number, idx)
    ).length
    return week.practice_tasks.length > 0
      ? (completedCount / week.practice_tasks.length) * 100
      : 0
  }

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'beginner': return 'bg-green-100 text-green-800'
      case 'intermediate': return 'bg-blue-100 text-blue-800'
      case 'advanced': return 'bg-purple-100 text-purple-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getPlatformColor = (platform: string) => {
    switch (platform.toLowerCase()) {
      case 'youtube': return 'text-red-600'
      case 'coursera': return 'text-blue-600'
      case 'udemy': return 'text-purple-600'
      case 'freecodecamp': return 'text-green-600'
      case 'nptel': return 'text-orange-600'
      default: return 'text-gray-600'
    }
  }

  return (
    <div className="space-y-6">
      {/* Overview Card */}
      <Card>
        <CardHeader>
          <CardTitle>Learning Roadmap Overview</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center gap-3">
              <Calendar className="h-5 w-5 text-blue-500" />
              <div>
                <p className="text-sm text-muted-foreground">Duration</p>
                <p className="font-semibold">{totalWeeks} weeks</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Clock className="h-5 w-5 text-orange-500" />
              <div>
                <p className="text-sm text-muted-foreground">Total Hours</p>
                <p className="font-semibold">{totalHours}h</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <CheckCircle className="h-5 w-5 text-green-500" />
              <div>
                <p className="text-sm text-muted-foreground">Completion</p>
                <p className="font-semibold">{completionPercentage}%</p>
              </div>
            </div>
          </div>

          <div>
            <div className="flex justify-between text-sm mb-2">
              <span>Overall Progress</span>
              <span className="font-medium">{completionPercentage}%</span>
            </div>
            <Progress value={completionPercentage} className="h-2" />
          </div>

          <div className="text-sm text-muted-foreground">
            <span className="font-medium">Estimated Completion: </span>
            {new Date(estimatedCompletionDate).toLocaleDateString('en-US', {
              month: 'long',
              day: 'numeric',
              year: 'numeric'
            })}
          </div>
        </CardContent>
      </Card>

      {/* Weekly Plans */}
      <Card>
        <CardHeader>
          <CardTitle>Week-by-Week Learning Plan</CardTitle>
        </CardHeader>
        <CardContent>
          <Accordion type="single" collapsible value={expandedWeek} onValueChange={setExpandedWeek}>
            {weeks.map((week) => {
              const weekCompletion = getWeekCompletion(week)
              const isMilestoneWeek = milestones.some(m => m.week === week.week_number)
              
              return (
                <AccordionItem key={`week-${week.week_number}`} value={`week-${week.week_number}`}>
                  <AccordionTrigger>
                    <div className="flex items-center gap-4 flex-1 text-left">
                      <div className={`
                        w-10 h-10 rounded-full flex items-center justify-center font-bold
                        ${weekCompletion === 100 ? 'bg-green-500 text-white' : 'bg-gray-200'}
                      `}>
                        {weekCompletion === 100 ? <CheckCircle className="h-5 w-5" /> : week.week_number}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <h4 className="font-semibold">{week.title}</h4>
                          {isMilestoneWeek && (
                            <Badge variant="warning">🎯 Milestone</Badge>
                          )}
                        </div>
                        <p className="text-sm text-muted-foreground">
                          {week.skills_to_learn.length} skills · {week.estimated_hours}h
                        </p>
                      </div>
                    </div>
                  </AccordionTrigger>
                  
                  <AccordionContent>
                    <div className="pl-14 space-y-6">
                      {/* Week Progress */}
                      <div>
                        <div className="flex justify-between text-sm mb-2">
                          <span>Week Progress</span>
                          <span className="font-medium">{weekCompletion.toFixed(0)}%</span>
                        </div>
                        <Progress value={weekCompletion} className="h-2" />
                      </div>

                      {/* Skills to Learn */}
                      <div>
                        <h5 className="font-medium mb-2 flex items-center gap-2">
                          <BookOpen className="h-4 w-4" />
                          Skills to Learn
                        </h5>
                        <div className="flex flex-wrap gap-2">
                          {week.skills_to_learn.map((skill) => (
                            <Badge key={skill} variant="outline">
                              {skill}
                            </Badge>
                          ))}
                        </div>
                      </div>

                      {/* Learning Resources */}
                      <div>
                        <h5 className="font-medium mb-3">📚 Learning Resources</h5>
                        <div className="space-y-3">
                          {week.resources.map((resource) => (
                            <div
                              key={resource.id}
                              className="p-3 border rounded-lg hover:bg-gray-50 transition-colors"
                            >
                              <div className="flex items-start justify-between gap-3">
                                <div className="flex-1">
                                  <div className="flex items-center gap-2 mb-1">
                                    <h6 className="font-medium text-sm">{resource.title}</h6>
                                    {resource.is_free && (
                                      <Badge variant="success" className="text-xs">FREE</Badge>
                                    )}
                                  </div>
                                  <div className="flex items-center gap-3 text-xs text-muted-foreground">
                                    <span className={getPlatformColor(resource.platform)}>
                                      {resource.platform}
                                    </span>
                                    <span>·</span>
                                    <span>{resource.resource_type}</span>
                                    <span>·</span>
                                    <span>{resource.estimated_duration_hours}h</span>
                                    {resource.rating && (
                                      <>
                                        <span>·</span>
                                        <span>⭐ {resource.rating.toFixed(1)}</span>
                                      </>
                                    )}
                                  </div>
                                  <span className={`inline-block mt-2 px-2 py-1 rounded text-xs ${getDifficultyColor(resource.difficulty_level)}`}>
                                    {resource.difficulty_level}
                                  </span>
                                </div>
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => window.open(resource.url, '_blank')}
                                >
                                  <ExternalLink className="h-4 w-4" />
                                </Button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Practice Tasks */}
                      <div>
                        <h5 className="font-medium mb-3 flex items-center gap-2">
                          <Code className="h-4 w-4" />
                          Practice Tasks
                        </h5>
                        <div className="space-y-2">
                          {week.practice_tasks.map((task, idx) => (
                            <div
                              key={idx}
                              className="flex items-start gap-3 p-2 hover:bg-gray-50 rounded cursor-pointer"
                              onClick={() => toggleTaskCompletion(week.week_number, idx)}
                            >
                              <input
                                type="checkbox"
                                checked={isTaskCompleted(week.week_number, idx)}
                                onChange={() => {}}
                                className="mt-1"
                              />
                              <span className={`text-sm ${isTaskCompleted(week.week_number, idx) ? 'line-through text-muted-foreground' : ''}`}>
                                {task}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Checkpoint */}
                      <div className="p-4 bg-blue-50 border-l-4 border-blue-500 rounded">
                        <h5 className="font-medium mb-2 flex items-center gap-2">
                          <CheckCircle className="h-4 w-4 text-blue-500" />
                          Week Checkpoint
                        </h5>
                        <p className="text-sm text-gray-700">{week.checkpoint}</p>
                      </div>

                      {/* Milestone (if applicable) */}
                      {isMilestoneWeek && (
                        <div className="p-4 bg-yellow-50 border-l-4 border-yellow-500 rounded">
                          {milestones
                            .filter(m => m.week === week.week_number)
                            .map((milestone) => (
                              <div key={milestone.title}>
                                <h5 className="font-medium mb-2 flex items-center gap-2">
                                  🎯 Project Milestone: {milestone.title}
                                </h5>
                                <p className="text-sm text-gray-700 mb-3">{milestone.description}</p>
                                <div className="space-y-2">
                                  <div className="flex flex-wrap gap-2">
                                    {milestone.skills_demonstrated.map((skill) => (
                                      <Badge key={skill} variant="secondary" className="text-xs">
                                        {skill}
                                      </Badge>
                                    ))}
                                  </div>
                                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                                    <span className={`px-2 py-1 rounded ${getDifficultyColor(milestone.difficulty)}`}>
                                      {milestone.difficulty}
                                    </span>
                                    <span>Estimated: {milestone.estimated_time_hours}h</span>
                                  </div>
                                </div>
                              </div>
                            ))}
                        </div>
                      )}
                    </div>
                  </AccordionContent>
                </AccordionItem>
              )
            })}
          </Accordion>
        </CardContent>
      </Card>

      {/* Milestones Summary */}
      <Card>
        <CardHeader>
          <CardTitle>🎯 Project Milestones</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {milestones.map((milestone, idx) => (
              <div key={idx} className="flex gap-4 p-4 border rounded-lg">
                <div className="flex-shrink-0 w-12 h-12 rounded-full bg-yellow-100 flex items-center justify-center font-bold text-yellow-700">
                  W{milestone.week}
                </div>
                <div className="flex-1">
                  <h6 className="font-semibold mb-1">{milestone.title}</h6>
                  <p className="text-sm text-muted-foreground mb-2">{milestone.description}</p>
                  <div className="flex items-center gap-3 text-xs">
                    <span className={`px-2 py-1 rounded ${getDifficultyColor(milestone.difficulty)}`}>
                      {milestone.difficulty}
                    </span>
                    <span className="text-muted-foreground">{milestone.estimated_time_hours}h</span>
                    <span className="text-muted-foreground">
                      {milestone.skills_demonstrated.length} skills
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

