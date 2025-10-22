"use client";

import { useState } from "react";
import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Loader2, Newspaper } from "lucide-react";
import { ContentCard } from "@/components/content/ContentCard";
import { toast } from "@/components/ui/use-toast";

interface ContentArticle {
  id: string;
  title: string;
  content_type: string;
  category: string;
  tags: string[];
  summary: string;
  content_body: string;
  author?: string;
  source_url?: string;
  image_url?: string;
  published_at: string;
  is_featured: boolean;
  view_count: number;
  engagement_count: number;
  created_at: string;
  user_engagement?: string;
}

interface ContentFeedResponse {
  items: ContentArticle[];
  next_cursor?: string;
  has_more: boolean;
  personalized: boolean;
}

export default function FeedPage() {
  const [category, setCategory] = useState<string>("all");
  const [contentType, setContentType] = useState<string>("all");
  const queryClient = useQueryClient();

  // Infinite scroll query for content feed
  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
    isError,
  } = useInfiniteQuery<ContentFeedResponse>({
    queryKey: ["content-feed", category, contentType],
    queryFn: async ({ pageParam = null }) => {
      const params = new URLSearchParams();
      if (category !== "all") params.append("category", category);
      if (contentType !== "all") params.append("content_type", contentType);
      if (pageParam) params.append("cursor", pageParam as string);
      params.append("limit", "20");

      const response = await api.get(`/api/content/feed?${params}`);
      return response.data;
    },
    getNextPageParam: (lastPage) =>
      lastPage.has_more ? lastPage.next_cursor : undefined,
    staleTime: 5 * 60 * 1000, // 5 minutes
    initialPageParam: null,
  });

  // Engagement mutation
  const engagementMutation = useMutation({
    mutationFn: async ({
      contentId,
      engagementType,
    }: {
      contentId: string;
      engagementType: string;
    }) => {
      await api.post(`/api/content/${contentId}/engage`, {
        engagement_type: engagementType,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["content-feed"] });
      toast({
        title: "Success",
        description: "Content engagement recorded",
      });
    },
    onError: () => {
      toast({
        title: "Error",
        description: "Failed to record engagement",
        variant: "destructive",
      });
    },
  });

  const handleEngage = (contentId: string, engagementType: string) => {
    engagementMutation.mutate({ contentId, engagementType });
  };

  const allArticles =
    data?.pages.flatMap((page) => page.items) || [];

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Page Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Newspaper className="h-8 w-8 text-primary" />
          <h1 className="text-3xl font-bold">Industry Insights</h1>
        </div>
        <p className="text-muted-foreground">
          Personalized tech news, career tips, and local ecosystem updates
        </p>
        {data?.pages[0]?.personalized && (
          <p className="text-sm text-primary mt-1">
            ✨ This feed is personalized for you based on your interests
          </p>
        )}
      </div>

      {/* Filters */}
      <div className="mb-6 flex flex-col sm:flex-row gap-4">
        {/* Category Tabs */}
        <Tabs value={category} onValueChange={setCategory} className="flex-1">
          <TabsList className="grid grid-cols-5 w-full">
            <TabsTrigger value="all">All</TabsTrigger>
            <TabsTrigger value="industry_news">Industry News</TabsTrigger>
            <TabsTrigger value="local_ecosystem">Local Ecosystem</TabsTrigger>
            <TabsTrigger value="skill_trends">Skill Trends</TabsTrigger>
            <TabsTrigger value="career_tips">Career Tips</TabsTrigger>
          </TabsList>
        </Tabs>

        {/* Content Type Filter */}
        <Select value={contentType} onValueChange={setContentType}>
          <SelectTrigger className="w-full sm:w-[200px]">
            <SelectValue placeholder="Content Type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Types</SelectItem>
            <SelectItem value="article">Articles</SelectItem>
            <SelectItem value="news">News</SelectItem>
            <SelectItem value="event">Events</SelectItem>
            <SelectItem value="alumni_story">Alumni Stories</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Loading State */}
      {isLoading && (
        <div className="flex justify-center items-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      )}

      {/* Error State */}
      {isError && (
        <Card className="p-8 text-center">
          <p className="text-muted-foreground">
            Failed to load content. Please try again later.
          </p>
        </Card>
      )}

      {/* Content Feed */}
      {!isLoading && !isError && (
        <>
          {allArticles.length === 0 ? (
            <Card className="p-12 text-center">
              <Newspaper className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <h3 className="text-lg font-semibold mb-2">No content available</h3>
              <p className="text-muted-foreground">
                Check back soon for new articles and updates!
              </p>
            </Card>
          ) : (
            <>
              {/* Content Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {allArticles.map((article) => (
                  <ContentCard
                    key={article.id}
                    content={article}
                    userEngagement={article.user_engagement}
                    onEngage={handleEngage}
                  />
                ))}
              </div>

              {/* Load More Button */}
              {hasNextPage && (
                <div className="flex justify-center mt-8">
                  <Button
                    onClick={() => fetchNextPage()}
                    disabled={isFetchingNextPage}
                    size="lg"
                  >
                    {isFetchingNextPage ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Loading more...
                      </>
                    ) : (
                      "Load More"
                    )}
                  </Button>
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}

