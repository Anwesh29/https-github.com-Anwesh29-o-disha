"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useToast } from "@/hooks/use-toast";
import { Plus, Briefcase, MapPin, DollarSign, Users, Edit, XCircle, Eye, Calendar } from "lucide-react";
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
  updated_at: string;
  skills: JobSkill[];
}

export default function EmployerJobsPage() {
  const router = useRouter();
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [selectedStatus, setSelectedStatus] = useState<string>("all");

  // Fetch employer's jobs
  const { data: jobs = [], isLoading } = useQuery<Job[]>({
    queryKey: ["employer-jobs"],
    queryFn: async () => {
      const response = await api.get("/api/employers/me/jobs");
      return response.data;
    },
  });

  // Close job mutation
  const closeJobMutation = useMutation({
    mutationFn: async (jobId: string) => {
      await api.delete(`/api/jobs/${jobId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["employer-jobs"] });
      toast({
        title: "Success",
        description: "Job posting closed successfully",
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

  // Update job status mutation
  const updateStatusMutation = useMutation({
    mutationFn: async ({ jobId, status }: { jobId: string; status: string }) => {
      await api.put(`/api/jobs/${jobId}`, { status });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["employer-jobs"] });
      toast({
        title: "Success",
        description: "Job status updated successfully",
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

  const filteredJobs = selectedStatus === "all" 
    ? jobs 
    : jobs.filter(job => job.status === selectedStatus);

  const getStatusColor = (status: string) => {
    switch (status) {
      case "active":
        return "bg-green-100 text-green-800";
      case "draft":
        return "bg-gray-100 text-gray-800";
      case "closed":
        return "bg-red-100 text-red-800";
      case "filled":
        return "bg-blue-100 text-blue-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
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
          <p className="text-gray-600">Loading jobs...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 px-4">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold mb-2">Job Postings</h1>
          <p className="text-gray-600">Manage your job listings and applications</p>
        </div>
        <Button onClick={() => router.push("/employer/jobs/new")}>
          <Plus className="h-4 w-4 mr-2" />
          Post New Job
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Jobs</p>
                <p className="text-2xl font-bold">{jobs.length}</p>
              </div>
              <Briefcase className="h-8 w-8 text-gray-400" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Active</p>
                <p className="text-2xl font-bold text-green-600">
                  {jobs.filter(j => j.status === "active").length}
                </p>
              </div>
              <Briefcase className="h-8 w-8 text-green-400" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Applications</p>
                <p className="text-2xl font-bold">
                  {jobs.reduce((sum, job) => sum + job.applications_count, 0)}
                </p>
              </div>
              <Users className="h-8 w-8 text-blue-400" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Views</p>
                <p className="text-2xl font-bold">
                  {jobs.reduce((sum, job) => sum + job.views_count, 0)}
                </p>
              </div>
              <Eye className="h-8 w-8 text-purple-400" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filter Tabs */}
      <div className="flex space-x-2 mb-6 border-b">
        {["all", "active", "draft", "closed"].map((status) => (
          <button
            key={status}
            onClick={() => setSelectedStatus(status)}
            className={`px-4 py-2 font-medium capitalize ${
              selectedStatus === status
                ? "border-b-2 border-blue-600 text-blue-600"
                : "text-gray-600 hover:text-gray-900"
            }`}
          >
            {status} ({status === "all" ? jobs.length : jobs.filter(j => j.status === status).length})
          </button>
        ))}
      </div>

      {/* Jobs List */}
      {filteredJobs.length === 0 ? (
        <Card>
          <CardContent className="py-16 text-center">
            <Briefcase className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 mb-4">No jobs found</p>
            <Button onClick={() => router.push("/employer/jobs/new")}>
              <Plus className="h-4 w-4 mr-2" />
              Create Your First Job Posting
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {filteredJobs.map((job) => (
            <Card key={job.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <CardTitle className="text-xl">{job.title}</CardTitle>
                      <Badge className={getStatusColor(job.status)}>
                        {job.status}
                      </Badge>
                      <Badge variant="outline">{getJobTypeLabel(job.job_type)}</Badge>
                    </div>
                    <CardDescription className="flex flex-wrap gap-4 mt-2">
                      {job.location && (
                        <span className="flex items-center">
                          <MapPin className="h-4 w-4 mr-1" />
                          {job.location}
                        </span>
                      )}
                      {job.remote_allowed && (
                        <span className="text-green-600">🌐 Remote</span>
                      )}
                      {(job.salary_min || job.salary_max) && (
                        <span className="flex items-center">
                          <DollarSign className="h-4 w-4 mr-1" />
                          ₹{job.salary_min?.toLocaleString()} - ₹{job.salary_max?.toLocaleString()}/month
                        </span>
                      )}
                      <span className="flex items-center">
                        <Calendar className="h-4 w-4 mr-1" />
                        Posted {format(new Date(job.created_at), "MMM d, yyyy")}
                      </span>
                    </CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600 mb-4 line-clamp-2">{job.description}</p>
                
                {/* Skills */}
                {job.skills && job.skills.length > 0 && (
                  <div className="mb-4">
                    <p className="text-sm font-medium text-gray-700 mb-2">Required Skills:</p>
                    <div className="flex flex-wrap gap-2">
                      {job.skills.slice(0, 5).map((skill) => (
                        <Badge key={skill.id} variant="secondary">
                          {skill.skill_name}
                          {skill.importance === "required" && " *"}
                        </Badge>
                      ))}
                      {job.skills.length > 5 && (
                        <Badge variant="secondary">+{job.skills.length - 5} more</Badge>
                      )}
                    </div>
                  </div>
                )}

                {/* Stats */}
                <div className="flex gap-6 mb-4 text-sm text-gray-600">
                  <span className="flex items-center">
                    <Users className="h-4 w-4 mr-1" />
                    {job.applications_count} Applications
                  </span>
                  <span className="flex items-center">
                    <Eye className="h-4 w-4 mr-1" />
                    {job.views_count} Views
                  </span>
                  <span className="flex items-center">
                    <Briefcase className="h-4 w-4 mr-1" />
                    {job.openings} Openings
                  </span>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => router.push(`/employer/jobs/${job.id}/applications`)}
                  >
                    View Applications ({job.applications_count})
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => router.push(`/employer/jobs/${job.id}/edit`)}
                  >
                    <Edit className="h-4 w-4 mr-1" />
                    Edit
                  </Button>
                  
                  {job.status === "draft" && (
                    <Button
                      size="sm"
                      variant="default"
                      onClick={() => updateStatusMutation.mutate({ jobId: job.id, status: "active" })}
                      disabled={updateStatusMutation.isPending}
                    >
                      Publish
                    </Button>
                  )}
                  
                  {job.status === "active" && (
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={() => closeJobMutation.mutate(job.id)}
                      disabled={closeJobMutation.isPending}
                    >
                      <XCircle className="h-4 w-4 mr-1" />
                      Close
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

