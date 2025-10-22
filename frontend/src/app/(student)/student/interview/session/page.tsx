'use client';

import { useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useMutation } from '@tanstack/react-query';
import api from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { useToast } from '@/hooks/use-toast';
import { Send, Loader2, CheckCircle, AlertCircle, X } from 'lucide-react';

interface InterviewQuestion {
  question_id: string | null;
  question_text: string;
  question_number: number;
  difficulty: string;
  category: string | null;
  source: string;
}

interface ResponseEvaluation {
  score: number;
  feedback: string;
  strengths: string[];
  improvements: string[];
  evaluated_at: string;
}

export default function InterviewSessionPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { toast } = useToast();

  // Get configuration from URL
  const interviewType = searchParams.get('type') || 'technical';
  const difficulty = searchParams.get('difficulty') || 'medium';
  const targetRole = searchParams.get('targetRole') || 'Software Engineer';

  // Session state
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<InterviewQuestion | null>(null);
  const [response, setResponse] = useState('');
  const [questionNumber, setQuestionNumber] = useState(1);
  const [totalQuestions, setTotalQuestions] = useState(5);
  const [sessionComplete, setSessionComplete] = useState(false);
  const [evaluations, setEvaluations] = useState<ResponseEvaluation[]>([]);
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);

  // Start session mutation
  const startSessionMutation = useMutation({
    mutationFn: async () => {
      const response = await api.post('/api/interview-bot/start-session', {
        interview_type: interviewType,
        difficulty: difficulty,
        target_role: targetRole,
        question_count: totalQuestions,
      });
      return response.data;
    },
    onSuccess: (data) => {
      setSessionId(data.session_id);
      setCurrentQuestion(data.first_question);
      setQuestionNumber(1);
      setTotalQuestions(data.total_questions);
      toast({
        title: 'Interview Started',
        description: 'Good luck! Take your time to think before answering.',
      });
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to start interview',
        variant: 'destructive',
      });
      router.push('/student/interview');
    },
  });

  // Submit response mutation
  const submitResponseMutation = useMutation({
    mutationFn: async ({ sessionId, responseText }: { sessionId: string; responseText: string }) => {
      const response = await api.post('/api/interview-bot/process-response', {
        session_id: sessionId,
        response_text: responseText,
      });
      return response.data;
    },
    onSuccess: (data) => {
      setIsEvaluating(false);
      setEvaluations([...evaluations, data.evaluation]);
      setShowFeedback(true);

      if (data.session_complete) {
        setSessionComplete(true);
        setTimeout(() => {
          router.push(`/student/interview/feedback/${sessionId}`);
        }, 3000);
      } else {
        setCurrentQuestion(data.next_question);
        setQuestionNumber(data.next_question.question_number);
      }
    },
    onError: (error: any) => {
      setIsEvaluating(false);
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to submit response',
        variant: 'destructive',
      });
    },
  });

  // Start session on mount
  useEffect(() => {
    startSessionMutation.mutate();
  }, []);

  const handleSubmitResponse = () => {
    if (!response.trim() || response.length < 10) {
      toast({
        title: 'Response too short',
        description: 'Please provide a more detailed answer (at least 10 characters)',
        variant: 'destructive',
      });
      return;
    }

    if (!sessionId) return;

    setIsEvaluating(true);
    submitResponseMutation.mutate({ sessionId, responseText: response });
  };

  const handleNextQuestion = () => {
    setResponse('');
    setShowFeedback(false);
  };

  const handleEndInterview = () => {
    if (confirm('Are you sure you want to end this interview? Your progress will be saved.')) {
      router.push('/student/interview');
    }
  };

  const progress = (questionNumber / totalQuestions) * 100;

  const getScoreColor = (score: number) => {
    if (score >= 8) return 'text-green-600 bg-green-100';
    if (score >= 6) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  if (startSessionMutation.isPending) {
    return (
      <div className="container mx-auto py-16 text-center">
        <Loader2 className="w-12 h-12 mx-auto animate-spin text-blue-600 mb-4" />
        <p className="text-lg text-gray-600">Preparing your interview...</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 max-w-4xl space-y-6">
      {/* Progress Header */}
      <Card>
        <CardContent className="pt-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Badge variant="outline" className="capitalize">
                  {interviewType}
                </Badge>
                <Badge className="capitalize">{difficulty}</Badge>
                <span className="text-sm text-gray-600">
                  Question {questionNumber} of {totalQuestions}
                </span>
              </div>
              <Button variant="outline" size="sm" onClick={handleEndInterview}>
                <X className="w-4 h-4 mr-1" />
                End Interview
              </Button>
            </div>
            <Progress value={progress} className="h-2" />
          </div>
        </CardContent>
      </Card>

      {/* Question Section */}
      {currentQuestion && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-semibold text-gray-700">
              Question {currentQuestion.question_number}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <p className="text-xl leading-relaxed">{currentQuestion.question_text}</p>
              <div className="flex gap-2">
                {currentQuestion.category && (
                  <Badge variant="secondary" className="capitalize">
                    {currentQuestion.category}
                  </Badge>
                )}
                <Badge variant="outline" className="text-xs">
                  {currentQuestion.source === 'question_bank' ? 'Curated Question' : 'AI Generated'}
                </Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Response Section */}
      {!showFeedback && (
        <Card>
          <CardHeader>
            <CardTitle>Your Answer</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Textarea
              placeholder="Type your answer here... Take your time to think and provide a detailed response."
              value={response}
              onChange={(e) => setResponse(e.target.value)}
              className="min-h-[200px] text-base"
              disabled={isEvaluating}
            />
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">{response.length} characters</span>
              <Button
                onClick={handleSubmitResponse}
                disabled={isEvaluating || !response.trim()}
                size="lg"
                className="gap-2"
              >
                {isEvaluating ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    AI is evaluating...
                  </>
                ) : (
                  <>
                    <Send className="w-4 h-4" />
                    Submit Answer
                  </>
                )}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Feedback Section */}
      {showFeedback && evaluations.length > 0 && (
        <Card className="border-blue-200 bg-blue-50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-blue-900">
              <CheckCircle className="w-5 h-5" />
              Response Evaluation
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {evaluations.slice(-1).map((evaluation, idx) => (
              <div key={idx} className="space-y-4">
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium text-blue-900">Score:</span>
                  <Badge className={`text-lg font-bold px-3 py-1 ${getScoreColor(evaluation.score)}`}>
                    {evaluation.score.toFixed(1)} / 10
                  </Badge>
                </div>

                <div>
                  <h4 className="font-medium text-blue-900 mb-2">Feedback:</h4>
                  <p className="text-blue-800">{evaluation.feedback}</p>
                </div>

                <div>
                  <h4 className="font-medium text-blue-900 mb-2 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4" />
                    Strengths:
                  </h4>
                  <ul className="list-disc list-inside space-y-1 text-blue-800">
                    {evaluation.strengths.map((strength, i) => (
                      <li key={i}>{strength}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h4 className="font-medium text-blue-900 mb-2 flex items-center gap-2">
                    <AlertCircle className="w-4 h-4" />
                    Areas for Improvement:
                  </h4>
                  <ul className="list-disc list-inside space-y-1 text-blue-800">
                    {evaluation.improvements.map((improvement, i) => (
                      <li key={i}>{improvement}</li>
                    ))}
                  </ul>
                </div>
              </div>
            ))}

            {!sessionComplete && (
              <Button onClick={handleNextQuestion} className="w-full" size="lg">
                Next Question
              </Button>
            )}

            {sessionComplete && (
              <div className="text-center py-4">
                <h3 className="text-xl font-semibold text-blue-900 mb-2">
                  Interview Complete! 🎉
                </h3>
                <p className="text-blue-800 mb-4">
                  Redirecting to comprehensive feedback...
                </p>
                <Loader2 className="w-8 h-8 mx-auto animate-spin text-blue-600" />
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Tips Sidebar */}
      {!showFeedback && (
        <Card className="bg-gray-50">
          <CardHeader>
            <CardTitle className="text-sm">Interview Tips</CardTitle>
          </CardHeader>
          <CardContent className="text-sm text-gray-700 space-y-2">
            <p>• Take your time to think before answering</p>
            <p>• Use the STAR method for behavioral questions</p>
            <p>• Be specific and provide examples from your experience</p>
            <p>• Aim for 100-300 words per answer</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

