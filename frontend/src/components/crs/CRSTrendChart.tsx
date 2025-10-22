"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { TrendingUp, TrendingDown, Minus } from "lucide-react"

interface CRSHistoryItem {
  overall_score: number
  technical_skills_score: number
  academic_score: number
  soft_skills_score: number
  industry_alignment_score: number
  profile_quality_score: number
  calculated_at: string
}

interface CRSTrendData {
  current_score: number
  history: CRSHistoryItem[]
  trend: string
  change_from_previous: number | null
}

interface CRSTrendChartProps {
  trendData: CRSTrendData | null
  isLoading: boolean
}

export function CRSTrendChart({ trendData, isLoading }: CRSTrendChartProps) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Career Readiness Trend</CardTitle>
          <CardDescription>Loading...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="h-48 animate-pulse bg-gray-200 rounded"></div>
        </CardContent>
      </Card>
    )
  }

  if (!trendData || trendData.history.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Career Readiness Trend</CardTitle>
          <CardDescription>No historical data yet</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center justify-center h-48 space-y-2">
            <Minus className="w-12 h-12 text-gray-400" />
            <p className="text-center text-gray-600">
              No historical data available yet. Your CRS will be tracked over time.
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  // Reverse history to show oldest to newest for chart
  const chartData = [...trendData.history].reverse()

  // Find min and max scores for scaling
  const scores = chartData.map((item) => item.overall_score)
  const minScore = Math.min(...scores, 0)
  const maxScore = Math.max(...scores, 100)

  const getTrendIcon = () => {
    if (trendData.trend === "improving") {
      return <TrendingUp className="w-5 h-5 text-green-600" />
    } else if (trendData.trend === "declining") {
      return <TrendingDown className="w-5 h-5 text-red-600" />
    } else {
      return <Minus className="w-5 h-5 text-gray-600" />
    }
  }

  const getTrendColor = () => {
    if (trendData.trend === "improving") return "text-green-600"
    if (trendData.trend === "declining") return "text-red-600"
    return "text-gray-600"
  }

  const getTrendText = () => {
    if (trendData.trend === "improving") {
      return `Your score has improved by ${trendData.change_from_previous} points`
    } else if (trendData.trend === "declining") {
      return `Your score has declined by ${Math.abs(trendData.change_from_previous || 0)} points`
    } else {
      return "Your score has remained stable"
    }
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Career Readiness Trend</CardTitle>
            <CardDescription>Track your progress over time</CardDescription>
          </div>
          <div className={`flex items-center space-x-2 ${getTrendColor()}`}>
            {getTrendIcon()}
            {trendData.change_from_previous !== null && (
              <span className="font-medium">
                {trendData.change_from_previous > 0 ? "+" : ""}
                {trendData.change_from_previous}
              </span>
            )}
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Simple Line Chart using SVG */}
        <div className="h-48 w-full relative">
          <svg className="w-full h-full" viewBox="0 0 400 150" preserveAspectRatio="none">
            {/* Grid lines */}
            <line x1="0" y1="0" x2="400" y2="0" stroke="#e5e7eb" strokeWidth="1" />
            <line x1="0" y1="37.5" x2="400" y2="37.5" stroke="#e5e7eb" strokeWidth="1" />
            <line x1="0" y1="75" x2="400" y2="75" stroke="#e5e7eb" strokeWidth="1" />
            <line x1="0" y1="112.5" x2="400" y2="112.5" stroke="#e5e7eb" strokeWidth="1" />
            <line x1="0" y1="150" x2="400" y2="150" stroke="#e5e7eb" strokeWidth="1" />

            {/* Line chart */}
            <polyline
              fill="none"
              stroke={trendData.trend === "improving" ? "#10b981" : trendData.trend === "declining" ? "#ef4444" : "#6b7280"}
              strokeWidth="2"
              points={chartData.map((item, index) => {
                const x = (index / (chartData.length - 1)) * 400
                const y = 150 - ((item.overall_score - minScore) / (maxScore - minScore)) * 150
                return `${x},${y}`
              }).join(" ")}
            />

            {/* Data points */}
            {chartData.map((item, index) => {
              const x = (index / (chartData.length - 1)) * 400
              const y = 150 - ((item.overall_score - minScore) / (maxScore - minScore)) * 150
              return (
                <circle
                  key={index}
                  cx={x}
                  cy={y}
                  r="4"
                  fill={trendData.trend === "improving" ? "#10b981" : trendData.trend === "declining" ? "#ef4444" : "#6b7280"}
                  className="hover:r-6 transition-all"
                >
                  <title>
                    Score: {item.overall_score} - {new Date(item.calculated_at).toLocaleDateString()}
                  </title>
                </circle>
              )
            })}
          </svg>

          {/* Y-axis labels */}
          <div className="absolute top-0 left-0 h-full flex flex-col justify-between text-xs text-gray-500 -ml-8">
            <span>100</span>
            <span>75</span>
            <span>50</span>
            <span>25</span>
            <span>0</span>
          </div>
        </div>

        {/* Trend Summary */}
        <div className={`p-4 rounded-lg bg-gray-50 ${getTrendColor()}`}>
          <p className="text-sm font-medium">{getTrendText()}</p>
        </div>

        {/* Historical Data Table */}
        <div className="space-y-2">
          <h4 className="text-sm font-medium">Recent Scores</h4>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {trendData.history.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-2 bg-gray-50 rounded text-sm">
                <span className="text-gray-600">
                  {new Date(item.calculated_at).toLocaleDateString()}
                </span>
                <span className="font-medium">{item.overall_score} / 100</span>
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

