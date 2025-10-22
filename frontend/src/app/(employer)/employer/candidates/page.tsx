"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useToast } from "@/hooks/use-toast";
import { MatchScoreBadge } from "@/components/matching/MatchScoreBadge";
import SemanticSearchBar from "@/components/search/SemanticSearchBar";
import {
  User,
  GraduationCap,
  TrendingUp,
  FileText,
  Mail,
  Briefcase,
  Target,
  Award,
  Clock,
  ArrowUpDown,
  Sparkles,
} from "lucide-react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

interface SemanticSearchResult {
  id: string;
  semantic_similarity: number;
  match_score?: number;
  result_type: string;
  rank: number;
  metadata: {
    name: string;
    branch: string;
    year: number;
    cgpa?: number;
    crs?: number;
    college?: string;
    top_skills: Array<{
      skill_name: string;
      proficiency: number;
    }>;
  };
  explanation: string;
}

interface SearchFilters {
  branch?: string;
  year?: number;
  min_crs?: number;
}

const EXAMPLE_QUERIES = [
  "Students with machine learning and Python experience",
  "React developers who have built e-commerce projects",
  "Final year CSE students with high CRS scores",
  "Students interested in data science with relevant certifications",
  "Full stack developers with good problem-solving skills",
];

const BRANCHES = [
  "Computer Science and Engineering",
  "Electronics and Communication Engineering",
  "Electrical Engineering",
  "Mechanical Engineering",
  "Civil Engineering",
  "Information Technology",
];

export default function CandidatesSearchPage() {
  const router = useRouter();
  const { toast } = useToast();

  const [searchResults, setSearchResults] = useState<SemanticSearchResult[]>([]);
  const [currentQuery, setCurrentQuery] = useState("");
  const [filters, setFilters] = useState<SearchFilters>({});
  const [includeMatchScores, setIncludeMatchScores] = useState(true);
  const [sortBy, setSortBy] = useState<"semantic" | "match">("semantic");
  const [showFilters, setShowFilters] = useState(false);
  const [processingTime, setProcessingTime] = useState<number | null>(null);

  // Search mutation
  const searchMutation = useMutation({
    mutationFn: async (query: string) => {
      const response = await api.post("/api/search/semantic", {
        query_text: query,
        search_type: "students",
        filters: Object.keys(filters).length > 0 ? filters : null,
        top_k: 20,
        include_match_scores: includeMatchScores,
      });
      return response.data;
    },
    onSuccess: (data) => {
      setSearchResults(data.results);
      setProcessingTime(data.processing_time_ms);
      setCurrentQuery(data.query_text);
      toast({
        title: "Search Complete",
        description: `Found ${data.total_results} candidates matching your query`,
      });
    },
    onError: (error) => {
      const errorMessage = handleApiError(error);
      toast({
        title: "Search Failed",
        description: errorMessage,
        variant: "destructive",
      });
    },
  });

  const handleSearch = (query: string) => {
    searchMutation.mutate(query);
  };

  const sortedResults = [...searchResults].sort((a, b) => {
    if (sortBy === "semantic") {
      return b.semantic_similarity - a.semantic_similarity;
    } else {
      return (b.match_score || 0) - (a.match_score || 0);
    }
  });

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <Sparkles className="h-6 w-6 text-primary" />
          <h1 className="text-3xl font-bold">Find Candidates with AI Search</h1>
        </div>
        <p className="text-muted-foreground">
          Use natural language to discover students matching your requirements
        </p>
      </div>

      {/* Search Section */}
      <Card>
        <CardHeader>
          <CardTitle>Semantic Search</CardTitle>
          <CardDescription>
            Describe what you're looking for in natural language - AI will understand context and find the best matches
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <SemanticSearchBar
            onSearch={handleSearch}
            placeholder="e.g., Find students who know React and have built e-commerce projects"
            exampleQueries={EXAMPLE_QUERIES}
            isLoading={searchMutation.isPending}
          />

          {/* Filters Toggle */}
          <div className="flex items-center justify-between">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowFilters(!showFilters)}
            >
              {showFilters ? "Hide" : "Show"} Advanced Filters
            </Button>

            <div className="flex items-center gap-4">
              <label className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={includeMatchScores}
                  onChange={(e) => setIncludeMatchScores(e.target.checked)}
                  className="rounded border-gray-300"
                />
                Include full match scores (slower but more comprehensive)
              </label>
            </div>
          </div>

          {/* Advanced Filters */}
          {showFilters && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-4 bg-muted/50 rounded-lg">
              <div className="space-y-2">
                <label className="text-sm font-medium">Branch</label>
                <Select
                  value={filters.branch || ""}
                  onValueChange={(value) =>
                    setFilters({ ...filters, branch: value || undefined })
                  }
                >
                  <SelectTrigger>
                    <SelectValue placeholder="All branches" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All branches</SelectItem>
                    {BRANCHES.map((branch) => (
                      <SelectItem key={branch} value={branch}>
                        {branch}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Year</label>
                <Select
                  value={filters.year?.toString() || ""}
                  onValueChange={(value) =>
                    setFilters({ ...filters, year: value ? parseInt(value) : undefined })
                  }
                >
                  <SelectTrigger>
                    <SelectValue placeholder="All years" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All years</SelectItem>
                    <SelectItem value="3">3rd Year</SelectItem>
                    <SelectItem value="4">4th Year</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Minimum CRS</label>
                <input
                  type="number"
                  value={filters.min_crs || ""}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      min_crs: e.target.value ? parseInt(e.target.value) : undefined,
                    })
                  }
                  placeholder="e.g., 70"
                  className="w-full px-3 py-2 border rounded-md"
                  min="0"
                  max="100"
                />
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Results Section */}
      {currentQuery && (
        <div className="space-y-4">
          {/* Results Header */}
          <div className="flex items-center justify-between">
            <div className="space-y-1">
              <h2 className="text-xl font-semibold">
                Found {searchResults.length} candidates
              </h2>
              {processingTime && (
                <p className="text-sm text-muted-foreground">
                  Search completed in {processingTime}ms
                </p>
              )}
            </div>

            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Sort by:</span>
              <Select value={sortBy} onValueChange={(value: "semantic" | "match") => setSortBy(value)}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="semantic">Semantic Match</SelectItem>
                  {includeMatchScores && (
                    <SelectItem value="match">Full Match Score</SelectItem>
                  )}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* Candidate Cards */}
          <div className="grid grid-cols-1 gap-4">
            {sortedResults.map((result) => (
              <Card key={result.id} className="hover:shadow-lg transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-start justify-between gap-4">
                    {/* Left: Student Info */}
                    <div className="flex-1 space-y-4">
                      {/* Name and Rank */}
                      <div className="flex items-start justify-between">
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="text-xl font-semibold">{result.metadata.name}</h3>
                            <Badge variant="outline">Rank #{result.rank}</Badge>
                          </div>
                          <div className="flex items-center gap-4 mt-2 text-sm text-muted-foreground">
                            <div className="flex items-center gap-1">
                              <GraduationCap className="h-4 w-4" />
                              {result.metadata.branch}
                            </div>
                            <div className="flex items-center gap-1">
                              <Award className="h-4 w-4" />
                              Year {result.metadata.year}
                            </div>
                            {result.metadata.college && (
                              <div className="flex items-center gap-1">
                                <Briefcase className="h-4 w-4" />
                                {result.metadata.college}
                              </div>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Scores */}
                      <div className="flex items-center gap-4">
                        <div className="space-y-1">
                          <p className="text-xs text-muted-foreground">Semantic Match</p>
                          <Badge variant="secondary" className="text-base">
                            {(result.semantic_similarity * 100).toFixed(1)}%
                          </Badge>
                        </div>
                        {result.match_score !== null && result.match_score !== undefined && (
                          <div className="space-y-1">
                            <p className="text-xs text-muted-foreground">Hybrid Score</p>
                            <MatchScoreBadge score={result.match_score} />
                          </div>
                        )}
                        {result.metadata.crs && (
                          <div className="space-y-1">
                            <p className="text-xs text-muted-foreground">Career Readiness</p>
                            <Badge variant="outline" className="text-base">
                              CRS: {result.metadata.crs}
                            </Badge>
                          </div>
                        )}
                        {result.metadata.cgpa && (
                          <div className="space-y-1">
                            <p className="text-xs text-muted-foreground">CGPA</p>
                            <Badge variant="outline" className="text-base">
                              {result.metadata.cgpa.toFixed(2)}
                            </Badge>
                          </div>
                        )}
                      </div>

                      {/* Top Skills */}
                      {result.metadata.top_skills && result.metadata.top_skills.length > 0 && (
                        <div className="space-y-2">
                          <p className="text-sm font-medium">Top Skills</p>
                          <div className="flex flex-wrap gap-2">
                            {result.metadata.top_skills.map((skill, idx) => (
                              <Badge key={idx} variant="secondary">
                                {skill.skill_name} ({skill.proficiency}/5)
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Match Explanation */}
                      <div className="text-sm text-muted-foreground">
                        <span className="font-medium">Why matched: </span>
                        {result.explanation}
                      </div>
                    </div>

                    {/* Right: Actions */}
                    <div className="flex flex-col gap-2">
                      <Button
                        onClick={() => router.push(`/employer/students/${result.id}`)}
                        size="sm"
                      >
                        View Profile
                      </Button>
                      <Button variant="outline" size="sm">
                        Invite to Apply
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Empty State */}
          {searchResults.length === 0 && !searchMutation.isPending && (
            <Card>
              <CardContent className="p-12 text-center">
                <p className="text-muted-foreground">
                  No candidates found matching your query. Try different keywords or adjust your filters.
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* Tips Section */}
      {!currentQuery && (
        <Card className="bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950 dark:to-indigo-950">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Target className="h-5 w-5" />
              Search Tips
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1">
                <p className="font-medium text-sm">✓ Be specific about skills and experience</p>
                <p className="text-sm text-muted-foreground">
                  Example: "Students with React and Node.js who built RESTful APIs"
                </p>
              </div>
              <div className="space-y-1">
                <p className="font-medium text-sm">✓ Mention project types or domains</p>
                <p className="text-sm text-muted-foreground">
                  Example: "Data scientists who worked on recommendation systems"
                </p>
              </div>
              <div className="space-y-1">
                <p className="font-medium text-sm">✓ Use natural language, not just keywords</p>
                <p className="text-sm text-muted-foreground">
                  AI understands context and relationships between concepts
                </p>
              </div>
              <div className="space-y-1">
                <p className="font-medium text-sm">✓ Combine skills with attributes</p>
                <p className="text-sm text-muted-foreground">
                  Example: "Final year students with good CGPA and machine learning skills"
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

