'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import api from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Play, History, TrendingUp, Award, Clock } from 'lucide-react';

interface InterviewHistoryItem {
  session_id: string;
  interview_type: string;
  difficulty: string;
  overall_score: number;
  questions_asked: number;
  duration_minutes: number;
  completed_at: string;
}

interface InterviewHistoryData {
  sessions: InterviewHistoryItem[];
  total_sessions: number;
  avg_score: number;
  score_trend: string;
}

export default function InterviewPracticePage() {
  const router = useRouter();
  const [interviewType, setInterviewType] = useState('technical');
  const [difficulty, setDifficulty] = useState('medium');
  const [targetRole, setTargetRole] = useState('');

  // Fetch interview history
  const { data: historyData, isLoading } = useQuery<InterviewHistoryData>({
    queryKey: ['interview-history'],
    queryFn: async () => {
      const response = await api.get('/api/interview-bot/sessions/history');
      return response.data;
    },
  });

  const handleStartInterview = () => {
    // Navigate to session page with configuration
    const params = new URLSearchParams({
      type: interviewType,
      difficulty: difficulty,
      targetRole: targetRole || 'Software Engineer',
    });
    router.push(`/student/interview/session?${params.toString()}`);
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getTrendIcon = (trend: string) => {
    if (trend === 'improving') return <TrendingUp className="w-4 h-4 text-green-600" />;
    if (trend === 'declining') return <TrendingUp className="w-4 h-4 text-red-600 rotate-180" />;
    return <span className="w-4 h-4 text-gray-600">→</span>;
  };

  return (
    <div className="container mx-auto py-8 space-y-8">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold">Mock Interview Practice</h1>
        <p className="text-gray-600 mt-2">
          Practice interviews with AI-powered feedback to improve your skills
        </p>
      </div>

      {/* Configuration Section */}
      <Card>
        <CardHeader>
          <CardTitle>Start New Interview</CardTitle>
          <CardDescription>
            Configure your interview session and start practicing
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Interview Type</Label>
              <Select value={interviewType} onValueChange={setInterviewType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="technical">Technical</SelectItem>
                  <SelectItem value="hr">HR</SelectItem>
                  <SelectItem value="behavioral">Behavioral</SelectItem>
                  <SelectItem value="mixed">Mixed</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Difficulty Level</Label>
              <Select value={difficulty} onValueChange={setDifficulty}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="easy">Easy</SelectItem>
                  <SelectItem value="medium">Medium</SelectItem>
                  <SelectItem value="hard">Hard</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="space-y-2">
            <Label>Target Role (Optional)</Label>
            <Input
              placeholder="e.g., Full Stack Developer"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
            />
          </div>

          <div className="flex items-center justify-between pt-4 border-t">
            <div className="flex items-center gap-2 text-sm text-gray-600">
              <Clock className="w-4 h-4" />
              <span>Estimated duration: ~15-20 minutes for 5 questions</span>
            </div>
            <Button onClick={handleStartInterview} size="lg" className="gap-2">
              <Play className="w-4 h-4" />
              Start Interview
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Performance Overview */}
      {historyData && historyData.total_sessions > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                Total Sessions
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">{historyData.total_sessions}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                Average Score
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className={`text-3xl font-bold ${getScoreColor(historyData.avg_score)}`}>
                {historyData.avg_score.toFixed(1)}%
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                Score Trend
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                {getTrendIcon(historyData.score_trend)}
                <span className="text-xl font-semibold capitalize">
                  {historyData.score_trend}
                </span>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Interview History */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <History className="w-5 h-5" />
            Past Sessions
          </CardTitle>
          <CardDescription>Your recent interview practice sessions</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-8 text-gray-500">Loading history...</div>
          ) : !historyData || historyData.sessions.length === 0 ? (
            <div className="text-center py-8">
              <Award className="w-12 h-12 mx-auto text-gray-400 mb-3" />
              <p className="text-gray-600">No practice sessions yet. Start your first interview!</p>
            </div>
          ) : (
            <div className="space-y-3">
              {historyData.sessions.slice(0, 10).map((session) => (
                <div
                  key={session.session_id}
                  className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 transition"
                >
                  <div className="flex items-center gap-4">
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <Badge variant="outline" className="capitalize">
                          {session.interview_type}
                        </Badge>
                        <Badge
                          variant={
                            session.difficulty === 'hard'
                              ? 'destructive'
                              : session.difficulty === 'medium'
                              ? 'default'
                              : 'secondary'
                          }
                          className="capitalize"
                        >
                          {session.difficulty}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600">
                        {session.questions_asked} questions • {session.duration_minutes} min •{' '}
                        {new Date(session.completed_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className={`text-2xl font-bold ${getScoreColor(session.overall_score)}`}>
                      {session.overall_score}%
                    </div>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => router.push(`/student/interview/feedback/${session.session_id}`)}
                    >
                      View Feedback
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Tips Section */}
      <Card className="bg-blue-50 border-blue-200">
        <CardHeader>
          <CardTitle className="text-blue-900">Interview Preparation Tips</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-blue-800">
          <p>• Practice regularly for best results - consistency is key</p>
          <p>• Start with easy difficulty and progress to hard as you improve</p>
          <p>• Take time to think before answering - quality over speed</p>
          <p>• Use the STAR method for behavioral questions (Situation, Task, Action, Result)</p>
          <p>• Review feedback carefully after each session to identify areas for improvement</p>
        </CardContent>
      </Card>
    </div>
  );
}

