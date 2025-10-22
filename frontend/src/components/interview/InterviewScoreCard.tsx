import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, TrendingDown, Minus, Award } from 'lucide-react';

interface InterviewScoreData {
  overall_score?: number;
  technical_score?: number;
  communication_score?: number;
  confidence_score?: number;
  total_sessions?: number;
  avg_score?: number;
  score_trend?: string;
}

interface InterviewScoreCardProps {
  scoreData: InterviewScoreData | null;
  isLoading: boolean;
}

export default function InterviewScoreCard({ scoreData, isLoading }: InterviewScoreCardProps) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Interview Performance</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="h-20 bg-gray-200 rounded animate-pulse" />
            <div className="h-4 bg-gray-200 rounded animate-pulse w-3/4" />
            <div className="h-4 bg-gray-200 rounded animate-pulse w-1/2" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!scoreData || !scoreData.total_sessions || scoreData.total_sessions === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Interview Performance</CardTitle>
        </CardHeader>
        <CardContent className="text-center py-8">
          <Award className="w-12 h-12 mx-auto text-gray-400 mb-3" />
          <p className="text-gray-600 mb-2">No interview sessions yet</p>
          <p className="text-sm text-gray-500">Start practicing to track your progress</p>
        </CardContent>
      </Card>
    );
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getTrendIcon = () => {
    if (scoreData.score_trend === 'improving') {
      return <TrendingUp className="w-5 h-5 text-green-600" />;
    }
    if (scoreData.score_trend === 'declining') {
      return <TrendingDown className="w-5 h-5 text-red-600" />;
    }
    return <Minus className="w-5 h-5 text-gray-600" />;
  };

  const getTrendText = () => {
    if (scoreData.score_trend === 'improving') {
      return { text: 'Improving', color: 'bg-green-100 text-green-800' };
    }
    if (scoreData.score_trend === 'declining') {
      return { text: 'Needs Focus', color: 'bg-red-100 text-red-800' };
    }
    return { text: 'Stable', color: 'bg-gray-100 text-gray-800' };
  };

  const avgScore = scoreData.avg_score || 0;
  const trendInfo = getTrendText();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Interview Performance</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Overall Score Display */}
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-600 mb-1">Average Score</p>
            <div className={`text-4xl font-bold ${getScoreColor(avgScore)}`}>
              {avgScore.toFixed(0)}
              <span className="text-xl text-gray-600">/100</span>
            </div>
          </div>
          <div className="text-right">
            <div className="flex items-center gap-2 mb-1">
              {getTrendIcon()}
              <Badge className={trendInfo.color}>{trendInfo.text}</Badge>
            </div>
            <p className="text-sm text-gray-600">{scoreData.total_sessions} sessions</p>
          </div>
        </div>

        {/* Component Scores (if available) */}
        {(scoreData.technical_score !== undefined ||
          scoreData.communication_score !== undefined ||
          scoreData.confidence_score !== undefined) && (
          <div className="space-y-3 pt-4 border-t">
            <p className="text-sm font-medium text-gray-700">Component Scores</p>

            {scoreData.technical_score !== undefined && (
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">Technical</span>
                  <span className="font-medium">{(scoreData.technical_score * 10).toFixed(0)}%</span>
                </div>
                <Progress value={scoreData.technical_score * 10} className="h-2" />
              </div>
            )}

            {scoreData.communication_score !== undefined && (
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">Communication</span>
                  <span className="font-medium">
                    {(scoreData.communication_score * 10).toFixed(0)}%
                  </span>
                </div>
                <Progress value={scoreData.communication_score * 10} className="h-2" />
              </div>
            )}

            {scoreData.confidence_score !== undefined && (
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">Confidence</span>
                  <span className="font-medium">{(scoreData.confidence_score * 10).toFixed(0)}%</span>
                </div>
                <Progress value={scoreData.confidence_score * 10} className="h-2" />
              </div>
            )}
          </div>
        )}

        {/* Trend Visualization */}
        {scoreData.score_trend && (
          <div className="pt-4 border-t">
            <div className="flex items-center gap-2 text-sm">
              {scoreData.score_trend === 'improving' && (
                <p className="text-green-700">
                  📈 Great progress! Your scores are improving over time.
                </p>
              )}
              {scoreData.score_trend === 'stable' && (
                <p className="text-gray-700">
                  ➡️ Consistent performance across sessions.
                </p>
              )}
              {scoreData.score_trend === 'declining' && (
                <p className="text-orange-700">
                  📉 Consider reviewing feedback and practicing more.
                </p>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

