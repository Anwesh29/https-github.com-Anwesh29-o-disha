"use client";

import { useState } from 'react';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Users, 
  Code, 
  Briefcase, 
  History,
  ChevronDown,
  ChevronUp,
  MessageSquare,
  Award
} from 'lucide-react';

interface CollaborationMatch {
  student_id: string;
  student_name: string;
  branch: string;
  year: number;
  match_score: number;
  complementary_skills: string[];
  common_skills: string[];
  active_projects: number;
  collaboration_history: number;
  explanation: string;
}

interface CollaborationMatchCardProps {
  match: CollaborationMatch;
  projectTitle: string;
  onSendRequest: (match: CollaborationMatch) => void;
}

export default function CollaborationMatchCard({
  match,
  projectTitle,
  onSendRequest
}: CollaborationMatchCardProps) {
  const [showDetails, setShowDetails] = useState(false);

  // Match score color
  const getMatchScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 border-green-600 bg-green-50';
    if (score >= 60) return 'text-yellow-600 border-yellow-600 bg-yellow-50';
    return 'text-orange-600 border-orange-600 bg-orange-50';
  };

  // Match score background
  const getMatchScoreBg = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-orange-500';
  };

  return (
    <Card className="relative hover:shadow-md transition-shadow">
      {/* Match Score Badge */}
      <div className={`absolute -top-2 -right-2 px-3 py-1 rounded-full border-2 ${getMatchScoreColor(match.match_score)}`}>
        <span className="text-sm font-bold">{match.match_score}% Match</span>
      </div>

      <CardHeader>
        <CardTitle className="text-lg flex items-start justify-between pr-16">
          <div>
            <div className="font-semibold">{match.student_name}</div>
            <div className="text-sm text-muted-foreground font-normal">
              {match.branch} • Year {match.year}
            </div>
          </div>
        </CardTitle>

        {/* Match Score Visualization */}
        <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 mt-3">
          <div
            className={`${getMatchScoreBg(match.match_score)} h-2 rounded-full transition-all`}
            style={{ width: `${match.match_score}%` }}
          />
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Skills Section */}
        <div className="space-y-3">
          {/* Complementary Skills */}
          {match.complementary_skills.length > 0 && (
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-2 flex items-center gap-2">
                <Code className="w-3 h-3" />
                Can Help With
              </p>
              <div className="flex flex-wrap gap-1">
                {match.complementary_skills.slice(0, showDetails ? undefined : 4).map((skill, idx) => (
                  <Badge key={idx} className="bg-green-500 text-white text-xs">
                    {skill}
                  </Badge>
                ))}
                {!showDetails && match.complementary_skills.length > 4 && (
                  <Badge variant="outline" className="text-xs">
                    +{match.complementary_skills.length - 4} more
                  </Badge>
                )}
              </div>
            </div>
          )}

          {/* Common Skills */}
          {match.common_skills.length > 0 && (
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-2 flex items-center gap-2">
                <Award className="w-3 h-3" />
                Shared Expertise
              </p>
              <div className="flex flex-wrap gap-1">
                {match.common_skills.slice(0, showDetails ? undefined : 3).map((skill, idx) => (
                  <Badge key={idx} variant="secondary" className="text-xs">
                    {skill}
                  </Badge>
                ))}
                {!showDetails && match.common_skills.length > 3 && (
                  <Badge variant="outline" className="text-xs">
                    +{match.common_skills.length - 3} more
                  </Badge>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Activity Section */}
        <div className="flex items-center gap-4 text-sm">
          <div className="flex items-center gap-1 text-muted-foreground">
            <Briefcase className="w-4 h-4" />
            <span>{match.active_projects} active project{match.active_projects !== 1 ? 's' : ''}</span>
          </div>
          {match.collaboration_history > 0 && (
            <div className="flex items-center gap-1 text-muted-foreground">
              <History className="w-4 h-4" />
              <span>{match.collaboration_history} past collaboration{match.collaboration_history !== 1 ? 's' : ''}</span>
            </div>
          )}
        </div>

        {/* Special Badges */}
        <div className="flex flex-wrap gap-2">
          {match.collaboration_history >= 3 && (
            <Badge variant="outline" className="text-xs border-purple-500 text-purple-700 dark:text-purple-300">
              <Users className="w-3 h-3 mr-1" />
              Active Collaborator
            </Badge>
          )}
          {match.active_projects < 3 && (
            <Badge variant="outline" className="text-xs border-green-500 text-green-700 dark:text-green-300">
              Available
            </Badge>
          )}
        </div>

        {/* Match Explanation */}
        <div className="bg-blue-50 dark:bg-blue-950 p-3 rounded-lg border border-blue-200 dark:border-blue-800">
          <p className="text-sm text-blue-900 dark:text-blue-100">
            {match.explanation}
          </p>
        </div>

        {/* Expandable Details */}
        {showDetails && (
          <div className="space-y-3 pt-3 border-t">
            <div>
              <p className="text-sm font-medium mb-2">Why This Match?</p>
              <ul className="space-y-1 text-sm text-muted-foreground">
                {match.complementary_skills.length > 0 && (
                  <li className="flex items-start gap-2">
                    <span className="text-green-500">✓</span>
                    <span>Has {match.complementary_skills.length} skills you're looking to learn</span>
                  </li>
                )}
                {match.common_skills.length > 0 && (
                  <li className="flex items-start gap-2">
                    <span className="text-blue-500">✓</span>
                    <span>Shares {match.common_skills.length} skills with you for better collaboration</span>
                  </li>
                )}
                {match.active_projects < 3 && (
                  <li className="flex items-start gap-2">
                    <span className="text-green-500">✓</span>
                    <span>Available for collaboration with {match.active_projects} active project{match.active_projects !== 1 ? 's' : ''}</span>
                  </li>
                )}
                {match.collaboration_history > 0 && (
                  <li className="flex items-start gap-2">
                    <span className="text-purple-500">✓</span>
                    <span>Experienced collaborator with {match.collaboration_history} past projects</span>
                  </li>
                )}
              </ul>
            </div>

            <div className="bg-gray-50 dark:bg-gray-900 p-3 rounded">
              <p className="text-xs font-medium text-muted-foreground mb-2">
                Project Context
              </p>
              <p className="text-sm">{projectTitle}</p>
            </div>
          </div>
        )}
      </CardContent>

      <CardFooter className="flex flex-wrap gap-2">
        <Button
          onClick={() => onSendRequest(match)}
          className="flex-1 flex items-center gap-2"
        >
          <MessageSquare className="w-4 h-4" />
          Send Request
        </Button>
        <Button
          variant="outline"
          onClick={() => setShowDetails(!showDetails)}
          className="flex items-center gap-2"
        >
          {showDetails ? (
            <>
              <ChevronUp className="w-4 h-4" />
              Less
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4" />
              More
            </>
          )}
        </Button>
      </CardFooter>
    </Card>
  );
}

