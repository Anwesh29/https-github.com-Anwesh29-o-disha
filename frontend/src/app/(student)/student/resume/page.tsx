"use client";

import { useState, useRef } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import { 
  Upload, 
  FileText, 
  Download, 
  AlertCircle, 
  Trash2, 
  Plus,
  SparklesIcon,
  TrendingUp,
  RefreshCw,
} from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ResumeVersionCard } from "@/components/resume/ResumeVersionCard";
import { ResumeBuilderDialog } from "@/components/resume/ResumeBuilderDialog";
import { ABTestingChart } from "@/components/resume/ABTestingChart";
import { ResumeAnalysisCard } from "@/components/resume/ResumeAnalysisCard";

interface ResumeVersion {
  id: string;
  version_name: string;
  version_type: string;
  resume_url: string;
  resume_filename: string;
  file_format: string;
  is_primary: boolean;
  ats_score: number | null;
  quality_score: number | null;
  applications_count: number;
  response_count: number;
  interview_count: number;
  success_rate: number | null;
  created_at: string;
  updated_at: string;
}

interface ResumeUploadResponse {
  resume_url: string;
  resume_filename: string;
  extracted_skills: Array<{
    skill_name: string;
    category: string;
    source: string;
  }>;
  message: string;
}

interface ResumeAnalysis {
  version_id: string;
  ats_analysis: {
    overall_score: number;
    breakdown: {
      format_score: number;
      keyword_score: number;
      structure_score: number;
      readability_score: number;
    };
    recommendations: string[];
    keyword_analysis: {
      found_keywords: string[];
      missing_keywords: string[];
      keyword_density: number;
    };
    format_issues: string[];
  };
  quality_analysis: {
    overall_score: number;
    breakdown: {
      content_quality: number;
      action_verbs: number;
      quantification: number;
      formatting_consistency: number;
    };
    improvement_suggestions: string[];
    common_mistakes: string[];
  };
  parsed_data: any;
  improvement_priority: string[];
}

interface ABTestingData {
  total_versions: number;
  total_applications: number;
  overall_response_rate: number;
  overall_interview_rate: number;
  best_performing_version: string | null;
  versions: Array<{
    version_id: string;
    version_name: string;
    version_type: string;
    applications_count: number;
    response_count: number;
    interview_count: number;
    success_rate: number;
    ats_score: number | null;
    quality_score: number | null;
    is_primary: boolean;
  }>;
  insights: string[];
}

export default function ResumePage() {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [builderOpen, setBuilderOpen] = useState(false);
  const [selectedVersionForAnalysis, setSelectedVersionForAnalysis] = useState<string | null>(null);

  // Fetch all resume versions
  const { data: versions, isLoading: versionsLoading } = useQuery({
    queryKey: ["resume-versions"],
    queryFn: async () => {
      const response = await api.get<ResumeVersion[]>("/api/students/me/resume/versions");
      return response.data;
    },
  });

  // Fetch A/B testing data
  const { data: abTestingData } = useQuery({
    queryKey: ["resume-ab-testing"],
    queryFn: async () => {
      const response = await api.get<ABTestingData>("/api/students/me/resume/ab-testing");
      return response.data;
    },
    enabled: (versions?.length || 0) > 0,
  });

  // Fetch analysis for selected version
  const { data: analysisData, isLoading: analysisLoading } = useQuery({
    queryKey: ["resume-analysis", selectedVersionForAnalysis],
    queryFn: async () => {
      if (!selectedVersionForAnalysis) return null;
      const response = await api.post<ResumeAnalysis>(
        `/api/students/me/resume/analyze`,
        { version_id: selectedVersionForAnalysis }
      );
      return response.data;
    },
    enabled: !!selectedVersionForAnalysis,
  });

  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData();
      formData.append("file", file);
      const response = await api.post<ResumeUploadResponse>(
        "/api/students/me/resume",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );
      return response.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["resume-versions"] });
      queryClient.invalidateQueries({ queryKey: ["resume-ab-testing"] });
      toast({
        title: "Success",
        description: data.message,
      });
      setSelectedFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  // Set primary mutation
  const setPrimaryMutation = useMutation({
    mutationFn: async (versionId: string) => {
      const response = await api.put<ResumeVersion>(
        `/api/students/me/resume/versions/${versionId}/primary`
      );
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resume-versions"] });
      toast({
        title: "Success",
        description: "Primary resume updated",
      });
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  // Delete version mutation
  const deleteVersionMutation = useMutation({
    mutationFn: async (versionId: string) => {
      await api.delete(`/api/students/me/resume/versions/${versionId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resume-versions"] });
      queryClient.invalidateQueries({ queryKey: ["resume-ab-testing"] });
      toast({
        title: "Success",
        description: "Resume version deleted",
      });
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const allowedTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ];
    if (!allowedTypes.includes(file.type)) {
      toast({
        title: "Invalid file type",
        description: "Please upload a PDF or DOCX file",
        variant: "destructive",
      });
      return;
    }

    // Validate file size (5MB)
    if (file.size > 5 * 1024 * 1024) {
      toast({
        title: "File too large",
        description: "Please upload a file smaller than 5MB",
        variant: "destructive",
      });
      return;
    }

    setSelectedFile(file);
  };

  const handleUpload = () => {
    if (selectedFile) {
      uploadMutation.mutate(selectedFile);
    }
  };

  const handleDownload = async (resumeUrl: string) => {
    window.open(resumeUrl, "_blank");
  };

  const handleAnalyze = (versionId: string) => {
    setSelectedVersionForAnalysis(versionId);
  };

  if (versionsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  const primaryVersion = versions?.find(v => v.is_primary);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Resume Intelligence Suite</h1>
          <p className="text-muted-foreground">
            Manage versions, get AI-powered insights, and track performance
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => setBuilderOpen(true)} className="gap-2">
            <SparklesIcon className="h-4 w-4" />
            AI Resume Builder
          </Button>
        </div>
      </div>

      <Tabs defaultValue="versions" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="versions">
            <FileText className="mr-2 h-4 w-4" />
            My Versions ({versions?.length || 0})
          </TabsTrigger>
          <TabsTrigger value="upload">
            <Upload className="mr-2 h-4 w-4" />
            Upload Resume
          </TabsTrigger>
          <TabsTrigger value="analytics">
            <TrendingUp className="mr-2 h-4 w-4" />
            A/B Testing
          </TabsTrigger>
        </TabsList>

        {/* My Versions Tab */}
        <TabsContent value="versions" className="space-y-4">
          {versions && versions.length > 0 ? (
            <>
              {/* Primary Version Highlight */}
              {primaryVersion && (
                <Card className="border-primary bg-primary/5">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="h-5 w-5 text-primary" />
                      Primary Resume
                    </CardTitle>
                    <CardDescription>
                      This resume is used for all new job applications
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <ResumeVersionCard
                      version={primaryVersion}
                      onSetPrimary={() => {}}
                      onDownload={() => handleDownload(primaryVersion.resume_url)}
                      onAnalyze={() => handleAnalyze(primaryVersion.id)}
                      onDelete={() => deleteVersionMutation.mutate(primaryVersion.id)}
                      isPrimary={true}
                    />
                  </CardContent>
                </Card>
              )}

              {/* All Other Versions */}
              {versions.filter(v => !v.is_primary).length > 0 && (
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Other Versions</h3>
                  <div className="grid gap-4 md:grid-cols-2">
                    {versions
                      .filter(v => !v.is_primary)
                      .map((version) => (
                        <ResumeVersionCard
                          key={version.id}
                          version={version}
                          onSetPrimary={() => setPrimaryMutation.mutate(version.id)}
                          onDownload={() => handleDownload(version.resume_url)}
                          onAnalyze={() => handleAnalyze(version.id)}
                          onDelete={() => deleteVersionMutation.mutate(version.id)}
                          isPrimary={false}
                        />
                      ))}
                  </div>
                </div>
              )}

              {/* Analysis Panel */}
              {selectedVersionForAnalysis && analysisData && (
                <div className="mt-6">
                  <ResumeAnalysisCard
                    analysisData={analysisData}
                    isLoading={analysisLoading}
                  />
                </div>
              )}
            </>
          ) : (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <FileText className="h-16 w-16 text-muted-foreground mb-4" />
                <h3 className="text-lg font-semibold mb-2">No resume versions yet</h3>
                <p className="text-muted-foreground text-center mb-4">
                  Upload your first resume or use the AI Builder to get started
                </p>
                <div className="flex gap-2">
                  <Button onClick={() => setBuilderOpen(true)} variant="default">
                    <SparklesIcon className="mr-2 h-4 w-4" />
                    Use AI Builder
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Upload Tab */}
        <TabsContent value="upload" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Upload New Resume</CardTitle>
              <CardDescription>
                Upload a resume to create a new version with automatic scoring and skill extraction
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center gap-4 p-6 border-2 border-dashed rounded-lg hover:border-primary/50 transition-colors">
                <Upload className="h-10 w-10 text-muted-foreground" />
                <div className="flex-1">
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.docx"
                    onChange={handleFileSelect}
                    className="hidden"
                    id="resume-upload"
                  />
                  <label
                    htmlFor="resume-upload"
                    className="cursor-pointer text-sm font-medium text-primary hover:underline"
                  >
                    Choose a file
                  </label>
                  <p className="text-xs text-muted-foreground mt-1">
                    PDF or DOCX, max 5MB
                  </p>
                  {selectedFile && (
                    <p className="text-sm font-medium mt-2">
                      Selected: {selectedFile.name} (
                      {(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
                    </p>
                  )}
                </div>
              </div>

              <div className="bg-blue-50 dark:bg-blue-950 p-4 rounded-lg border border-blue-200 dark:border-blue-800">
                <div className="flex gap-2">
                  <SparklesIcon className="h-5 w-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-blue-900 dark:text-blue-100">
                      Enhanced AI Analysis
                    </p>
                    <p className="text-xs text-blue-700 dark:text-blue-300">
                      Your resume will be analyzed using BERT NER for skill extraction, 
                      ATS compatibility scoring, and quality assessment.
                    </p>
                  </div>
                </div>
              </div>

              <Button
                onClick={handleUpload}
                disabled={!selectedFile || uploadMutation.isPending}
                className="w-full"
                size="lg"
              >
                {uploadMutation.isPending ? (
                  <>
                    <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                    Analyzing & Uploading...
                  </>
                ) : (
                  <>
                    <Upload className="mr-2 h-4 w-4" />
                    Upload & Analyze Resume
                  </>
                )}
              </Button>
            </CardContent>
          </Card>

          {/* Tips Card */}
          <Card>
            <CardHeader>
              <CardTitle>Optimization Tips</CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li className="flex items-start gap-2">
                  <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-blue-500" />
                  <span>Use standard section headers (Experience, Education, Skills)</span>
                </li>
                <li className="flex items-start gap-2">
                  <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-blue-500" />
                  <span>Include quantifiable achievements (e.g., "Increased sales by 30%")</span>
                </li>
                <li className="flex items-start gap-2">
                  <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-blue-500" />
                  <span>Use action verbs at the beginning of bullet points</span>
                </li>
                <li className="flex items-start gap-2">
                  <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-blue-500" />
                  <span>Keep formatting simple for better ATS compatibility</span>
                </li>
                <li className="flex items-start gap-2">
                  <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-blue-500" />
                  <span>List technical skills with proficiency levels</span>
                </li>
              </ul>
            </CardContent>
          </Card>
        </TabsContent>

        {/* A/B Testing Tab */}
        <TabsContent value="analytics" className="space-y-4">
          {abTestingData && abTestingData.total_versions > 0 ? (
            <ABTestingChart testingData={abTestingData} isLoading={false} />
          ) : (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <TrendingUp className="h-16 w-16 text-muted-foreground mb-4" />
                <h3 className="text-lg font-semibold mb-2">No A/B testing data yet</h3>
                <p className="text-muted-foreground text-center mb-4 max-w-md">
                  Upload multiple resume versions and apply to jobs to start tracking 
                  which resume performs best
                </p>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      {/* Resume Builder Dialog */}
      <ResumeBuilderDialog
        open={builderOpen}
        onClose={() => setBuilderOpen(false)}
        onSuccess={() => {
          setBuilderOpen(false);
          queryClient.invalidateQueries({ queryKey: ["resume-versions"] });
        }}
      />
    </div>
  );
}
