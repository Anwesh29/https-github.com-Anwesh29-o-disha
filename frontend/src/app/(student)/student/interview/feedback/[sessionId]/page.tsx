'use client';

import { useParams, useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import api from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { TrendingUp, CheckCircle, AlertCircle, Download, RefreshCw, Loader2 } from 'lucide-react';

interface SessionFeedback {
  overall_score: number;
  technical_score: number | null;
  communication_score: number | null;
  confidence_score: number | null;
  questions_asked: number;
  questions_answered: number;
  summary: string;
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  improvement_areas: string[];
}

interface FeedbackData {
  session_id: string;
  interview_type: string;
  difficulty: string;
  duration_minutes: number;
  feedback: SessionFeedback;
  transcript_available: boolean;
  completed_at: string;
}

export default function FeedbackPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = params.sessionId as string;

  const { data: feedbackData, isLoading, error } = useQuery<FeedbackData>({
    queryKey: ['interview-feedback', sessionId],
    queryFn: async () => {
      const response = await api.get(`/api/interview-bot/session/${sessionId}/feedback`);
      return response.data;
    },
  });

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600';
    if (score >= 75) return 'text-blue-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getGrade = (score: number) => {
    if (score >= 90) return { grade: 'Excellent', color: 'bg-green-100 text-green-800' };
    if (score >= 75) return { grade: 'Good', color: 'bg-blue-100 text-blue-800' };
    if (score >= 60) return { grade: 'Fair', color: 'bg-yellow-100 text-yellow-800' };
    return { grade: 'Needs Practice', color: 'bg-red-100 text-red-800' };
  };

  if (isLoading) {
    return (
      <div className="container mx-auto py-16 text-center">
        <Loader2 className="w-12 h-12 mx-auto animate-spin text-blue-600 mb-4" />
        <p className="text-lg text-gray-600">Loading your feedback...</p>
      </div>
    );
  }

  if (error || !feedbackData) {
    return (
      <div className="container mx-auto py-16 text-center">
        <AlertCircle className="w-12 h-12 mx-auto text-red-600 mb-4" />
        <h2 className="text-2xl font-semibold mb-2">Error Loading Feedback</h2>
        <p className="text-gray-600 mb-4">Unable to load interview feedback</p>
        <Button onClick={() => router.push('/student/interview')}>Back to Interviews</Button>
      </div>
    );
  }

  const { feedback } = feedbackData;
  const gradeInfo = getGrade(feedback.overall_score);

  return (
    <div className="container mx-auto py-8 max-w-5xl space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Interview Feedback</h1>
          <p className="text-gray-600 mt-1">
            Completed on {new Date(feedbackData.completed_at).toLocaleDateString()} •{' '}
            {feedbackData.duration_minutes} minutes
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => router.push('/student/interview')}>
            <RefreshCw className="w-4 h-4 mr-2" />
            Practice Again
          </Button>
        </div>
      </div>

      {/* Session Metadata */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex items-center gap-4">
            <Badge variant="outline" className="capitalize text-base px-3 py-1">
              {feedbackData.interview_type}
            </Badge>
            <Badge className="capitalize text-base px-3 py-1">{feedbackData.difficulty}</Badge>
            <span className="text-gray-600">
              {feedback.questions_answered} / {feedback.questions_asked} questions answered
            </span>
          </div>
        </CardContent>
      </Card>

      {/* Overall Score */}
      <Card className="border-2 border-blue-200">
        <CardHeader>
          <CardTitle>Overall Performance</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between mb-6">
            <div>
              <div className={`text-6xl font-bold ${getScoreColor(feedback.overall_score)}`}>
                {feedback.overall_score}
                <span className="text-3xl text-gray-600">/100</span>
              </div>
              <Badge className={`mt-2 ${gradeInfo.color}`}>{gradeInfo.grade}</Badge>
            </div>
            <div className="w-48 h-48">
              {/* Circular progress visualization */}
              <div className="relative w-full h-full">
                <svg className="w-full h-full transform -rotate-90">
                  <circle
                    cx="96"
                    cy="96"
                    r="80"
                    fill="none"
                    stroke="#e5e7eb"
                    strokeWidth="12"
                  />
                  <circle
                    cx="96"
                    cy="96"
                    r="80"
                    fill="none"
                    stroke={feedback.overall_score >= 75 ? '#10b981' : feedback.overall_score >= 60 ? '#f59e0b' : '#ef4444'}
                    strokeWidth="12"
                    strokeDasharray={`${(feedback.overall_score / 100) * 502} 502`}
                    strokeLinecap="round"
                  />
                </svg>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Component Scores */}
      {(feedback.technical_score || feedback.communication_score || feedback.confidence_score) && (
        <Card>
          <CardHeader>
            <CardTitle>Score Breakdown</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {feedback.technical_score !== null && (
              <div>
                <div className="flex justify-between mb-2">
                  <span className="font-medium">Technical Knowledge</span>
                  <span className="font-semibold">{(feedback.technical_score * 10).toFixed(0)}%</span>
                </div>
                <Progress value={feedback.technical_score * 10} className="h-3" />
              </div>
            )}
            {feedback.communication_score !== null && (
              <div>
                <div className="flex justify-between mb-2">
                  <span className="font-medium">Communication Clarity</span>
                  <span className="font-semibold">
                    {(feedback.communication_score * 10).toFixed(0)}%
                  </span>
                </div>
                <Progress value={feedback.communication_score * 10} className="h-3" />
              </div>
            )}
            {feedback.confidence_score !== null && (
              <div>
                <div className="flex justify-between mb-2">
                  <span className="font-medium">Confidence & Clarity</span>
                  <span className="font-semibold">{(feedback.confidence_score * 10).toFixed(0)}%</span>
                </div>
                <Progress value={feedback.confidence_score * 10} className="h-3" />
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Performance Summary */}
      <Card>
        <CardHeader>
          <CardTitle>Performance Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-700 leading-relaxed">{feedback.summary}</p>
        </CardContent>
      </Card>

      {/* Strengths and Weaknesses */}
      <div className="grid md:grid-cols-2 gap-6">
        <Card className="border-green-200 bg-green-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-green-900">
              <CheckCircle className="w-5 h-5" />
              Strengths
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {feedback.strengths.map((strength, index) => (
                <li key={index} className="flex items-start gap-2 text-green-800">
                  <CheckCircle className="w-4 h-4 mt-1 flex-shrink-0" />
                  <span>{strength}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>

        <Card className="border-orange-200 bg-orange-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-orange-900">
              <AlertCircle className="w-5 h-5" />
              Areas for Improvement
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {feedback.weaknesses.map((weakness, index) => (
                <li key={index} className="flex items-start gap-2 text-orange-800">
                  <AlertCircle className="w-4 h-4 mt-1 flex-shrink-0" />
                  <span>{weakness}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      {/* Recommendations */}
      <Card className="border-blue-200 bg-blue-50">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-blue-900">
            <TrendingUp className="w-5 h-5" />
            Recommendations for Next Practice
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2">
            {feedback.recommendations.map((recommendation, index) => (
              <li key={index} className="flex items-start gap-2 text-blue-800">
                <span className="font-bold mt-1">•</span>
                <span>{recommendation}</span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>

      {/* Action Buttons */}
      <div className="flex justify-center gap-4 pt-4">
        <Button size="lg" onClick={() => router.push('/student/interview')} className="gap-2">
          <RefreshCw className="w-4 h-4" />
          Practice Again
        </Button>
        <Button variant="outline" size="lg" onClick={() => router.push('/student/dashboard')}>
          Back to Dashboard
        </Button>
      </div>
    </div>
  );
}

