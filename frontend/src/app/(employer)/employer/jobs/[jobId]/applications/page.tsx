"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useToast } from "@/hooks/use-toast";
import { MatchScoreBadge } from "@/components/matching/MatchScoreBadge";
import { MatchExplanationDialog } from "@/components/matching/MatchExplanationDialog";
import { ArrowLeft, User, GraduationCap, TrendingUp, FileText, Mail, Phone, ExternalLink, ArrowUpDown, HelpCircle } from "lucide-react";
import { format } from "date-fns";

interface StudentSkill {
  skill_name: string;
  proficiency: number;
}

interface Application {
  id: string;
  student_id: string;
  job_id: string;
  status: string;
  match_score?: number;
  cover_letter?: string;
  applied_at: string;
  updated_at: string;
  viewed_by_employer: boolean;
  student_first_name?: string;
  student_last_name?: string;
  student_branch?: string;
  student_year?: number;
  student_cgpa?: number;
  student_career_readiness_score?: number;
  student_resume_url?: string;
  student_skills: StudentSkill[];
}

export default function JobApplicationsPage() {
  const params = useParams();
  const router = useRouter();
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const jobId = params.jobId as string;

  const [selectedStatus, setSelectedStatus] = useState<string>("all");
  const [selectedApplication, setSelectedApplication] = useState<Application | null>(null);
  const [sortBy, setSortBy] = useState<"match" | "date">("match");
  const [explanationDialog, setExplanationDialog] = useState<{
    isOpen: boolean;
    studentName: string;
    matchScore: number;
    explanation: any;
  } | null>(null);

  // Fetch applications
  const { data: applications = [], isLoading } = useQuery<Application[]>({
    queryKey: ["job-applications", jobId],
    queryFn: async () => {
      const response = await api.get(`/api/jobs/${jobId}/applications`);
      return response.data;
    },
  });

  // Update application status
  const updateStatusMutation = useMutation({
    mutationFn: async ({ applicationId, status }: { applicationId: string; status: string }) => {
      await api.put(`/api/applications/${applicationId}/status`, { status });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["job-applications", jobId] });
      toast({
        title: "Success",
        description: "Application status updated",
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

  // Filter and sort applications
  let filteredApplications = selectedStatus === "all"
    ? applications
    : applications.filter(app => app.status === selectedStatus);
  
  // Sort applications
  filteredApplications = [...filteredApplications].sort((a, b) => {
    if (sortBy === "match") {
      return (b.match_score || 0) - (a.match_score || 0);
    } else {
      return new Date(b.applied_at).getTime() - new Date(a.applied_at).getTime();
    }
  });

  // Function to handle match explanation
  const handleExplainMatch = async (studentId: string, studentName: string, matchScore: number) => {
    try {
      const response = await api.post("/api/matching/explain", {
        student_id: studentId,
        job_id: jobId
      });
      
      setExplanationDialog({
        isOpen: true,
        studentName: studentName,
        matchScore: matchScore,
        explanation: response.data.explanation
      });
    } catch (error) {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    }
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      applied: "bg-blue-100 text-blue-800",
      screening: "bg-yellow-100 text-yellow-800",
      shortlisted: "bg-green-100 text-green-800",
      interviewed: "bg-purple-100 text-purple-800",
      offered: "bg-teal-100 text-teal-800",
      rejected: "bg-red-100 text-red-800",
      withdrawn: "bg-gray-100 text-gray-800",
    };
    return colors[status] || "bg-gray-100 text-gray-800";
  };

  const getMatchScoreColor = (score?: number) => {
    if (!score) return "text-gray-500";
    if (score >= 80) return "text-green-600";
    if (score >= 60) return "text-yellow-600";
    return "text-red-600";
  };

  if (isLoading) {
    return (
      <div className="container mx-auto py-8 px-4">
        <div className="flex justify-center items-center h-64">
          <p className="text-gray-600">Loading applications...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 px-4">
      {/* Header */}
      <div className="mb-6">
        <Button variant="ghost" onClick={() => router.back()} className="mb-4">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to Jobs
        </Button>
        <h1 className="text-3xl font-bold mb-2">Job Applications</h1>
        <p className="text-gray-600">Review and manage applications for this position</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600">Total</p>
            <p className="text-2xl font-bold">{applications.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600">Shortlisted</p>
            <p className="text-2xl font-bold text-green-600">
              {applications.filter(a => a.status === "shortlisted").length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600">Interviewed</p>
            <p className="text-2xl font-bold text-purple-600">
              {applications.filter(a => a.status === "interviewed").length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600">Avg Match Score</p>
            <p className="text-2xl font-bold">
              {applications.length > 0
                ? Math.round(
                    applications.reduce((sum, app) => sum + (app.match_score || 0), 0) /
                    applications.length
                  )
                : 0}
              %
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filter Tabs */}
      <div className="flex space-x-2 mb-4 border-b overflow-x-auto">
        {["all", "applied", "screening", "shortlisted", "interviewed", "offered", "rejected"].map((status) => (
          <button
            key={status}
            onClick={() => setSelectedStatus(status)}
            className={`px-4 py-2 font-medium capitalize whitespace-nowrap ${
              selectedStatus === status
                ? "border-b-2 border-blue-600 text-blue-600"
                : "text-gray-600 hover:text-gray-900"
            }`}
          >
            {status} ({status === "all" ? applications.length : applications.filter(a => a.status === status).length})
          </button>
        ))}
      </div>

      {/* Sort Controls */}
      <div className="flex items-center gap-2 mb-6">
        <ArrowUpDown className="h-4 w-4 text-gray-600" />
        <span className="text-sm text-gray-600">Sort by:</span>
        <Button
          variant={sortBy === "match" ? "default" : "outline"}
          size="sm"
          onClick={() => setSortBy("match")}
        >
          Best Match
        </Button>
        <Button
          variant={sortBy === "date" ? "default" : "outline"}
          size="sm"
          onClick={() => setSortBy("date")}
        >
          Most Recent
        </Button>
      </div>

      {/* Applications List */}
      {filteredApplications.length === 0 ? (
        <Card>
          <CardContent className="py-16 text-center">
            <User className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">No applications found</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {filteredApplications.map((app) => (
            <Card key={app.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <User className="h-5 w-5" />
                      {app.student_first_name} {app.student_last_name}
                    </CardTitle>
                    <div className="flex flex-col gap-2 mt-2">
                      <Badge className={getStatusColor(app.status)}>
                        {app.status}
                      </Badge>
                      {app.match_score && (
                        <MatchScoreBadge score={app.match_score} size="sm" />
                      )}
                    </div>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {/* Student Info */}
                <div className="space-y-2 mb-4">
                  {app.student_branch && app.student_year && (
                    <div className="flex items-center text-sm text-gray-600">
                      <GraduationCap className="h-4 w-4 mr-2" />
                      {app.student_branch} - Year {app.student_year}
                    </div>
                  )}
                  {app.student_cgpa && (
                    <div className="flex items-center text-sm text-gray-600">
                      <TrendingUp className="h-4 w-4 mr-2" />
                      CGPA: {app.student_cgpa.toFixed(2)}
                    </div>
                  )}
                  {app.student_career_readiness_score && (
                    <div className="flex items-center text-sm text-gray-600">
                      <TrendingUp className="h-4 w-4 mr-2" />
                      Career Readiness Score: {app.student_career_readiness_score}
                    </div>
                  )}
                  <div className="flex items-center text-sm text-gray-600">
                    <FileText className="h-4 w-4 mr-2" />
                    Applied {format(new Date(app.applied_at), "MMM d, yyyy")}
                  </div>
                </div>

                {/* Skills */}
                {app.student_skills && app.student_skills.length > 0 && (
                  <div className="mb-4">
                    <p className="text-sm font-medium text-gray-700 mb-2">Top Skills:</p>
                    <div className="flex flex-wrap gap-2">
                      {app.student_skills.map((skill, idx) => (
                        <Badge key={idx} variant="secondary">
                          {skill.skill_name} ({skill.proficiency}/5)
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Cover Letter Preview */}
                {app.cover_letter && (
                  <div className="mb-4">
                    <p className="text-sm font-medium text-gray-700 mb-1">Cover Letter:</p>
                    <p className="text-sm text-gray-600 line-clamp-3">{app.cover_letter}</p>
                  </div>
                )}

                {/* Actions */}
                <div className="flex flex-wrap gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => setSelectedApplication(app)}
                  >
                    View Details
                  </Button>
                  {app.student_resume_url && (
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => window.open(app.student_resume_url, "_blank")}
                    >
                      <ExternalLink className="h-4 w-4 mr-1" />
                      Resume
                    </Button>
                  )}
                  {app.match_score && (
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleExplainMatch(
                        app.student_id,
                        `${app.student_first_name} ${app.student_last_name}`,
                        app.match_score || 0
                      )}
                    >
                      <HelpCircle className="h-4 w-4 mr-1" />
                      Why this match?
                    </Button>
                  )}
                  
                  {/* Status Actions */}
                  {app.status === "applied" && (
                    <Button
                      size="sm"
                      variant="default"
                      onClick={() => updateStatusMutation.mutate({ applicationId: app.id, status: "shortlisted" })}
                    >
                      Shortlist
                    </Button>
                  )}
                  {app.status === "shortlisted" && (
                    <Button
                      size="sm"
                      variant="default"
                      onClick={() => updateStatusMutation.mutate({ applicationId: app.id, status: "interviewed" })}
                    >
                      Mark Interviewed
                    </Button>
                  )}
                  {app.status === "interviewed" && (
                    <Button
                      size="sm"
                      variant="default"
                      onClick={() => updateStatusMutation.mutate({ applicationId: app.id, status: "offered" })}
                    >
                      Make Offer
                    </Button>
                  )}
                  
                  {!["rejected", "offered"].includes(app.status) && (
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={() => updateStatusMutation.mutate({ applicationId: app.id, status: "rejected" })}
                    >
                      Reject
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Application Detail Modal/Sidebar could be added here */}
      {selectedApplication && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <Card className="max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <CardHeader>
              <div className="flex justify-between items-start">
                <CardTitle>
                  {selectedApplication.student_first_name} {selectedApplication.student_last_name}
                </CardTitle>
                <Button variant="ghost" size="sm" onClick={() => setSelectedApplication(null)}>
                  ✕
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <h3 className="font-semibold mb-2">Application Status</h3>
                <Badge className={getStatusColor(selectedApplication.status)}>
                  {selectedApplication.status}
                </Badge>
              </div>
              
              {selectedApplication.cover_letter && (
                <div>
                  <h3 className="font-semibold mb-2">Cover Letter</h3>
                  <p className="text-gray-600 whitespace-pre-wrap">{selectedApplication.cover_letter}</p>
                </div>
              )}

              {selectedApplication.student_skills && selectedApplication.student_skills.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-2">Skills</h3>
                  <div className="flex flex-wrap gap-2">
                    {selectedApplication.student_skills.map((skill, idx) => (
                      <Badge key={idx} variant="secondary">
                        {skill.skill_name} - Level {skill.proficiency}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex gap-2 pt-4">
                <Button onClick={() => setSelectedApplication(null)}>
                  Close
                </Button>
                {selectedApplication.student_resume_url && (
                  <Button
                    variant="outline"
                    onClick={() => window.open(selectedApplication.student_resume_url, "_blank")}
                  >
                    View Resume
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Match Explanation Dialog */}
      {explanationDialog && (
        <MatchExplanationDialog
          isOpen={explanationDialog.isOpen}
          onClose={() => setExplanationDialog(null)}
          studentName={explanationDialog.studentName}
          jobTitle="This Job"
          matchScore={explanationDialog.matchScore}
          explanation={explanationDialog.explanation}
        />
      )}
    </div>
  );
}

