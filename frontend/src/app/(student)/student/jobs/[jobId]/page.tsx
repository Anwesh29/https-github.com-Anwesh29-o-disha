"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { 
  ArrowLeft, Briefcase, MapPin, DollarSign, Clock, Users, Building2, 
  Calendar, TrendingUp, FileText, Sparkles 
} from "lucide-react";
import { format } from "date-fns";

interface JobSkill {
  id: string;
  skill_name: string;
  importance: string;
  min_proficiency?: number;
}

interface Job {
  id: string;
  employer_id: string;
  title: string;
  description: string;
  job_type: string;
  location?: string;
  remote_allowed: boolean;
  salary_min?: number;
  salary_max?: number;
  experience_required: number;
  openings: number;
  application_deadline?: string;
  status: string;
  views_count: number;
  applications_count: number;
  created_at: string;
  skills: JobSkill[];
  employer: {
    company_name: string;
    industry?: string;
    logo_url?: string;
  };
}

export default function JobDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const jobId = params.jobId as string;

  const [showApplicationDialog, setShowApplicationDialog] = useState(false);
  const [coverLetter, setCoverLetter] = useState("");
  const [useAI, setUseAI] = useState(true);
  const [customNotes, setCustomNotes] = useState("");
  const [generatedCoverLetter, setGeneratedCoverLetter] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);

  // Fetch job details
  const { data: job, isLoading } = useQuery<Job>({
    queryKey: ["job", jobId],
    queryFn: async () => {
      const response = await api.get(`/api/jobs/${jobId}`);
      return response.data;
    },
  });

  // Check if already applied
  const { data: myApplications = [] } = useQuery({
    queryKey: ["my-applications"],
    queryFn: async () => {
      const response = await api.get("/api/applications/me");
      return response.data;
    },
  });

  const hasApplied = myApplications.some((app: any) => app.job_id === jobId);

  // Generate cover letter
  const generateCoverLetterMutation = useMutation({
    mutationFn: async () => {
      const response = await api.post("/api/applications/generate-cover-letter", {
        job_id: jobId,
        custom_notes: customNotes,
      });
      return response.data;
    },
    onSuccess: (data) => {
      setGeneratedCoverLetter(data.cover_letter);
      setCoverLetter(data.cover_letter);
      toast({
        title: "Success",
        description: "Cover letter generated successfully!",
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

  // Submit application
  const applyMutation = useMutation({
    mutationFn: async () => {
      const response = await api.post("/api/applications", {
        job_id: jobId,
        cover_letter: useAI ? generatedCoverLetter : coverLetter,
        use_ai_cover_letter: false, // Already generated
        custom_notes: customNotes,
      });
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-applications"] });
      setShowApplicationDialog(false);
      toast({
        title: "Success",
        description: "Application submitted successfully!",
      });
      router.push("/student/applications");
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  const handleGenerateCoverLetter = () => {
    setIsGenerating(true);
    generateCoverLetterMutation.mutate();
    setIsGenerating(false);
  };

  const handleApply = () => {
    if (useAI && !generatedCoverLetter) {
      toast({
        title: "Generate Cover Letter",
        description: "Please generate a cover letter first",
        variant: "destructive",
      });
      return;
    }
    if (!useAI && !coverLetter.trim()) {
      toast({
        title: "Cover Letter Required",
        description: "Please write a cover letter",
        variant: "destructive",
      });
      return;
    }
    applyMutation.mutate();
  };

  const getJobTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      internship: "Internship",
      full_time: "Full Time",
      part_time: "Part Time",
      contract: "Contract",
    };
    return labels[type] || type;
  };

  if (isLoading) {
    return (
      <div className="container mx-auto py-8 px-4">
        <div className="flex justify-center items-center h-64">
          <p className="text-gray-600">Loading job details...</p>
        </div>
      </div>
    );
  }

  if (!job) {
    return (
      <div className="container mx-auto py-8 px-4">
        <Card>
          <CardContent className="py-16 text-center">
            <p className="text-gray-600">Job not found</p>
            <Button className="mt-4" onClick={() => router.back()}>
              Go Back
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 px-4 max-w-5xl">
      {/* Header */}
      <Button variant="ghost" onClick={() => router.back()} className="mb-4">
        <ArrowLeft className="h-4 w-4 mr-2" />
        Back to Jobs
      </Button>

      {/* Company Header */}
      <Card className="mb-6">
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="flex gap-4">
              {job.employer.logo_url && (
                <img
                  src={job.employer.logo_url}
                  alt={job.employer.company_name}
                  className="w-16 h-16 rounded-lg object-cover"
                />
              )}
              <div>
                <CardTitle className="text-2xl mb-2">{job.title}</CardTitle>
                <CardDescription className="flex items-center gap-2 text-base">
                  <Building2 className="h-4 w-4" />
                  {job.employer.company_name}
                  {job.employer.industry && ` • ${job.employer.industry}`}
                </CardDescription>
                <div className="flex flex-wrap gap-2 mt-3">
                  <Badge>{getJobTypeLabel(job.job_type)}</Badge>
                  {job.remote_allowed && <Badge variant="secondary">🌐 Remote</Badge>}
                  <Badge variant="outline" className="capitalize">{job.status}</Badge>
                </div>
              </div>
            </div>
            {job.status === "active" && (
              <Button
                size="lg"
                onClick={() => setShowApplicationDialog(true)}
                disabled={hasApplied}
              >
                {hasApplied ? "Already Applied" : "Apply Now"}
              </Button>
            )}
          </div>
        </CardHeader>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="md:col-span-2 space-y-6">
          {/* Job Details */}
          <Card>
            <CardHeader>
              <CardTitle>Job Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                {job.location && (
                  <div className="flex items-center gap-2">
                    <MapPin className="h-5 w-5 text-gray-500" />
                    <div>
                      <p className="text-sm text-gray-500">Location</p>
                      <p className="font-medium">{job.location}</p>
                    </div>
                  </div>
                )}
                {(job.salary_min || job.salary_max) && (
                  <div className="flex items-center gap-2">
                    <DollarSign className="h-5 w-5 text-gray-500" />
                    <div>
                      <p className="text-sm text-gray-500">Salary</p>
                      <p className="font-medium">
                        ₹{job.salary_min?.toLocaleString()} - ₹{job.salary_max?.toLocaleString()}/month
                      </p>
                    </div>
                  </div>
                )}
                <div className="flex items-center gap-2">
                  <Clock className="h-5 w-5 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">Experience</p>
                    <p className="font-medium">
                      {job.experience_required === 0 ? "Fresher" : `${job.experience_required} months`}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Users className="h-5 w-5 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">Openings</p>
                    <p className="font-medium">{job.openings}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Calendar className="h-5 w-5 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">Posted</p>
                    <p className="font-medium">{format(new Date(job.created_at), "MMM d, yyyy")}</p>
                  </div>
                </div>
                {job.application_deadline && (
                  <div className="flex items-center gap-2">
                    <Calendar className="h-5 w-5 text-gray-500" />
                    <div>
                      <p className="text-sm text-gray-500">Deadline</p>
                      <p className="font-medium">{format(new Date(job.application_deadline), "MMM d, yyyy")}</p>
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Description */}
          <Card>
            <CardHeader>
              <CardTitle>Job Description</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-gray-700 whitespace-pre-wrap">{job.description}</p>
            </CardContent>
          </Card>

          {/* Skills */}
          {job.skills && job.skills.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Required Skills</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {job.skills.map((skill) => (
                    <div
                      key={skill.id}
                      className="flex items-center justify-between border-l-4 border-blue-500 pl-4 py-2"
                    >
                      <div className="flex items-center gap-3">
                        <span className="font-medium">{skill.skill_name}</span>
                        <Badge variant={skill.importance === "required" ? "destructive" : "secondary"}>
                          {skill.importance}
                        </Badge>
                      </div>
                      {skill.min_proficiency && (
                        <span className="text-sm text-gray-600">
                          Min Level: {skill.min_proficiency}/5
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Stats */}
          <Card>
            <CardHeader>
              <CardTitle>Application Stats</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Applications</span>
                <span className="font-semibold">{job.applications_count}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Views</span>
                <span className="font-semibold">{job.views_count}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Openings</span>
                <span className="font-semibold">{job.openings}</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Application Dialog */}
      {showApplicationDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <Card className="max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <CardHeader>
              <CardTitle>Apply to {job.title}</CardTitle>
              <CardDescription>Complete your application below</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* AI Toggle */}
              <div className="flex items-center space-x-2 p-4 bg-blue-50 rounded-lg">
                <input
                  type="checkbox"
                  id="use-ai"
                  checked={useAI}
                  onChange={(e) => setUseAI(e.target.checked)}
                  className="rounded"
                />
                <Label htmlFor="use-ai" className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-blue-600" />
                  Generate cover letter with AI
                </Label>
              </div>

              {useAI ? (
                <div className="space-y-4">
                  <div>
                    <Label htmlFor="custom-notes">Additional Notes (Optional)</Label>
                    <Textarea
                      id="custom-notes"
                      value={customNotes}
                      onChange={(e) => setCustomNotes(e.target.value)}
                      placeholder="Add any specific points you want to highlight..."
                      rows={3}
                    />
                  </div>

                  <Button
                    onClick={handleGenerateCoverLetter}
                    disabled={generateCoverLetterMutation.isPending}
                    className="w-full"
                  >
                    {generateCoverLetterMutation.isPending ? (
                      "Generating..."
                    ) : (
                      <>
                        <Sparkles className="h-4 w-4 mr-2" />
                        Generate Cover Letter
                      </>
                    )}
                  </Button>

                  {generatedCoverLetter && (
                    <div className="border rounded-lg p-4 bg-gray-50">
                      <Label>Generated Cover Letter:</Label>
                      <p className="text-sm text-gray-700 mt-2 whitespace-pre-wrap">
                        {generatedCoverLetter}
                      </p>
                    </div>
                  )}
                </div>
              ) : (
                <div>
                  <Label htmlFor="cover-letter">Cover Letter</Label>
                  <Textarea
                    id="cover-letter"
                    value={coverLetter}
                    onChange={(e) => setCoverLetter(e.target.value)}
                    placeholder="Write your cover letter..."
                    rows={10}
                  />
                </div>
              )}

              <div className="flex gap-2">
                <Button
                  variant="outline"
                  onClick={() => setShowApplicationDialog(false)}
                  className="flex-1"
                >
                  Cancel
                </Button>
                <Button
                  onClick={handleApply}
                  disabled={applyMutation.isPending}
                  className="flex-1"
                >
                  {applyMutation.isPending ? "Submitting..." : "Submit Application"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

