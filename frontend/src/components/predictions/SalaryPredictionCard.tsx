"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { DollarSign, TrendingUp, Info, Plus, X, Sparkles } from "lucide-react"
import { useState } from "react"
import { useToast } from "@/hooks/use-toast"
import api from "@/lib/api"

interface SalaryPredictionData {
  predicted_salary: number
  confidence_lower?: number
  confidence_upper?: number
  confidence_interval?: string
  factors: Record<string, any>
  top_influencing_features: Array<{
    feature: string
    importance: number
  }>
  generated_at: string
}

interface WhatIfResult {
  base_salary: number
  predicted_salary: number
  salary_increase: number
  percentage_increase: number
  skills_added: string[]
  recommendation: string
  generated_at: string
}

interface SalaryPredictionCardProps {
  salaryData: SalaryPredictionData | null
  isLoading: boolean
  studentId: string
}

export function SalaryPredictionCard({ salaryData, isLoading, studentId }: SalaryPredictionCardProps) {
  const [showWhatIf, setShowWhatIf] = useState(false)
  const [skillsToAdd, setSkillsToAdd] = useState<string[]>([])
  const [newSkill, setNewSkill] = useState("")
  const [whatIfResult, setWhatIfResult] = useState<WhatIfResult | null>(null)
  const [isCalculating, setIsCalculating] = useState(false)
  const { toast } = useToast()

  const getSalaryColor = (salary: number) => {
    if (salary >= 6) return "text-green-600"
    if (salary >= 4) return "text-yellow-600"
    return "text-orange-600"
  }

  const handleAddSkill = () => {
    if (newSkill.trim() && skillsToAdd.length < 10) {
      setSkillsToAdd([...skillsToAdd, newSkill.trim()])
      setNewSkill("")
    }
  }

  const handleRemoveSkill = (index: number) => {
    setSkillsToAdd(skillsToAdd.filter((_, i) => i !== index))
  }

  const handleWhatIfCalculation = async () => {
    if (skillsToAdd.length === 0) {
      toast({
        title: "No skills added",
        description: "Please add at least one skill to analyze",
        variant: "destructive"
      })
      return
    }

    setIsCalculating(true)
    try {
      const response = await api.post("/api/predictions/salary/what-if", {
        skill_additions: skillsToAdd
      })
      setWhatIfResult(response.data)
      toast({
        title: "Analysis Complete",
        description: `Adding these skills could increase your salary by ₹${response.data.salary_increase.toFixed(1)} LPA`,
      })
    } catch (error) {
      toast({
        title: "Analysis Failed",
        description: "Could not perform what-if analysis. Please try again.",
        variant: "destructive"
      })
    } finally {
      setIsCalculating(false)
    }
  }

  const handleClearWhatIf = () => {
    setSkillsToAdd([])
    setWhatIfResult(null)
    setNewSkill("")
  }

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Salary Prediction</CardTitle>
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

  if (!salaryData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Salary Prediction</CardTitle>
          <CardDescription>Salary prediction not available</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Complete your profile to get salary predictions.
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <DollarSign className="h-5 w-5" />
              Salary Prediction
            </CardTitle>
            <CardDescription>Expected annual package based on your profile</CardDescription>
          </div>
          <Dialog open={showWhatIf} onOpenChange={setShowWhatIf}>
            <DialogTrigger asChild>
              <Button variant="outline" size="sm">
                <Sparkles className="h-4 w-4 mr-2" />
                What-If Analysis
              </Button>
            </DialogTrigger>
            <DialogContent className="max-w-2xl">
              <DialogHeader>
                <DialogTitle>Salary What-If Analysis</DialogTitle>
                <DialogDescription>
                  See how adding specific skills would impact your predicted salary
                </DialogDescription>
              </DialogHeader>
              
              <div className="space-y-4">
                {/* Input Section */}
                <div>
                  <label className="text-sm font-medium mb-2 block">Add Skills to Analyze</label>
                  <div className="flex gap-2">
                    <Input
                      placeholder="Enter skill name (e.g., Docker, AWS)"
                      value={newSkill}
                      onChange={(e) => setNewSkill(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && handleAddSkill()}
                    />
                    <Button onClick={handleAddSkill} size="sm">
                      <Plus className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                {/* Skills List */}
                {skillsToAdd.length > 0 && (
                  <div>
                    <label className="text-sm font-medium mb-2 block">Skills to Add ({skillsToAdd.length}/10)</label>
                    <div className="flex flex-wrap gap-2">
                      {skillsToAdd.map((skill, index) => (
                        <Badge key={index} variant="secondary" className="gap-1">
                          {skill}
                          <X
                            className="h-3 w-3 cursor-pointer"
                            onClick={() => handleRemoveSkill(index)}
                          />
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Calculate Button */}
                <Button
                  onClick={handleWhatIfCalculation}
                  disabled={skillsToAdd.length === 0 || isCalculating}
                  className="w-full"
                >
                  {isCalculating ? "Calculating..." : "Calculate Impact"}
                </Button>

                {/* Results Section */}
                {whatIfResult && (
                  <div className="mt-4 p-4 bg-muted rounded-lg space-y-3">
                    <h4 className="font-semibold">Results</h4>
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <p className="text-sm text-muted-foreground">Current Prediction</p>
                        <p className="text-2xl font-bold">₹{whatIfResult.base_salary.toFixed(1)} LPA</p>
                      </div>
                      <div>
                        <p className="text-sm text-muted-foreground">With New Skills</p>
                        <p className="text-2xl font-bold text-green-600">₹{whatIfResult.predicted_salary.toFixed(1)} LPA</p>
                      </div>
                    </div>

                    <div className="pt-3 border-t">
                      <div className="flex items-center gap-2 mb-2">
                        <TrendingUp className="h-5 w-5 text-green-600" />
                        <span className="font-semibold text-green-600">
                          +₹{whatIfResult.salary_increase.toFixed(1)} LPA ({whatIfResult.percentage_increase.toFixed(1)}%)
                        </span>
                      </div>
                      <p className="text-sm text-muted-foreground">{whatIfResult.recommendation}</p>
                    </div>

                    {/* Visual Comparison */}
                    <div className="space-y-2">
                      <div className="flex items-center gap-2">
                        <div className="flex-1 bg-blue-200 h-8 rounded" style={{ width: '100%' }}>
                          <div className="flex items-center justify-center h-full text-xs font-medium">
                            Current
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <div 
                          className="bg-green-500 h-8 rounded flex items-center justify-center text-xs font-medium text-white"
                          style={{ width: `${(whatIfResult.predicted_salary / whatIfResult.base_salary) * 100}%` }}
                        >
                          With Skills
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-2 pt-2">
                  <Button variant="outline" onClick={handleClearWhatIf} className="flex-1">
                    Clear
                  </Button>
                  <Button variant="outline" onClick={() => setShowWhatIf(false)} className="flex-1">
                    Close
                  </Button>
                </div>
              </div>
            </DialogContent>
          </Dialog>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Main Salary Display */}
        <div className="text-center py-6">
          <div className={`text-5xl font-bold ${getSalaryColor(salaryData.predicted_salary)}`}>
            ₹{salaryData.predicted_salary.toFixed(1)} LPA
          </div>
          {salaryData.confidence_interval && (
            <div className="mt-3">
              <p className="text-sm text-muted-foreground mb-2">95% Confidence Interval</p>
              <div className="flex items-center justify-center gap-2">
                <Badge variant="outline">₹{salaryData.confidence_lower?.toFixed(1)} LPA</Badge>
                <span className="text-muted-foreground">to</span>
                <Badge variant="outline">₹{salaryData.confidence_upper?.toFixed(1)} LPA</Badge>
              </div>
              
              {/* Visual Range Indicator */}
              <div className="mt-4 px-8">
                <div className="relative h-2 bg-gray-200 rounded-full">
                  <div 
                    className="absolute h-2 bg-blue-400 rounded-full"
                    style={{
                      left: `${((salaryData.confidence_lower! / (salaryData.confidence_upper! * 1.2)) * 100)}%`,
                      right: `${100 - ((salaryData.confidence_upper! / (salaryData.confidence_upper! * 1.2)) * 100)}%`
                    }}
                  />
                  <div 
                    className="absolute w-3 h-3 bg-blue-600 rounded-full -top-0.5"
                    style={{
                      left: `${((salaryData.predicted_salary / (salaryData.confidence_upper! * 1.2)) * 100)}%`,
                      transform: 'translateX(-50%)'
                    }}
                  />
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Top Influencing Factors */}
        {salaryData.top_influencing_features.length > 0 && (
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Info className="h-4 w-4 text-muted-foreground" />
              <h4 className="font-semibold text-sm">Top Influencing Factors</h4>
            </div>
            <div className="space-y-2">
              {salaryData.top_influencing_features.slice(0, 5).map((feature, index) => (
                <div key={index} className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">{feature.feature.replace(/_/g, ' ')}</span>
                  <Badge variant="secondary">{(feature.importance * 100).toFixed(1)}%</Badge>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Profile Metrics */}
        <div className="grid grid-cols-3 gap-3 pt-3 border-t">
          <div className="text-center">
            <p className="text-xs text-muted-foreground">CGPA</p>
            <p className="font-semibold">{salaryData.factors.cgpa?.toFixed(1) || 'N/A'}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-muted-foreground">Skills</p>
            <p className="font-semibold">{salaryData.factors.skill_count || 0}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-muted-foreground">CRS</p>
            <p className="font-semibold">{salaryData.factors.career_readiness_score || 0}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

