"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useMutation } from "@tanstack/react-query";
import { api, handleApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useToast } from "@/hooks/use-toast";
import { Plus, Trash2, Briefcase } from "lucide-react";

// Validation schema
const jobSchema = z.object({
  title: z.string().min(1, "Job title is required"),
  description: z.string().min(50, "Description must be at least 50 characters"),
  job_type: z.enum(["internship", "full_time", "contract", "part_time"]),
  location: z.string().optional(),
  remote_allowed: z.boolean().default(false),
  salary_min: z.number().int().positive().optional(),
  salary_max: z.number().int().positive().optional(),
  experience_required: z.number().int().min(0).default(0),
  openings: z.number().int().positive().default(1),
  application_deadline: z.string().optional(),
  skills: z.array(z.object({
    skill_name: z.string().min(1),
    importance: z.enum(["required", "preferred"]),
    min_proficiency: z.number().int().min(1).max(5).optional(),
  })).optional(),
});

type JobFormData = z.infer<typeof jobSchema>;

interface Skill {
  skill_name: string;
  importance: "required" | "preferred";
  min_proficiency?: number;
}

export default function NewJobPage() {
  const router = useRouter();
  const { toast } = useToast();
  const [skills, setSkills] = useState<Skill[]>([]);
  const [newSkill, setNewSkill] = useState<{ skill_name: string; importance: "required" | "preferred"; min_proficiency: number | undefined }>({ skill_name: "", importance: "required", min_proficiency: 3 });

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<JobFormData>({
    resolver: zodResolver(jobSchema),
    defaultValues: {
      remote_allowed: false,
      experience_required: 0,
      openings: 1,
    },
  });

  const createJobMutation = useMutation({
    mutationFn: async (data: JobFormData) => {
      const payload = {
        ...data,
        skills: skills.length > 0 ? skills : undefined,
      };
      const response = await api.post("/api/jobs", payload);
      return response.data;
    },
    onSuccess: () => {
      toast({
        title: "Success",
        description: "Job posting created successfully",
      });
      router.push("/employer/jobs");
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  const onSubmit = (data: JobFormData) => {
    createJobMutation.mutate(data);
  };

  const addSkill = () => {
    if (newSkill.skill_name.trim()) {
      setSkills([...skills, { ...newSkill }]);
      setNewSkill({ skill_name: "", importance: "required", min_proficiency: 3 });
    }
  };

  const removeSkill = (index: number) => {
    setSkills(skills.filter((_, i) => i !== index));
  };

  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-2">Create Job Posting</h1>
        <p className="text-gray-600">Post a new job or internship opportunity</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Basic Information */}
        <Card>
          <CardHeader>
            <CardTitle>Basic Information</CardTitle>
            <CardDescription>Provide the fundamental details about the position</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="title">Job Title *</Label>
              <Input
                id="title"
                {...register("title")}
                placeholder="e.g., Software Engineer Intern"
              />
              {errors.title && <p className="text-sm text-red-500 mt-1">{errors.title.message}</p>}
            </div>

            <div>
              <Label htmlFor="description">Job Description *</Label>
              <Textarea
                id="description"
                {...register("description")}
                placeholder="Describe the role, responsibilities, and what you're looking for..."
                rows={8}
              />
              {errors.description && <p className="text-sm text-red-500 mt-1">{errors.description.message}</p>}
              <p className="text-sm text-gray-500 mt-1">Minimum 50 characters</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="job_type">Job Type *</Label>
                <select
                  id="job_type"
                  {...register("job_type")}
                  className="w-full border rounded-md px-3 py-2"
                >
                  <option value="">Select type</option>
                  <option value="internship">Internship</option>
                  <option value="full_time">Full Time</option>
                  <option value="part_time">Part Time</option>
                  <option value="contract">Contract</option>
                </select>
                {errors.job_type && <p className="text-sm text-red-500 mt-1">{errors.job_type.message}</p>}
              </div>

              <div>
                <Label htmlFor="openings">Number of Openings *</Label>
                <Input
                  id="openings"
                  type="number"
                  {...register("openings", { valueAsNumber: true })}
                  min={1}
                />
                {errors.openings && <p className="text-sm text-red-500 mt-1">{errors.openings.message}</p>}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Location & Work Mode */}
        <Card>
          <CardHeader>
            <CardTitle>Location & Work Mode</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="location">Location</Label>
              <Input
                id="location"
                {...register("location")}
                placeholder="e.g., Bangalore, Mumbai, etc."
              />
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="remote_allowed"
                {...register("remote_allowed")}
                className="rounded"
              />
              <Label htmlFor="remote_allowed">Remote work allowed</Label>
            </div>
          </CardContent>
        </Card>

        {/* Compensation */}
        <Card>
          <CardHeader>
            <CardTitle>Compensation</CardTitle>
            <CardDescription>Salary range in INR per month</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="salary_min">Minimum Salary (₹)</Label>
                <Input
                  id="salary_min"
                  type="number"
                  {...register("salary_min", { valueAsNumber: true })}
                  placeholder="e.g., 20000"
                />
              </div>

              <div>
                <Label htmlFor="salary_max">Maximum Salary (₹)</Label>
                <Input
                  id="salary_max"
                  type="number"
                  {...register("salary_max", { valueAsNumber: true })}
                  placeholder="e.g., 30000"
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Requirements */}
        <Card>
          <CardHeader>
            <CardTitle>Requirements</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="experience_required">Experience Required (in months)</Label>
              <Input
                id="experience_required"
                type="number"
                {...register("experience_required", { valueAsNumber: true })}
                min={0}
                placeholder="0 for freshers"
              />
            </div>

            <div>
              <Label htmlFor="application_deadline">Application Deadline</Label>
              <Input
                id="application_deadline"
                type="date"
                {...register("application_deadline")}
              />
            </div>
          </CardContent>
        </Card>

        {/* Skills */}
        <Card>
          <CardHeader>
            <CardTitle>Required Skills</CardTitle>
            <CardDescription>
              Add skills manually or leave empty to auto-extract from job description
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Add Skill Form */}
            <div className="border rounded-lg p-4 bg-gray-50">
              <div className="grid grid-cols-12 gap-2">
                <div className="col-span-5">
                  <Input
                    placeholder="Skill name"
                    value={newSkill.skill_name}
                    onChange={(e) => setNewSkill({ ...newSkill, skill_name: e.target.value })}
                  />
                </div>
                <div className="col-span-3">
                  <select
                    value={newSkill.importance}
                    onChange={(e) => setNewSkill({ ...newSkill, importance: e.target.value as "required" | "preferred" })}
                    className="w-full border rounded-md px-3 py-2"
                  >
                    <option value="required">Required</option>
                    <option value="preferred">Preferred</option>
                  </select>
                </div>
                <div className="col-span-3">
                  <Input
                    type="number"
                    placeholder="Level (1-5)"
                    min={1}
                    max={5}
                    value={newSkill.min_proficiency || ""}
                    onChange={(e) => setNewSkill({ ...newSkill, min_proficiency: parseInt(e.target.value) || undefined })}
                  />
                </div>
                <div className="col-span-1">
                  <Button type="button" onClick={addSkill} size="sm">
                    <Plus className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>

            {/* Skills List */}
            {skills.length > 0 && (
              <div className="space-y-2">
                <Label>Added Skills:</Label>
                {skills.map((skill, index) => (
                  <div key={index} className="flex items-center justify-between border rounded-lg p-3">
                    <div className="flex items-center space-x-4">
                      <span className="font-medium">{skill.skill_name}</span>
                      <span className={`text-sm px-2 py-1 rounded ${skill.importance === "required" ? "bg-red-100 text-red-800" : "bg-blue-100 text-blue-800"}`}>
                        {skill.importance}
                      </span>
                      {skill.min_proficiency && (
                        <span className="text-sm text-gray-600">Level: {skill.min_proficiency}</span>
                      )}
                    </div>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={() => removeSkill(index)}
                    >
                      <Trash2 className="h-4 w-4 text-red-500" />
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Submit */}
        <div className="flex justify-end space-x-4">
          <Button
            type="button"
            variant="outline"
            onClick={() => router.back()}
          >
            Cancel
          </Button>
          <Button
            type="submit"
            disabled={createJobMutation.isPending}
          >
            {createJobMutation.isPending ? "Creating..." : "Create Job Posting"}
          </Button>
        </div>
      </form>
    </div>
  );
}

