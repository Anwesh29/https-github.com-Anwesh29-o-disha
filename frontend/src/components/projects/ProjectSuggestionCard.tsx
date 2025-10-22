"use client";

import { useState } from 'react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Clock, 
  TrendingUp, 
  ChevronDown, 
  ChevronUp, 
  ExternalLink,
  Star,
  Code,
  BookOpen,
  CheckCircle2
} from 'lucide-react';

interface ProjectSuggestion {
  template_id: string;
  title: string;
  description: string;
  domain: string;
  difficulty: string;
  skills_required: string[];
  skills_learned: string[];
  estimated_hours: number;
  personalized_hours: number;
  learning_outcomes: string[];
  example_features: string[];
  tech_stack: string[];
  resource_links: string[];
  github_examples: string[];
  why_recommended: string;
  skill_gaps_addressed: string[];
  match_score: number;
}

interface ProjectSuggestionCardProps {
  suggestion: ProjectSuggestion;
  rank: number;
  onStartProject: (suggestion: ProjectSuggestion) => void;
}

export default function ProjectSuggestionCard({
  suggestion,
  rank,
  onStartProject
}: ProjectSuggestionCardProps) {
  const [showDetails, setShowDetails] = useState(false);

  // Difficulty color mapping
  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case 'beginner':
        return 'bg-green-500 text-white';
      case 'intermediate':
        return 'bg-yellow-500 text-white';
      case 'advanced':
        return 'bg-red-500 text-white';
      default:
        return 'bg-gray-500 text-white';
    }
  };

  // Match score color
  const getMatchScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-orange-600';
  };

  // Rank badge styling
  const getRankBadge = () => {
    if (rank === 1) {
      return (
        <Badge className="absolute -top-2 -right-2 bg-gradient-to-r from-yellow-400 to-yellow-600 text-white">
          <Star className="w-3 h-3 mr-1" />
          #1 Recommended
        </Badge>
      );
    }
    return (
      <Badge variant="outline" className="absolute -top-2 -right-2">
        #{rank}
      </Badge>
    );
  };

  return (
    <Card className={`relative ${rank === 1 ? 'border-2 border-yellow-400 shadow-lg' : ''}`}>
      {getRankBadge()}
      
      <CardHeader>
        <div className="flex items-start justify-between mb-2">
          <CardTitle className="text-xl">{suggestion.title}</CardTitle>
          <div className={`text-2xl font-bold ${getMatchScoreColor(suggestion.match_score)}`}>
            {suggestion.match_score}%
          </div>
        </div>
        
        <div className="flex flex-wrap gap-2 mt-2">
          <Badge className={getDifficultyColor(suggestion.difficulty)}>
            {suggestion.difficulty}
          </Badge>
          <Badge variant="secondary">{suggestion.domain.replace('_', ' ')}</Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <Clock className="w-3 h-3" />
            {suggestion.personalized_hours}h
            {suggestion.personalized_hours !== suggestion.estimated_hours && (
              <span className="text-xs text-muted-foreground ml-1">
                (was {suggestion.estimated_hours}h)
              </span>
            )}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Brief Description */}
        <p className="text-sm text-muted-foreground">
          {suggestion.description.slice(0, 200)}
          {suggestion.description.length > 200 && '...'}
        </p>

        {/* Why Recommended */}
        <div className="bg-blue-50 dark:bg-blue-950 p-3 rounded-lg border border-blue-200 dark:border-blue-800">
          <div className="flex items-start gap-2">
            <TrendingUp className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
            <div>
              <p className="text-sm font-medium text-blue-900 dark:text-blue-100 mb-1">
                Why This Project?
              </p>
              <p className="text-sm text-blue-700 dark:text-blue-300">
                {suggestion.why_recommended}
              </p>
            </div>
          </div>
        </div>

        {/* Skills Learned (Top 5) */}
        <div>
          <p className="text-sm font-medium mb-2 flex items-center gap-2">
            <Code className="w-4 h-4" />
            Skills You'll Learn
          </p>
          <div className="flex flex-wrap gap-2">
            {suggestion.skills_learned.slice(0, 5).map((skill, idx) => (
              <Badge
                key={idx}
                variant={suggestion.skill_gaps_addressed.includes(skill) ? "default" : "secondary"}
              >
                {skill}
              </Badge>
            ))}
            {suggestion.skills_learned.length > 5 && (
              <Badge variant="outline">
                +{suggestion.skills_learned.length - 5} more
              </Badge>
            )}
          </div>
        </div>

        {/* Skill Gaps Addressed */}
        {suggestion.skill_gaps_addressed.length > 0 && (
          <div className="bg-green-50 dark:bg-green-950 p-2 rounded border border-green-200 dark:border-green-800">
            <p className="text-xs font-medium text-green-800 dark:text-green-200 mb-1">
              Addresses Your Gaps:
            </p>
            <div className="flex flex-wrap gap-1">
              {suggestion.skill_gaps_addressed.map((gap, idx) => (
                <Badge key={idx} variant="outline" className="text-xs border-green-500 text-green-700 dark:text-green-300">
                  {gap}
                </Badge>
              ))}
            </div>
          </div>
        )}

        {/* Expandable Details */}
        {showDetails && (
          <div className="space-y-4 pt-4 border-t">
            {/* Full Description */}
            <div>
              <p className="text-sm font-medium mb-2">Full Description</p>
              <p className="text-sm text-muted-foreground">{suggestion.description}</p>
            </div>

            {/* Learning Outcomes */}
            <div>
              <p className="text-sm font-medium mb-2 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                Learning Outcomes
              </p>
              <ul className="space-y-1">
                {suggestion.learning_outcomes.map((outcome, idx) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
                    <span>{outcome}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Example Features */}
            <div>
              <p className="text-sm font-medium mb-2">Example Features to Build</p>
              <ul className="grid grid-cols-2 gap-2">
                {suggestion.example_features.map((feature, idx) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <span className="text-blue-500">•</span>
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Tech Stack */}
            <div>
              <p className="text-sm font-medium mb-2">Recommended Tech Stack</p>
              <div className="flex flex-wrap gap-2">
                {suggestion.tech_stack.map((tech, idx) => (
                  <Badge key={idx} variant="secondary">
                    {tech}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Resources */}
            {suggestion.resource_links.length > 0 && (
              <div>
                <p className="text-sm font-medium mb-2">Learning Resources</p>
                <div className="space-y-2">
                  {suggestion.resource_links.map((link, idx) => (
                    <a
                      key={idx}
                      href={link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                    >
                      <ExternalLink className="w-3 h-3" />
                      {new URL(link).hostname}
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* GitHub Examples */}
            {suggestion.github_examples.length > 0 && (
              <div>
                <p className="text-sm font-medium mb-2">Example Projects</p>
                <div className="space-y-2">
                  {suggestion.github_examples.map((repo, idx) => (
                    <a
                      key={idx}
                      href={repo}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                    >
                      <ExternalLink className="w-3 h-3" />
                      {repo.replace('https://github.com/', '')}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </CardContent>

      <CardFooter className="flex flex-wrap gap-2">
        <Button
          onClick={() => onStartProject(suggestion)}
          className="flex-1"
        >
          Start This Project
        </Button>
        <Button
          variant="outline"
          onClick={() => setShowDetails(!showDetails)}
          className="flex items-center gap-2"
        >
          {showDetails ? (
            <>
              <ChevronUp className="w-4 h-4" />
              Hide Details
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4" />
              Show Details
            </>
          )}
        </Button>
      </CardFooter>
    </Card>
  );
}

