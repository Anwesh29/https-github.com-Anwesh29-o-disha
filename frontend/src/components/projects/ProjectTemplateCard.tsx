"use client";

import { useState } from 'react';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  Clock, 
  Users, 
  ChevronDown, 
  ChevronUp, 
  ExternalLink,
  Code,
  BookOpen,
  CheckCircle2,
  Star
} from 'lucide-react';

interface ProjectTemplate {
  id: string;
  title: string;
  description: string;
  domain: string;
  difficulty: string;
  skills_required: string[];
  skills_learned: string[];
  estimated_hours: number;
  learning_outcomes: string[];
  example_features: string[];
  tech_stack: string[];
  prerequisites?: string[];
  difficulty_level: number;
  resource_links?: string[];
  github_examples?: string[];
  is_active: boolean;
  usage_count: number;
  avg_completion_rate?: number;
}

interface ProjectTemplateCardProps {
  template: ProjectTemplate;
  onUseTemplate: (template: ProjectTemplate) => void;
}

export default function ProjectTemplateCard({
  template,
  onUseTemplate
}: ProjectTemplateCardProps) {
  const [showDetails, setShowDetails] = useState(false);

  // Domain color mapping
  const getDomainColor = (domain: string) => {
    switch (domain.toLowerCase()) {
      case 'web_development':
        return 'bg-blue-500 text-white';
      case 'machine_learning':
        return 'bg-purple-500 text-white';
      case 'mobile_development':
        return 'bg-green-500 text-white';
      case 'data_science':
        return 'bg-orange-500 text-white';
      case 'devops':
        return 'bg-red-500 text-white';
      case 'iot':
        return 'bg-yellow-600 text-white';
      default:
        return 'bg-gray-500 text-white';
    }
  };

  // Difficulty stars
  const renderDifficultyStars = () => {
    return (
      <div className="flex items-center gap-1">
        {[...Array(5)].map((_, idx) => (
          <Star
            key={idx}
            className={`w-3 h-3 ${
              idx < template.difficulty_level
                ? 'fill-yellow-400 text-yellow-400'
                : 'text-gray-300'
            }`}
          />
        ))}
      </div>
    );
  };

  // Truncate description
  const truncatedDescription = template.description.length > 150
    ? template.description.slice(0, 150) + '...'
    : template.description;

  return (
    <Card className="hover:shadow-lg transition-shadow cursor-pointer" onClick={() => !showDetails && setShowDetails(true)}>
      <CardHeader>
        <div className="flex items-start justify-between mb-2">
          <CardTitle className="text-lg">{template.title}</CardTitle>
          {template.usage_count > 50 && (
            <Badge variant="secondary" className="ml-2">
              Popular
            </Badge>
          )}
        </div>
        
        <div className="flex flex-wrap gap-2 mt-2">
          <Badge className={getDomainColor(template.domain)}>
            {template.domain.replace('_', ' ')}
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            {template.difficulty}
            <span className="ml-1">{renderDifficultyStars()}</span>
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <Clock className="w-3 h-3" />
            {template.estimated_hours}h
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <Users className="w-3 h-3" />
            {template.usage_count} students
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Description */}
        <p className="text-sm text-muted-foreground">
          {showDetails ? template.description : truncatedDescription}
        </p>

        {/* Skills Required (Preview) */}
        <div>
          <p className="text-xs font-medium text-muted-foreground mb-2">Skills Required</p>
          <div className="flex flex-wrap gap-1">
            {template.skills_required.slice(0, 5).map((skill, idx) => (
              <Badge key={idx} variant="secondary" className="text-xs">
                {skill}
              </Badge>
            ))}
            {template.skills_required.length > 5 && (
              <Badge variant="outline" className="text-xs">
                +{template.skills_required.length - 5} more
              </Badge>
            )}
          </div>
        </div>

        {/* Expandable Details */}
        {showDetails && (
          <div className="space-y-4 pt-4 border-t">
            {/* Learning Outcomes */}
            <div>
              <p className="text-sm font-medium mb-2 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                Learning Outcomes
              </p>
              <ul className="space-y-1">
                {template.learning_outcomes.map((outcome, idx) => (
                  <li key={idx} className="text-sm flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
                    <span>{outcome}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Skills You'll Learn */}
            <div>
              <p className="text-sm font-medium mb-2 flex items-center gap-2">
                <Code className="w-4 h-4" />
                Skills You'll Learn
              </p>
              <div className="flex flex-wrap gap-2">
                {template.skills_learned.map((skill, idx) => (
                  <Badge key={idx} variant="default">
                    {skill}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Example Features */}
            <div>
              <p className="text-sm font-medium mb-2">Example Features</p>
              <ul className="grid grid-cols-2 gap-2">
                {template.example_features.map((feature, idx) => (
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
                {template.tech_stack.map((tech, idx) => (
                  <Badge key={idx} variant="secondary" className="font-mono">
                    {tech}
                  </Badge>
                ))}
              </div>
            </div>

            {/* Prerequisites */}
            {template.prerequisites && template.prerequisites.length > 0 && (
              <div className="bg-yellow-50 dark:bg-yellow-950 p-3 rounded border border-yellow-200 dark:border-yellow-800">
                <p className="text-sm font-medium text-yellow-800 dark:text-yellow-200 mb-2">
                  Prerequisites
                </p>
                <div className="flex flex-wrap gap-2">
                  {template.prerequisites.map((prereq, idx) => (
                    <Badge key={idx} variant="outline" className="border-yellow-500">
                      {prereq}
                    </Badge>
                  ))}
                </div>
              </div>
            )}

            {/* Resources */}
            {template.resource_links && template.resource_links.length > 0 && (
              <div>
                <p className="text-sm font-medium mb-2">Learning Resources</p>
                <div className="space-y-2">
                  {template.resource_links.map((link, idx) => (
                    <a
                      key={idx}
                      href={link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <ExternalLink className="w-3 h-3" />
                      {new URL(link).hostname}
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* GitHub Examples */}
            {template.github_examples && template.github_examples.length > 0 && (
              <div>
                <p className="text-sm font-medium mb-2">Example Projects on GitHub</p>
                <div className="space-y-2">
                  {template.github_examples.map((repo, idx) => (
                    <a
                      key={idx}
                      href={repo}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <ExternalLink className="w-3 h-3" />
                      {repo.replace('https://github.com/', '')}
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* Completion Rate */}
            {template.avg_completion_rate && (
              <div className="bg-green-50 dark:bg-green-950 p-3 rounded border border-green-200 dark:border-green-800">
                <p className="text-sm font-medium text-green-800 dark:text-green-200">
                  Average Completion Rate: {Math.round(template.avg_completion_rate * 100)}%
                </p>
                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 mt-2">
                  <div
                    className="bg-green-600 h-2 rounded-full"
                    style={{ width: `${template.avg_completion_rate * 100}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        )}
      </CardContent>

      <CardFooter className="flex flex-wrap gap-2">
        <Button
          onClick={(e) => {
            e.stopPropagation();
            onUseTemplate(template);
          }}
          className="flex-1"
        >
          Use Template
        </Button>
        <Button
          variant="outline"
          onClick={(e) => {
            e.stopPropagation();
            setShowDetails(!showDetails);
          }}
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
              Details
            </>
          )}
        </Button>
      </CardFooter>
    </Card>
  );
}

