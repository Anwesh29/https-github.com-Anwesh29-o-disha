"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CareerRecommendationCard } from "@/components/recommendations/CareerRecommendationCard";
import { useToast } from "@/hooks/use-toast";
import { RefreshCw, Loader2, Sparkles, Clock } from "lucide-react";
import { useState } from "react";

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

interface RecommendationsResponse {
  recommendations: CareerRecommendation[];
  total_careers_analyzed: number;
  generated_at: string;
  cached: boolean;
  model_version: string;
}

export default function RecommendationsPage() {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [isRefreshing, setIsRefreshing] = useState(false);
  
  // Fetch recommendations
  const { data: recommendationsData, isLoading, error } = useQuery({
    queryKey: ["career-recommendations"],
    queryFn: async () => {
      const response = await api.post<RecommendationsResponse>("/api/recommendations/career-paths", {
        top_k: 3
      });
      return response.data;
    },
    staleTime: 24 * 60 * 60 * 1000, // 24 hours
  });
  
  // Refresh mutation
  const refreshMutation = useMutation({
    mutationFn: async () => {
      setIsRefreshing(true);
      const response = await api.post<RecommendationsResponse>("/api/recommendations/career-paths", {
        top_k: 3
      });
      return response.data;
    },
    onSuccess: (data) => {
      queryClient.setQueryData(["career-recommendations"], data);
      toast({
        title: "Success",
        description: "Recommendations refreshed successfully"
      });
      setIsRefreshing(false);
    },
    onError: (error: any) => {
      const errorMessage = handleApiError(error);
      toast({
        title: "Error",
        description: errorMessage,
        variant: "destructive"
      });
      setIsRefreshing(false);
    }
  });
  
  const handleRefresh = () => {
    refreshMutation.mutate();
  };
  
  const handleViewDetails = (careerPathId: string) => {
    // TODO: Navigate to career path details page
    console.log("View details for:", careerPathId);
    toast({
      title: "Coming Soon",
      description: "Career path details page will be available soon"
    });
  };
  
  // Format timestamp
  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
      hour12: true
    });
  };
  
  return (
    <div className="container max-w-6xl mx-auto py-8 px-4">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Sparkles className="w-8 h-8 text-purple-600" />
          <h1 className="text-4xl font-bold">Career Recommendations</h1>
        </div>
        <p className="text-lg text-gray-600">
          AI-powered career paths personalized for your profile
        </p>
      </div>
      
      {/* Loading State */}
      {isLoading && (
        <div className="flex flex-col items-center justify-center py-12 space-y-4">
          <Loader2 className="w-12 h-12 animate-spin text-purple-600" />
          <p className="text-gray-600">Analyzing your profile and generating recommendations...</p>
        </div>
      )}
      
      {/* Error State */}
      {error && (
        <Card className="border-red-200 bg-red-50">
          <CardHeader>
            <CardTitle className="text-red-800">Unable to Load Recommendations</CardTitle>
            <CardDescription className="text-red-600">
              {error instanceof Error ? error.message : "An error occurred while loading recommendations"}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button onClick={() => queryClient.invalidateQueries({ queryKey: ["career-recommendations"] })}>
              Try Again
            </Button>
          </CardContent>
        </Card>
      )}
      
      {/* Empty State */}
      {!isLoading && !error && (!recommendationsData || recommendationsData.recommendations.length === 0) && (
        <Card className="border-yellow-200 bg-yellow-50">
          <CardHeader>
            <CardTitle className="text-yellow-800">Complete Your Profile</CardTitle>
            <CardDescription className="text-yellow-700">
              Add more skills, projects, and certifications to get personalized career recommendations
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="default" onClick={() => window.location.href = '/student/profile'}>
              Update Profile
            </Button>
          </CardContent>
        </Card>
      )}
      
      {/* Recommendations */}
      {!isLoading && !error && recommendationsData && recommendationsData.recommendations.length > 0 && (
        <div className="space-y-6">
          {/* Metadata Card */}
          <Card className="bg-gradient-to-r from-purple-50 to-blue-50 border-purple-200">
            <CardContent className="py-4">
              <div className="flex items-center justify-between flex-wrap gap-4">
                <div className="flex items-center gap-6">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="bg-white">
                      {recommendationsData.total_careers_analyzed} careers analyzed
                    </Badge>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Clock className="w-4 h-4" />
                    {recommendationsData.cached ? "Cached" : "Fresh"} results from {formatTimestamp(recommendationsData.generated_at)}
                  </div>
                  <Badge variant="outline" className="bg-white text-xs">
                    Model {recommendationsData.model_version}
                  </Badge>
                </div>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleRefresh}
                  disabled={isRefreshing}
                >
                  {isRefreshing ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Refreshing...
                    </>
                  ) : (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2" />
                      Refresh
                    </>
                  )}
                </Button>
              </div>
            </CardContent>
          </Card>
          
          {/* Recommendation Cards */}
          <div className="grid gap-6">
            {recommendationsData.recommendations.map((recommendation) => (
              <CareerRecommendationCard
                key={recommendation.career_path.id}
                recommendation={recommendation}
                onViewDetails={handleViewDetails}
              />
            ))}
          </div>
          
          {/* Info Card */}
          <Card className="bg-blue-50 border-blue-200">
            <CardContent className="py-4">
              <div className="flex items-start gap-3">
                <div className="text-2xl">💡</div>
                <div className="space-y-1">
                  <p className="font-medium text-blue-900">Keep Your Profile Updated</p>
                  <p className="text-sm text-blue-700">
                    These recommendations are updated daily based on your profile. 
                    Add more skills and projects to improve match accuracy.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

