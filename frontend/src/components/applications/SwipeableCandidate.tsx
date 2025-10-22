'use client';

import { useState } from 'react';
import { useSwipeable } from 'react-swipeable';
import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { ThumbsUp, ThumbsDown, X, Check, User, Mail, Award, Briefcase } from 'lucide-react';

interface Application {
  id: string;
  student_id: string;
  job_id: string;
  status: string;
  match_score?: number;
  applied_at: string;
  student_first_name?: string;
  student_last_name?: string;
  student_branch?: string;
  student_year?: number;
  student_cgpa?: number;
  student_career_readiness_score?: number;
  student_skills?: Array<{ skill_name: string; proficiency: string }>;
}

interface SwipeableCandidateProps {
  candidate: Application;
  onShortlist: (candidateId: string) => void;
  onReject: (candidateId: string) => void;
  onSkip?: (candidateId: string) => void;
}

export function SwipeableCandidate({
  candidate,
  onShortlist,
  onReject,
  onSkip
}: SwipeableCandidateProps) {
  const [swipeDirection, setSwipeDirection] = useState<'left' | 'right' | null>(null);
  const [isAnimating, setIsAnimating] = useState(false);

  const handleSwipeRight = () => {
    setSwipeDirection('right');
    setIsAnimating(true);
    setTimeout(() => {
      onShortlist(candidate.id);
      setSwipeDirection(null);
      setIsAnimating(false);
    }, 300);
  };

  const handleSwipeLeft = () => {
    setSwipeDirection('left');
    setIsAnimating(true);
    setTimeout(() => {
      onReject(candidate.id);
      setSwipeDirection(null);
      setIsAnimating(false);
    }, 300);
  };

  const handlers = useSwipeable({
    onSwipedLeft: handleSwipeLeft,
    onSwipedRight: handleSwipeRight,
    trackMouse: true,
    delta: 50,
    preventScrollOnSwipe: true,
  });

  return (
    <div className="relative max-w-md mx-auto">
      <Card
        {...handlers}
        className={`
          relative overflow-hidden transition-all duration-300 cursor-grab active:cursor-grabbing
          ${isAnimating && swipeDirection === 'right' ? 'translate-x-full opacity-0' : ''}
          ${isAnimating && swipeDirection === 'left' ? '-translate-x-full opacity-0' : ''}
          ${!isAnimating ? 'hover:shadow-lg' : ''}
        `}
      >
        {/* Swipe overlays */}
        {swipeDirection === 'right' && (
          <div className="absolute inset-0 bg-green-500/20 flex items-center justify-center z-10">
            <div className="bg-green-500 text-white rounded-full p-4">
              <Check className="h-12 w-12" />
            </div>
          </div>
        )}
        {swipeDirection === 'left' && (
          <div className="absolute inset-0 bg-red-500/20 flex items-center justify-center z-10">
            <div className="bg-red-500 text-white rounded-full p-4">
              <X className="h-12 w-12" />
            </div>
          </div>
        )}

        <CardHeader className="pb-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="h-16 w-16 rounded-full bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white text-2xl font-bold">
                {candidate.student_first_name?.[0]}{candidate.student_last_name?.[0]}
              </div>
              <div>
                <h3 className="text-xl font-bold">
                  {candidate.student_first_name} {candidate.student_last_name}
                </h3>
                <p className="text-sm text-muted-foreground">
                  {candidate.student_branch} • Year {candidate.student_year}
                </p>
              </div>
            </div>
            {candidate.match_score && (
              <Badge variant="default" className="text-lg px-3 py-1">
                {candidate.match_score}%
              </Badge>
            )}
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          {/* Key metrics */}
          <div className="grid grid-cols-3 gap-4">
            {candidate.student_cgpa && (
              <div className="text-center p-3 bg-muted rounded-lg">
                <div className="text-2xl font-bold">{candidate.student_cgpa.toFixed(2)}</div>
                <div className="text-xs text-muted-foreground">CGPA</div>
              </div>
            )}
            {candidate.student_career_readiness_score && (
              <div className="text-center p-3 bg-muted rounded-lg">
                <div className="text-2xl font-bold flex items-center justify-center gap-1">
                  <Award className="h-5 w-5" />
                  {candidate.student_career_readiness_score}
                </div>
                <div className="text-xs text-muted-foreground">CRS</div>
              </div>
            )}
            <div className="text-center p-3 bg-muted rounded-lg">
              <div className="text-2xl font-bold">
                {candidate.student_skills?.length || 0}
              </div>
              <div className="text-xs text-muted-foreground">Skills</div>
            </div>
          </div>

          {/* Skills */}
          {candidate.student_skills && candidate.student_skills.length > 0 && (
            <div>
              <h4 className="font-semibold mb-2 text-sm text-muted-foreground">Top Skills</h4>
              <div className="flex flex-wrap gap-2">
                {candidate.student_skills.slice(0, 5).map((skill, idx) => (
                  <Badge key={idx} variant="secondary">
                    {skill.skill_name}
                  </Badge>
                ))}
              </div>
            </div>
          )}

          {/* Applied date */}
          <div className="text-sm text-muted-foreground flex items-center gap-2">
            <Briefcase className="h-4 w-4" />
            Applied: {new Date(candidate.applied_at).toLocaleDateString()}
          </div>

          {/* Swipe instruction */}
          <div className="text-center py-2 text-sm text-muted-foreground border-t">
            ← Swipe left to reject • Swipe right to shortlist →
          </div>
        </CardContent>
      </Card>

      {/* Action buttons (for non-swipe interaction) */}
      <div className="flex justify-center gap-4 mt-6">
        <Button
          size="lg"
          variant="destructive"
          onClick={handleSwipeLeft}
          className="rounded-full h-16 w-16"
          disabled={isAnimating}
        >
          <ThumbsDown className="h-6 w-6" />
        </Button>
        
        {onSkip && (
          <Button
            size="lg"
            variant="outline"
            onClick={() => onSkip(candidate.id)}
            className="rounded-full h-16 w-16"
            disabled={isAnimating}
          >
            <X className="h-6 w-6" />
          </Button>
        )}
        
        <Button
          size="lg"
          variant="default"
          onClick={handleSwipeRight}
          className="rounded-full h-16 w-16 bg-green-600 hover:bg-green-700"
          disabled={isAnimating}
        >
          <ThumbsUp className="h-6 w-6" />
        </Button>
      </div>
    </div>
  );
}

