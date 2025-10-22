"use client";

import { useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Heart,
  Bookmark,
  Share2,
  Eye,
  ExternalLink,
  ChevronDown,
  ChevronUp,
} from "lucide-react";
import { formatDistanceToNow } from "date-fns";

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
  user_engagement?: string;
}

interface ContentCardProps {
  content: ContentArticle;
  userEngagement?: string;
  onEngage: (contentId: string, engagementType: string) => void;
  onCardClick?: (contentId: string) => void;
}

const contentTypeColors: Record<string, string> = {
  article: "bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200",
  news: "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200",
  event: "bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200",
  alumni_story: "bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200",
  career_tip: "bg-pink-100 text-pink-800 dark:bg-pink-900 dark:text-pink-200",
};

const categoryLabels: Record<string, string> = {
  industry_news: "Industry News",
  local_ecosystem: "Local Ecosystem",
  skill_trends: "Skill Trends",
  career_tips: "Career Tips",
  company_spotlight: "Company Spotlight",
};

export function ContentCard({
  content,
  userEngagement,
  onEngage,
  onCardClick,
}: ContentCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const hasUserLiked = userEngagement === "like";
  const hasUserSaved = userEngagement === "save";

  const handleCardClick = () => {
    if (onCardClick) {
      onCardClick(content.id);
    } else {
      setIsExpanded(!isExpanded);
    }
  };

  const handleEngagement = (
    e: React.MouseEvent,
    engagementType: string
  ) => {
    e.stopPropagation();
    onEngage(content.id, engagementType);
  };

  const publishedDate = new Date(content.published_at);
  const timeAgo = formatDistanceToNow(publishedDate, { addSuffix: true });

  return (
    <Card
      className={`hover:shadow-lg transition-shadow cursor-pointer ${
        content.is_featured ? "border-primary border-2" : ""
      }`}
      onClick={handleCardClick}
    >
      {/* Featured Image */}
      {content.image_url && (
        <div className="w-full h-48 overflow-hidden rounded-t-lg">
          <img
            src={content.image_url}
            alt={content.title}
            className="w-full h-full object-cover hover:scale-105 transition-transform"
          />
        </div>
      )}

      <CardHeader>
        {/* Badges */}
        <div className="flex flex-wrap gap-2 mb-2">
          <Badge
            className={
              contentTypeColors[content.content_type] || "bg-gray-100"
            }
          >
            {content.content_type.replace("_", " ")}
          </Badge>
          <Badge variant="outline">
            {categoryLabels[content.category] || content.category}
          </Badge>
          {content.is_featured && (
            <Badge className="bg-yellow-100 text-yellow-800">
              ⭐ Featured
            </Badge>
          )}
        </div>

        {/* Title */}
        <CardTitle className="line-clamp-2 hover:text-primary transition-colors">
          {content.title}
        </CardTitle>

        {/* Metadata */}
        <CardDescription className="flex items-center gap-2 text-xs">
          {content.author && <span>{content.author}</span>}
          {content.author && <span>•</span>}
          <span>{timeAgo}</span>
        </CardDescription>
      </CardHeader>

      <CardContent>
        {/* Summary */}
        <p className="text-sm text-muted-foreground mb-3 line-clamp-3">
          {content.summary}
        </p>

        {/* Tags */}
        {content.tags && content.tags.length > 0 && (
          <div className="flex flex-wrap gap-1 mb-3">
            {content.tags.slice(0, 5).map((tag, index) => (
              <Badge
                key={index}
                variant="secondary"
                className="text-xs"
              >
                {tag}
              </Badge>
            ))}
            {content.tags.length > 5 && (
              <Badge variant="secondary" className="text-xs">
                +{content.tags.length - 5} more
              </Badge>
            )}
          </div>
        )}

        {/* Expanded Content */}
        {isExpanded && (
          <div className="mt-4 border-t pt-4">
            <div
              className="prose prose-sm dark:prose-invert max-w-none"
              dangerouslySetInnerHTML={{ __html: content.content_body }}
            />
          </div>
        )}

        {/* Expand/Collapse Button */}
        <Button
          variant="ghost"
          size="sm"
          className="w-full mt-2"
          onClick={(e) => {
            e.stopPropagation();
            setIsExpanded(!isExpanded);
          }}
        >
          {isExpanded ? (
            <>
              <ChevronUp className="mr-1 h-4 w-4" />
              Show Less
            </>
          ) : (
            <>
              <ChevronDown className="mr-1 h-4 w-4" />
              Read More
            </>
          )}
        </Button>
      </CardContent>

      <CardFooter className="flex justify-between items-center border-t pt-4">
        {/* Engagement Actions */}
        <div className="flex gap-2">
          {/* Like Button */}
          <Button
            variant={hasUserLiked ? "default" : "outline"}
            size="sm"
            onClick={(e) => handleEngagement(e, "like")}
            className="gap-1"
          >
            <Heart
              className={`h-4 w-4 ${
                hasUserLiked ? "fill-current" : ""
              }`}
            />
            <span className="text-xs">
              {content.engagement_count > 0 ? content.engagement_count : ""}
            </span>
          </Button>

          {/* Save Button */}
          <Button
            variant={hasUserSaved ? "default" : "outline"}
            size="sm"
            onClick={(e) => handleEngagement(e, "save")}
          >
            <Bookmark
              className={`h-4 w-4 ${
                hasUserSaved ? "fill-current" : ""
              }`}
            />
          </Button>

          {/* Share Button */}
          <Button
            variant="outline"
            size="sm"
            onClick={(e) => handleEngagement(e, "share")}
          >
            <Share2 className="h-4 w-4" />
          </Button>
        </div>

        {/* View Count & Source Link */}
        <div className="flex items-center gap-3 text-xs text-muted-foreground">
          <div className="flex items-center gap-1">
            <Eye className="h-3 w-3" />
            <span>{content.view_count}</span>
          </div>
          {content.source_url && (
            <a
              href={content.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 hover:text-primary transition-colors"
              onClick={(e) => {
                e.stopPropagation();
                onEngage(content.id, "click");
              }}
            >
              <ExternalLink className="h-3 w-3" />
              <span>Source</span>
            </a>
          )}
        </div>
      </CardFooter>
    </Card>
  );
}

