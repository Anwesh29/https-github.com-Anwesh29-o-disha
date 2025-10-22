"use client"

import { Badge } from "@/components/ui/badge"
import { TrendingUp, TrendingDown, Minus } from "lucide-react"

interface MatchScoreBadgeProps {
  score: number
  size?: 'sm' | 'md' | 'lg'
  showIcon?: boolean
  className?: string
}

export function MatchScoreBadge({ 
  score, 
  size = 'md', 
  showIcon = true,
  className = ""
}: MatchScoreBadgeProps) {
  // Determine color variant and text based on score
  const getMatchDetails = (score: number) => {
    if (score >= 90) {
      return {
        variant: "default" as const, // Green
        text: "Excellent Match",
        bgColor: "bg-green-100 text-green-800 border-green-300",
        icon: TrendingUp
      }
    } else if (score >= 80) {
      return {
        variant: "default" as const, // Light green
        text: "Very Good Match",
        bgColor: "bg-emerald-100 text-emerald-700 border-emerald-300",
        icon: TrendingUp
      }
    } else if (score >= 70) {
      return {
        variant: "secondary" as const, // Blue
        text: "Good Match",
        bgColor: "bg-blue-100 text-blue-800 border-blue-300",
        icon: Minus
      }
    } else if (score >= 60) {
      return {
        variant: "outline" as const, // Yellow
        text: "Fair Match",
        bgColor: "bg-yellow-100 text-yellow-800 border-yellow-300",
        icon: Minus
      }
    } else {
      return {
        variant: "destructive" as const, // Red
        text: "Low Match",
        bgColor: "bg-red-100 text-red-800 border-red-300",
        icon: TrendingDown
      }
    }
  }

  const { bgColor, icon: Icon } = getMatchDetails(score)

  // Size classes
  const sizeClasses = {
    sm: "text-xs px-2 py-0.5",
    md: "text-sm px-3 py-1",
    lg: "text-base px-4 py-1.5"
  }

  const iconSizes = {
    sm: 12,
    md: 14,
    lg: 16
  }

  return (
    <div className={`inline-flex items-center gap-1.5 rounded-full border ${bgColor} ${sizeClasses[size]} font-semibold ${className}`}>
      {showIcon && <Icon size={iconSizes[size]} />}
      <span>{score}% Match</span>
    </div>
  )
}

