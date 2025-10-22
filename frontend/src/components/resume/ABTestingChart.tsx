"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Award, TrendingUp, FileText, Users } from "lucide-react"
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell
} from "recharts"

interface VersionPerformance {
  version_id: string
  version_name: string
  version_type: string
  applications_count: number
  response_count: number
  interview_count: number
  success_rate: number
  ats_score?: number | null
  quality_score?: number | null
}

interface ABTestingData {
  versions: VersionPerformance[]
  best_performing_version: string | null
  recommendations?: string[]
  total_applications: number
  average_success_rate?: number
  overall_response_rate?: number
  overall_interview_rate?: number
}

interface ABTestingChartProps {
  testingData: ABTestingData | null
  isLoading: boolean
}

const COLORS = [
  "#3b82f6", // blue
  "#8b5cf6", // purple
  "#10b981", // green
  "#f59e0b", // amber
  "#ef4444", // red
]

export function ABTestingChart({ testingData, isLoading }: ABTestingChartProps) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>A/B Testing Results</CardTitle>
          <CardDescription>Loading performance data...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-64 animate-pulse">
            <div className="w-full h-48 bg-gray-200 rounded"></div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!testingData || testingData.versions.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>A/B Testing Results</CardTitle>
          <CardDescription>No data available yet</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <FileText className="h-12 w-12 text-gray-400 mx-auto mb-3" />
            <p className="text-sm text-muted-foreground">
              Upload multiple resume versions and apply to jobs to see which performs best
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  const hasEnoughData = testingData.total_applications >= 5

  // Prepare chart data
  const chartData = testingData.versions.map(v => ({
    name: v.version_name.length > 20 ? v.version_name.substring(0, 17) + "..." : v.version_name,
    fullName: v.version_name,
    "Success Rate": Math.round(v.success_rate * 100),
    Applications: v.applications_count,
    Responses: v.response_count,
    Interviews: v.interview_count,
    isBest: v.version_id === testingData.best_performing_version
  }))

  const bestVersion = testingData.versions.find(v => v.version_id === testingData.best_performing_version)

  return (
    <div className="space-y-4">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <FileText className="h-10 w-10 text-blue-500" />
              <div>
                <p className="text-sm text-muted-foreground">Total Applications</p>
                <p className="text-2xl font-bold">{testingData.total_applications}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <Users className="h-10 w-10 text-green-500" />
              <div>
                <p className="text-sm text-muted-foreground">Avg Success Rate</p>
                <p className="text-2xl font-bold">
                  {Math.round((testingData.average_success_rate || testingData.overall_response_rate || 0) * 100)}%
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <TrendingUp className="h-10 w-10 text-purple-500" />
              <div>
                <p className="text-sm text-muted-foreground">Versions Tested</p>
                <p className="text-2xl font-bold">{testingData.versions.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Best Performer Highlight */}
      {bestVersion && hasEnoughData && (
        <Card className="border-yellow-200 bg-yellow-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-yellow-900">
              <Award className="h-5 w-5" fill="currentColor" />
              Best Performing Resume
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-sm text-yellow-700 font-medium mb-1">{bestVersion.version_name}</p>
                <Badge className="bg-yellow-600 text-white">
                  {bestVersion.version_type}
                </Badge>
              </div>
              <div>
                <p className="text-xs text-yellow-700">Success Rate</p>
                <p className="text-lg font-bold text-yellow-900">
                  {Math.round(bestVersion.success_rate * 100)}%
                </p>
              </div>
              <div>
                <p className="text-xs text-yellow-700">Applications</p>
                <p className="text-lg font-bold text-yellow-900">
                  {bestVersion.applications_count}
                </p>
              </div>
              <div>
                <p className="text-xs text-yellow-700">Interviews</p>
                <p className="text-lg font-bold text-yellow-900">
                  {bestVersion.interview_count}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Performance Comparison Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Version Performance Comparison</CardTitle>
          <CardDescription>
            {hasEnoughData 
              ? "Success rate by resume version" 
              : "Apply to more jobs to get reliable statistics (5+ applications recommended)"}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="name" 
                angle={-45} 
                textAnchor="end" 
                height={100}
                interval={0}
              />
              <YAxis label={{ value: 'Success Rate (%)', angle: -90, position: 'insideLeft' }} />
              <Tooltip 
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    const data = payload[0].payload
                    return (
                      <div className="bg-white p-3 border rounded-lg shadow-lg">
                        <p className="font-semibold mb-2">{data.fullName}</p>
                        <p className="text-sm">Success Rate: <span className="font-bold">{data["Success Rate"]}%</span></p>
                        <p className="text-sm">Applications: {data.Applications}</p>
                        <p className="text-sm">Responses: {data.Responses}</p>
                        <p className="text-sm">Interviews: {data.Interviews}</p>
                        {data.isBest && (
                          <Badge className="mt-2 bg-yellow-100 text-yellow-800">
                            <Award className="h-3 w-3 mr-1" />
                            Best Performer
                          </Badge>
                        )}
                      </div>
                    )
                  }
                  return null
                }}
              />
              <Legend />
              <Bar dataKey="Success Rate" fill="#3b82f6" radius={[8, 8, 0, 0]}>
                {chartData.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`}
                    fill={entry.isBest ? "#eab308" : COLORS[index % COLORS.length]} 
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Detailed Metrics Table */}
      <Card>
        <CardHeader>
          <CardTitle>Detailed Metrics</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2 px-2 font-semibold text-sm">Version</th>
                  <th className="text-left py-2 px-2 font-semibold text-sm">Type</th>
                  <th className="text-right py-2 px-2 font-semibold text-sm">Apps</th>
                  <th className="text-right py-2 px-2 font-semibold text-sm">Responses</th>
                  <th className="text-right py-2 px-2 font-semibold text-sm">Interviews</th>
                  <th className="text-right py-2 px-2 font-semibold text-sm">Success Rate</th>
                </tr>
              </thead>
              <tbody>
                {testingData.versions
                  .sort((a, b) => b.success_rate - a.success_rate)
                  .map((version, idx) => (
                    <tr key={version.version_id} className="border-b last:border-0 hover:bg-gray-50">
                      <td className="py-3 px-2">
                        <div className="flex items-center gap-2">
                          {version.version_id === testingData.best_performing_version && (
                            <Award className="h-4 w-4 text-yellow-500" fill="currentColor" />
                          )}
                          <span className="text-sm font-medium">{version.version_name}</span>
                        </div>
                      </td>
                      <td className="py-3 px-2">
                        <Badge variant="outline" className="text-xs">
                          {version.version_type}
                        </Badge>
                      </td>
                      <td className="py-3 px-2 text-right text-sm">{version.applications_count}</td>
                      <td className="py-3 px-2 text-right text-sm">{version.response_count}</td>
                      <td className="py-3 px-2 text-right text-sm">{version.interview_count}</td>
                      <td className="py-3 px-2 text-right">
                        <span className={`text-sm font-semibold ${
                          version.success_rate >= 0.7 ? "text-green-600" :
                          version.success_rate >= 0.4 ? "text-yellow-600" :
                          "text-red-600"
                        }`}>
                          {Math.round(version.success_rate * 100)}%
                        </span>
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Recommendations */}
      {testingData.recommendations && testingData.recommendations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Recommendations</CardTitle>
            <CardDescription>Based on performance analysis</CardDescription>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {testingData.recommendations.map((rec, idx) => (
                <li key={idx} className="flex gap-2 text-sm">
                  <TrendingUp className="h-4 w-4 text-blue-500 flex-shrink-0 mt-0.5" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

