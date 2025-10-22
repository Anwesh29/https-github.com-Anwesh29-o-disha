"use client";

import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  GitCommit, 
  Star, 
  GitFork, 
  Users, 
  ExternalLink,
  RefreshCw,
  ChevronDown,
  ChevronUp,
  Code
} from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

interface GitHubStats {
  commits: number;
  stars: number;
  forks: number;
  languages: { [key: string]: number };
  contributors?: number;
  last_updated?: string;
}

interface GitHubStatsCardProps {
  githubStats: GitHubStats;
  githubUrl: string;
  onSync: () => void;
  isLoading?: boolean;
}

// Language color mapping (common GitHub language colors)
const getLanguageColor = (language: string): string => {
  const colors: { [key: string]: string } = {
    'javascript': 'bg-yellow-400',
    'typescript': 'bg-blue-500',
    'python': 'bg-blue-600',
    'java': 'bg-red-600',
    'html': 'bg-orange-500',
    'css': 'bg-blue-400',
    'go': 'bg-cyan-500',
    'rust': 'bg-orange-700',
    'c++': 'bg-pink-500',
    'c': 'bg-gray-600',
    'ruby': 'bg-red-500',
    'php': 'bg-indigo-500',
    'swift': 'bg-orange-400',
    'kotlin': 'bg-purple-500',
    'dart': 'bg-blue-500',
  };
  return colors[language.toLowerCase()] || 'bg-gray-500';
};

export default function GitHubStatsCard({
  githubStats,
  githubUrl,
  onSync,
  isLoading = false
}: GitHubStatsCardProps) {
  const [showLanguages, setShowLanguages] = useState(false);

  // Calculate language percentages
  const totalBytes = Object.values(githubStats.languages).reduce((a, b) => a + b, 0);
  const languagePercentages = Object.entries(githubStats.languages)
    .map(([lang, bytes]) => ({
      language: lang,
      bytes,
      percentage: (bytes / totalBytes) * 100
    }))
    .sort((a, b) => b.percentage - a.percentage);

  const topLanguages = languagePercentages.slice(0, 3);
  const allLanguages = languagePercentages;

  // Format numbers
  const formatNumber = (num: number): string => {
    if (num >= 1000) {
      return `${(num / 1000).toFixed(1)}k`;
    }
    return num.toString();
  };

  return (
    <Card className="bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-medium flex items-center gap-2">
            <Code className="w-4 h-4" />
            GitHub Statistics
          </CardTitle>
          <a
            href={githubUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="text-blue-600 hover:text-blue-800 dark:text-blue-400"
          >
            <ExternalLink className="w-4 h-4" />
          </a>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 gap-3">
          {/* Commits */}
          <div className="flex items-center gap-2 p-2 bg-white dark:bg-gray-800 rounded-lg">
            <GitCommit className="w-4 h-4 text-green-600" />
            <div>
              <p className="text-xs text-muted-foreground">Commits</p>
              <p className="text-lg font-bold">{formatNumber(githubStats.commits)}</p>
            </div>
          </div>

          {/* Stars */}
          <div className="flex items-center gap-2 p-2 bg-white dark:bg-gray-800 rounded-lg">
            <Star className="w-4 h-4 text-yellow-500" />
            <div>
              <p className="text-xs text-muted-foreground">Stars</p>
              <p className="text-lg font-bold">{formatNumber(githubStats.stars)}</p>
            </div>
          </div>

          {/* Forks */}
          <div className="flex items-center gap-2 p-2 bg-white dark:bg-gray-800 rounded-lg">
            <GitFork className="w-4 h-4 text-blue-600" />
            <div>
              <p className="text-xs text-muted-foreground">Forks</p>
              <p className="text-lg font-bold">{formatNumber(githubStats.forks)}</p>
            </div>
          </div>

          {/* Contributors */}
          {githubStats.contributors !== undefined && (
            <div className="flex items-center gap-2 p-2 bg-white dark:bg-gray-800 rounded-lg">
              <Users className="w-4 h-4 text-purple-600" />
              <div>
                <p className="text-xs text-muted-foreground">Contributors</p>
                <p className="text-lg font-bold">{githubStats.contributors}</p>
              </div>
            </div>
          )}
        </div>

        {/* Languages */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <p className="text-xs font-medium text-muted-foreground">Languages</p>
            {allLanguages.length > 3 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowLanguages(!showLanguages)}
                className="h-6 text-xs"
              >
                {showLanguages ? (
                  <>
                    <ChevronUp className="w-3 h-3 mr-1" />
                    Less
                  </>
                ) : (
                  <>
                    <ChevronDown className="w-3 h-3 mr-1" />
                    All
                  </>
                )}
              </Button>
            )}
          </div>

          {/* Language Badges */}
          <div className="space-y-2">
            {(showLanguages ? allLanguages : topLanguages).map(({ language, percentage }) => (
              <div key={language} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <div className={`w-3 h-3 rounded-full ${getLanguageColor(language)}`} />
                    <span className="font-medium">{language}</span>
                  </div>
                  <span className="text-muted-foreground">{percentage.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-1.5">
                  <div
                    className={`${getLanguageColor(language)} h-1.5 rounded-full transition-all`}
                    style={{ width: `${percentage}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Last Synced */}
        {githubStats.last_updated && (
          <div className="flex items-center justify-between text-xs text-muted-foreground pt-2 border-t">
            <span>
              Updated {formatDistanceToNow(new Date(githubStats.last_updated), { addSuffix: true })}
            </span>
            <Button
              variant="ghost"
              size="sm"
              onClick={onSync}
              disabled={isLoading}
              className="h-6 text-xs"
            >
              <RefreshCw className={`w-3 h-3 mr-1 ${isLoading ? 'animate-spin' : ''}`} />
              Sync
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

