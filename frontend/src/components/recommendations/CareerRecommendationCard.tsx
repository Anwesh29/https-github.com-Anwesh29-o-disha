"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ChevronDown, ChevronUp, TrendingUp, Briefcase, DollarSign, Clock, BookOpen } from "lucide-react";

interface CareerPathInfo {
  id: string;
  name: string;
  category: string;
  description: string;
  avg_salary_range: string;
  job_count_estimate: number;
  growth_rate: string;
}

interface RecommendationExplanation {
  why_recommended: string;
  matching_skills: string[];
  skill_gaps: string[];
  gap_severity: string;
  estimated_time_to_ready: string;
  cluster_insight?: string;
}

interface CareerRecommendation {
  career_path: CareerPathInfo;
  match_score: number;
  rank: number;
  explanation: RecommendationExplanation;
}

interface CareerRecommendationCardProps {
  recommendation: CareerRecommendation;
  onViewDetails?: (careerPathId: string) => void;
}

export function CareerRecommendationCard({ recommendation, onViewDetails }: CareerRecommendationCardProps) {
  const [showDetails, setShowDetails] = useState(false);
  const router = useRouter();
  
  const { career_path, match_score, rank, explanation } = recommendation;
  
  // Get color based on match score
  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-green-600 bg-green-100";
    if (score >= 60) return "text-yellow-600 bg-yellow-100";
    return "text-orange-600 bg-orange-100";
  };
  
  const getGapSeverityColor = (severity: string) => {
    if (severity === "low") return "text-green-600 bg-green-100";
    if (severity === "medium") return "text-yellow-600 bg-yellow-100";
    return "text-red-600 bg-red-100";
  };
  
  return (
    <Card className="relative hover:shadow-lg transition-shadow">
      {/* Rank Badge */}
      <div className="absolute top-4 right-4">
        <Badge className={`${getScoreColor(match_score)} font-bold`}>
          #{rank} Match
        </Badge>
      </div>
      
      <CardHeader>
        <CardTitle className="text-2xl pr-24">{career_path.name}</CardTitle>
        <CardDescription className="text-base">{career_path.category}</CardDescription>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {/* Match Score */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-sm font-medium">Match Score</span>
            <span className={`text-lg font-bold ${getScoreColor(match_score).split(' ')[0]}`}>
              {match_score}%
            </span>
          </div>
          <Progress value={match_score} className="h-2" />
        </div>
        
        {/* Key Info Row */}
        <div className="grid grid-cols-3 gap-4 py-3 border-t border-b">
          <div className="flex items-center gap-2">
            <DollarSign className="w-4 h-4 text-gray-500" />
            <div>
              <div className="text-xs text-gray-500">Salary</div>
              <div className="text-sm font-medium">{career_path.avg_salary_range}</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-gray-500" />
            <div>
              <div className="text-xs text-gray-500">Jobs</div>
              <div className="text-sm font-medium">{career_path.job_count_estimate?.toLocaleString() || 'N/A'}</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-gray-500" />
            <div>
              <div className="text-xs text-gray-500">Growth</div>
              <div className="text-sm font-medium capitalize">{career_path.growth_rate}</div>
            </div>
          </div>
        </div>
        
        {/* Why Recommended */}
        <div className="space-y-2">
          <h4 className="font-medium text-sm">Why Recommended</h4>
          <p className="text-sm text-gray-700">{explanation.why_recommended}</p>
        </div>
        
        {/* Matching Skills */}
        {explanation.matching_skills.length > 0 && (
          <div className="space-y-2">
            <h4 className="font-medium text-sm">Your Matching Skills</h4>
            <div className="flex flex-wrap gap-2">
              {explanation.matching_skills.slice(0, showDetails ? undefined : 5).map((skill) => (
                <Badge key={skill} variant="outline" className="bg-green-50 text-green-700 border-green-300">
                  {skill}
                </Badge>
              ))}
              {!showDetails && explanation.matching_skills.length > 5 && (
                <Badge variant="outline" className="bg-gray-50">
                  +{explanation.matching_skills.length - 5} more
                </Badge>
              )}
            </div>
          </div>
        )}
        
        {/* Skill Gaps */}
        {explanation.skill_gaps.length > 0 && (
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <h4 className="font-medium text-sm">Skills to Develop</h4>
              <Badge className={`text-xs ${getGapSeverityColor(explanation.gap_severity)}`}>
                {explanation.gap_severity} priority
              </Badge>
            </div>
            <div className="flex flex-wrap gap-2">
              {explanation.skill_gaps.slice(0, showDetails ? undefined : 5).map((skill) => (
                <Badge key={skill} variant="outline" className="bg-orange-50 text-orange-700 border-orange-300">
                  {skill}
                </Badge>
              ))}
              {!showDetails && explanation.skill_gaps.length > 5 && (
                <Badge variant="outline" className="bg-gray-50">
                  +{explanation.skill_gaps.length - 5} more
                </Badge>
              )}
            </div>
          </div>
        )}
        
        {/* Time to Ready */}
        <div className="flex items-center gap-2 text-sm text-gray-600">
          <Clock className="w-4 h-4" />
          <span>Estimated time to ready: <span className="font-medium">{explanation.estimated_time_to_ready}</span></span>
        </div>
        
        {/* Cluster Insight */}
        {explanation.cluster_insight && showDetails && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-800">
            <p className="font-medium mb-1">💡 Insight</p>
            <p>{explanation.cluster_insight}</p>
          </div>
        )}
        
        {/* Show Details Button */}
        <Button
          variant="ghost"
          className="w-full mt-2"
          onClick={() => setShowDetails(!showDetails)}
        >
          {showDetails ? (
            <>
              <ChevronUp className="w-4 h-4 mr-2" />
              Show Less
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4 mr-2" />
              Show Details
            </>
          )}
        </Button>
        
        {/* Expanded Details */}
        {showDetails && (
          <div className="space-y-4 pt-4 border-t">
            <div>
              <h4 className="font-medium text-sm mb-2">About this Career</h4>
              <p className="text-sm text-gray-700">{career_path.description}</p>
            </div>
            
            {/* Action Buttons */}
            <div className="flex gap-2">
              <Button
                className="flex-1"
                onClick={() => router.push(`/student/learning-path?career=${career_path.id}`)}
              >
                <BookOpen className="w-4 h-4 mr-2" />
                View Learning Path
              </Button>
              <Button variant="outline" className="flex-1">
                Find Jobs
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

