"use client"

import { Card, CardContent, CardHeader } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  FileText,
  Download,
  Star,
  Trash2,
  MoreVertical,
  TrendingUp,
  Eye,
  Users,
  MessageSquare,
  StarOff
} from "lucide-react"

interface ResumeVersionData {
  id: string
  version_name: string
  version_type: string
  resume_url: string
  resume_filename: string
  file_format: string
  is_primary: boolean
  ats_score: number | null
  quality_score: number | null
  applications_count: number
  response_count: number
  interview_count: number
  success_rate: number | null
  created_at: string
}

interface ResumeVersionCardProps {
  version: ResumeVersionData
  onSetPrimary: () => void
  onDelete: () => void
  onDownload: () => void
  onAnalyze: () => void
  isPrimary?: boolean
}

export function ResumeVersionCard({
  version,
  onSetPrimary,
  onDelete,
  onDownload,
  onAnalyze,
  isPrimary
}: ResumeVersionCardProps) {
  const getVersionTypeBadgeColor = (type: string) => {
    switch (type) {
      case "technical":
        return "bg-blue-100 text-blue-800"
      case "research":
        return "bg-purple-100 text-purple-800"
      case "startup":
        return "bg-green-100 text-green-800"
      case "general":
        return "bg-gray-100 text-gray-800"
      default:
        return "bg-orange-100 text-orange-800"
    }
  }

  const getPerformanceBadge = () => {
    if (version.applications_count === 0) {
      return <Badge variant="secondary">Not Used Yet</Badge>
    }
    
    if (!version.success_rate) {
      return <Badge variant="secondary">No Data</Badge>
    }

    if (version.success_rate >= 0.7) {
      return <Badge className="bg-green-100 text-green-800">High Performing</Badge>
    } else if (version.success_rate >= 0.4) {
      return <Badge className="bg-yellow-100 text-yellow-800">Moderate</Badge>
    } else if (version.applications_count > 5) {
      return <Badge className="bg-red-100 text-red-800">Low Performing</Badge>
    }
    
    return <Badge variant="secondary">Limited Data</Badge>
  }

  const getScoreColor = (score: number | null) => {
    if (!score) return "text-gray-400"
    if (score >= 90) return "text-green-600"
    if (score >= 75) return "text-blue-600"
    if (score >= 60) return "text-yellow-600"
    return "text-red-600"
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
  }

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <h3 className="font-semibold text-lg">{version.version_name}</h3>
              {version.is_primary && (
                <Badge variant="default" className="bg-yellow-100 text-yellow-800">
                  <Star className="h-3 w-3 mr-1" fill="currentColor" />
                  Primary
                </Badge>
              )}
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <Badge className={getVersionTypeBadgeColor(version.version_type)}>
                {version.version_type.charAt(0).toUpperCase() + version.version_type.slice(1)}
              </Badge>
              {getPerformanceBadge()}
              <Badge variant="outline" className="uppercase">
                {version.file_format}
              </Badge>
            </div>
          </div>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm">
                <MoreVertical className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {!version.is_primary && (
                <>
                  <DropdownMenuItem onClick={onSetPrimary}>
                    <Star className="h-4 w-4 mr-2" />
                    Set as Primary
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                </>
              )}
              {version.is_primary && (
                <DropdownMenuItem disabled>
                  <StarOff className="h-4 w-4 mr-2" />
                  Already Primary
                </DropdownMenuItem>
              )}
              <DropdownMenuItem onClick={onDownload}>
                <Download className="h-4 w-4 mr-2" />
                Download
              </DropdownMenuItem>
              <DropdownMenuItem onClick={onAnalyze}>
                <Eye className="h-4 w-4 mr-2" />
                Analyze
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                onClick={onDelete}
                className="text-red-600"
                disabled={version.is_primary && version.applications_count > 0}
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Scores Section */}
        {(version.ats_score !== null || version.quality_score !== null) && (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-muted-foreground mb-1">ATS Score</p>
              <div className="flex items-baseline gap-2">
                <span className={`text-2xl font-bold ${getScoreColor(version.ats_score)}`}>
                  {version.ats_score ?? "--"}
                </span>
                <span className="text-xs text-muted-foreground">/100</span>
              </div>
              {version.ats_score !== null && (
                <Progress
                  value={version.ats_score}
                  className="h-1.5 mt-1"
                />
              )}
            </div>
            <div>
              <p className="text-xs text-muted-foreground mb-1">Quality Score</p>
              <div className="flex items-baseline gap-2">
                <span className={`text-2xl font-bold ${getScoreColor(version.quality_score)}`}>
                  {version.quality_score ?? "--"}
                </span>
                <span className="text-xs text-muted-foreground">/100</span>
              </div>
              {version.quality_score !== null && (
                <Progress
                  value={version.quality_score}
                  className="h-1.5 mt-1"
                />
              )}
            </div>
          </div>
        )}

        {/* Performance Metrics */}
        <div className="space-y-2">
          <p className="text-xs font-semibold text-muted-foreground">Performance Metrics</p>
          <div className="grid grid-cols-2 gap-3">
            <div className="flex items-center gap-2">
              <FileText className="h-4 w-4 text-blue-500" />
              <div>
                <p className="text-xs text-muted-foreground">Applications</p>
                <p className="text-sm font-semibold">{version.applications_count}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <MessageSquare className="h-4 w-4 text-green-500" />
              <div>
                <p className="text-xs text-muted-foreground">Responses</p>
                <p className="text-sm font-semibold">{version.response_count}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Users className="h-4 w-4 text-purple-500" />
              <div>
                <p className="text-xs text-muted-foreground">Interviews</p>
                <p className="text-sm font-semibold">{version.interview_count}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-orange-500" />
              <div>
                <p className="text-xs text-muted-foreground">Success Rate</p>
                <p className="text-sm font-semibold">
                  {version.success_rate !== null 
                    ? `${Math.round(version.success_rate * 100)}%` 
                    : "N/A"}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Metadata */}
        <div className="pt-2 border-t">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Created: {formatDate(version.created_at)}</span>
            <span className="truncate max-w-[150px]" title={version.resume_filename}>
              {version.resume_filename}
            </span>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

