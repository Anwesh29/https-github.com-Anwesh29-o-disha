"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { api, handleApiError } from "@/lib/api";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { useToast } from "@/hooks/use-toast";
import { Plus, Trash2, ExternalLink, Github, Star, Lightbulb, BookOpen, Users as UsersIcon, RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import ProjectSuggestionCard from "@/components/projects/ProjectSuggestionCard";
import ProjectTemplateCard from "@/components/projects/ProjectTemplateCard";
import CollaborationMatchCard from "@/components/projects/CollaborationMatchCard";
import GitHubStatsCard from "@/components/projects/GitHubStatsCard";

const projectSchema = z.object({
  title: z.string().min(1, "Title is required"),
  description: z.string().min(10, "Description must be at least 10 characters"),
  tech_stack: z.string().optional(),
  github_url: z.string().url("Invalid URL").optional().or(z.literal("")),
  demo_url: z.string().url("Invalid URL").optional().or(z.literal("")),
  start_date: z.string().optional(),
  end_date: z.string().optional(),
});

type ProjectFormValues = z.infer<typeof projectSchema>;

interface Project {
  id: string;
  title: string;
  description: string;
  tech_stack: string[] | null;
  github_url: string | null;
  demo_url: string | null;
  start_date: string | null;
  end_date: string | null;
  is_featured: boolean;
  collaboration_enabled?: boolean;
  collaboration_status?: string;
  github_repo_stats?: any;
}

interface StudentProfile {
  id: string;
  projects: Project[];
}

export default function ProjectsPage() {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [isAddingProject, setIsAddingProject] = useState(false);
  const [activeTab, setActiveTab] = useState<'my-projects' | 'suggestions' | 'templates' | 'collaboration'>('my-projects');
  
  // Filters
  const [domain, setDomain] = useState<string>('all');
  const [difficulty, setDifficulty] = useState<string>('all');
  // Filters for suggestions tab
  const [suggestionDomain, setSuggestionDomain] = useState<string>('all');
  const [suggestionDifficulty, setSuggestionDifficulty] = useState<string>('all');
  const [selectedProjectId, setSelectedProjectId] = useState<string>('');
  const [showProjectDialog, setShowProjectDialog] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState<any>(null);
  const [showCollabDialog, setShowCollabDialog] = useState(false);
  const [selectedMatch, setSelectedMatch] = useState<any>(null);
  const [collabMessage, setCollabMessage] = useState('');

  const { data: profile, isLoading } = useQuery({
    queryKey: ["student-profile"],
    queryFn: async () => {
      const response = await api.get<StudentProfile>(
        "/api/students/me/profile"
      );
      return response.data;
    },
  });

  // Project suggestions query
  const { data: suggestions, isLoading: suggestionsLoading } = useQuery({
    queryKey: ['project-suggestions', suggestionDomain, suggestionDifficulty],
    queryFn: async () => {
      const response = await api.post('/api/projects/suggestions', {
        count: 5,
        domain: suggestionDomain !== 'all' ? suggestionDomain : undefined,
        difficulty: suggestionDifficulty !== 'all' ? suggestionDifficulty : undefined
      });
      return response.data;
    },
    enabled: activeTab === 'suggestions'
  });

  // Project templates query
  const { data: templates, isLoading: templatesLoading } = useQuery({
    queryKey: ['project-templates', domain, difficulty],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (domain && domain !== 'all') params.append('domain', domain);
      if (difficulty && difficulty !== 'all') params.append('difficulty', difficulty);
      const response = await api.get(`/api/projects/templates?${params.toString()}`);
      return response.data;
    },
    enabled: activeTab === 'templates'
  });

  // Collaboration matches query
  const { data: matches, isLoading: matchesLoading } = useQuery({
    queryKey: ['collaboration-matches', selectedProjectId],
    queryFn: async () => {
      const response = await api.post('/api/projects/collaborate', {
        project_id: selectedProjectId,
        collaboration_type: 'team_member'
      });
      return response.data;
    },
    enabled: !!selectedProjectId && activeTab === 'collaboration'
  });

  // Collaboration requests query
  const { data: collabRequests, isLoading: requestsLoading } = useQuery({
    queryKey: ['collaboration-requests'],
    queryFn: async () => {
      const response = await api.get('/api/projects/collaboration-requests');
      return response.data;
    },
    enabled: activeTab === 'collaboration'
  });

  // GitHub sync mutation
  const syncGitHub = useMutation({
    mutationFn: async () => {
      const response = await api.post('/api/students/me/github/sync');
      return response.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['student-profile'] });
      toast({
        title: 'GitHub Sync Complete',
        description: `Synced ${data.projects_synced} projects from GitHub`,
      });
    },
    onError: (error) => {
      toast({
        title: 'Sync Failed',
        description: handleApiError(error),
        variant: 'destructive',
      });
    },
  });

  const form = useForm<ProjectFormValues>({
    resolver: zodResolver(projectSchema),
    defaultValues: {
      title: "",
      description: "",
      tech_stack: "",
      github_url: "",
      demo_url: "",
      start_date: "",
      end_date: "",
    },
  });

  const addMutation = useMutation({
    mutationFn: async (data: ProjectFormValues & { template_id?: string }) => {
      const projectData = {
        ...data,
        tech_stack: data.tech_stack
          ? data.tech_stack.split(",").map((s) => s.trim())
          : undefined,
      };
      const response = await api.post("/api/students/me/projects", projectData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["student-profile"] });
      toast({
        title: "Success",
        description: "Project added successfully",
      });
      form.reset();
      setIsAddingProject(false);
      setShowProjectDialog(false);
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (projectId: string) => {
      await api.delete(`/api/students/me/projects/${projectId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["student-profile"] });
      toast({
        title: "Success",
        description: "Project deleted successfully",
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

  // Send collaboration request mutation
  const sendCollabRequest = useMutation({
    mutationFn: async ({ projectId, targetStudentId, message }: { projectId: string; targetStudentId: string; message: string }) => {
      const response = await api.post(`/api/projects/${projectId}/collaboration-request`, {
        target_student_id: targetStudentId,
        collaboration_type: 'team_member',
        message
      });
      return response.data;
    },
    onSuccess: () => {
      toast({
        title: 'Request Sent',
        description: 'Collaboration request sent successfully',
      });
      setShowCollabDialog(false);
      setCollabMessage('');
      queryClient.invalidateQueries({ queryKey: ['collaboration-requests'] });
    },
    onError: (error) => {
      toast({
        title: 'Error',
        description: handleApiError(error),
        variant: 'destructive',
      });
    },
  });

  // Update collaboration request status mutation (accept/decline)
  const updateRequestStatus = useMutation({
    mutationFn: async ({ requestId, status }: { requestId: string; status: 'accepted' | 'declined' }) => {
      const response = await api.put(`/api/projects/collaboration-requests/${requestId}/status`, {
        status
      });
      return response.data;
    },
    onSuccess: (_, variables) => {
      toast({
        title: variables.status === 'accepted' ? 'Request Accepted' : 'Request Declined',
        description: `Collaboration request has been ${variables.status}`,
      });
      queryClient.invalidateQueries({ queryKey: ['collaboration-requests'] });
      queryClient.invalidateQueries({ queryKey: ['student-profile'] });
    },
    onError: (error) => {
      toast({
        title: 'Error',
        description: handleApiError(error),
        variant: 'destructive',
      });
    },
  });

  const onSubmit = (data: ProjectFormValues) => {
    // Include template_id if creating from a template
    const projectData = selectedTemplate?.template_id 
      ? { ...data, template_id: selectedTemplate.template_id }
      : data;
    addMutation.mutate(projectData);
  };

  const handleStartProject = (suggestion: any) => {
    // Pre-fill form with template data
    form.reset({
      title: suggestion.title,
      description: suggestion.description,
      tech_stack: suggestion.tech_stack.join(', '),
      github_url: '',
      demo_url: '',
    });
    setSelectedTemplate({ ...suggestion, template_id: suggestion.template_id });
    setShowProjectDialog(true);
  };

  const handleUseTemplate = (template: any) => {
    form.reset({
      title: template.title,
      description: template.description,
      tech_stack: template.tech_stack.join(', '),
      github_url: '',
      demo_url: '',
    });
    setSelectedTemplate({ ...template, template_id: template.id });
    setShowProjectDialog(true);
  };

  const handleSendRequest = (match: any) => {
    setSelectedMatch(match);
    setShowCollabDialog(true);
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  const projects = profile?.projects || [];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Project Hub</h1>
          <p className="text-muted-foreground">
            Discover ideas, build projects, and collaborate with peers
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => syncGitHub.mutate()} disabled={syncGitHub.isPending}>
            <RefreshCw className={`mr-2 h-4 w-4 ${syncGitHub.isPending ? 'animate-spin' : ''}`} />
            Sync GitHub
          </Button>
          <Button onClick={() => setIsAddingProject(!isAddingProject)}>
            <Plus className="mr-2 h-4 w-4" />
            Add Project
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as any)} className="space-y-4">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="my-projects" className="flex items-center gap-2">
            <Star className="h-4 w-4" />
            My Projects
          </TabsTrigger>
          <TabsTrigger value="suggestions" className="flex items-center gap-2">
            <Lightbulb className="h-4 w-4" />
            Suggestions
          </TabsTrigger>
          <TabsTrigger value="templates" className="flex items-center gap-2">
            <BookOpen className="h-4 w-4" />
            Templates
          </TabsTrigger>
          <TabsTrigger value="collaboration" className="flex items-center gap-2">
            <UsersIcon className="h-4 w-4" />
            Collaboration
          </TabsTrigger>
        </TabsList>

        {/* My Projects Tab */}
        <TabsContent value="my-projects" className="space-y-4">
          {isAddingProject && (
            <Card>
              <CardHeader>
                <CardTitle>Add New Project</CardTitle>
                <CardDescription>Add a project to your profile</CardDescription>
              </CardHeader>
              <CardContent>
                <Form {...form}>
                  <form
                    onSubmit={form.handleSubmit(onSubmit)}
                    className="space-y-4"
                  >
                    <FormField
                      control={form.control}
                      name="title"
                      render={({ field }) => (
                        <FormItem>
                          <FormLabel>Project Title</FormLabel>
                          <FormControl>
                            <Input placeholder="E-commerce Platform" {...field} />
                          </FormControl>
                          <FormMessage />
                        </FormItem>
                      )}
                    />

                    <FormField
                      control={form.control}
                      name="description"
                      render={({ field }) => (
                        <FormItem>
                          <FormLabel>Description</FormLabel>
                          <FormControl>
                            <textarea
                              className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                              placeholder="Describe your project..."
                              {...field}
                            />
                          </FormControl>
                          <FormMessage />
                        </FormItem>
                      )}
                    />

                    <FormField
                      control={form.control}
                      name="tech_stack"
                      render={({ field }) => (
                        <FormItem>
                          <FormLabel>Tech Stack (comma-separated)</FormLabel>
                          <FormControl>
                            <Input placeholder="React, Node.js, MongoDB" {...field} />
                          </FormControl>
                          <FormMessage />
                        </FormItem>
                      )}
                    />

                    <div className="grid grid-cols-2 gap-4">
                      <FormField
                        control={form.control}
                        name="github_url"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>GitHub URL</FormLabel>
                            <FormControl>
                              <Input placeholder="https://github.com/user/repo" {...field} />
                            </FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />

                      <FormField
                        control={form.control}
                        name="demo_url"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Demo URL</FormLabel>
                            <FormControl>
                              <Input placeholder="https://demo.example.com" {...field} />
                            </FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                      <FormField
                        control={form.control}
                        name="start_date"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Start Date</FormLabel>
                            <FormControl>
                              <Input type="date" {...field} />
                            </FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />

                      <FormField
                        control={form.control}
                        name="end_date"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>End Date</FormLabel>
                            <FormControl>
                              <Input type="date" {...field} />
                            </FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                    </div>

                    <div className="flex gap-2">
                      <Button type="submit" disabled={addMutation.isPending}>
                        {addMutation.isPending ? "Adding..." : "Add Project"}
                      </Button>
                      <Button type="button" variant="outline" onClick={() => setIsAddingProject(false)}>
                        Cancel
                      </Button>
                    </div>
                  </form>
                </Form>
              </CardContent>
            </Card>
          )}

          {projects.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center">
                <p className="text-muted-foreground">
                  No projects added yet. Add your first project to get started!
                </p>
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {projects.map((project) => (
                <Card key={project.id} className="flex flex-col">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <CardTitle className="text-lg">{project.title}</CardTitle>
                          {project.is_featured && (
                            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                          )}
                          {project.collaboration_status && project.collaboration_status !== 'solo' && (
                            <Badge variant="secondary">{project.collaboration_status.replace('_', ' ')}</Badge>
                          )}
                        </div>
                        <CardDescription className="mt-2">
                          {project.description.length > 100
                            ? `${project.description.substring(0, 100)}...`
                            : project.description}
                        </CardDescription>
                      </div>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => deleteMutation.mutate(project.id)}
                        disabled={deleteMutation.isPending}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </CardHeader>
                  <CardContent className="flex-1 flex flex-col justify-between space-y-4">
                    {project.tech_stack && project.tech_stack.length > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {project.tech_stack.map((tech, idx) => (
                          <span key={idx} className="text-xs px-2 py-1 rounded bg-primary/10 text-primary">
                            {tech}
                          </span>
                        ))}
                      </div>
                    )}
                    
                    {project.github_repo_stats && (
                      <GitHubStatsCard
                        githubStats={project.github_repo_stats}
                        githubUrl={project.github_url || ''}
                        onSync={() => syncGitHub.mutate()}
                        isLoading={syncGitHub.isPending}
                      />
                    )}
                    
                    <div className="flex gap-2 mt-auto">
                      {project.github_url && (
                        <Button variant="outline" size="sm" asChild>
                          <a href={project.github_url} target="_blank" rel="noopener noreferrer">
                            <Github className="h-4 w-4 mr-2" />
                            Code
                          </a>
                        </Button>
                      )}
                      {project.demo_url && (
                        <Button variant="outline" size="sm" asChild>
                          <a href={project.demo_url} target="_blank" rel="noopener noreferrer">
                            <ExternalLink className="h-4 w-4 mr-2" />
                            Demo
                          </a>
                        </Button>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </TabsContent>

        {/* Suggestions Tab */}
        <TabsContent value="suggestions" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Personalized Project Ideas</CardTitle>
              <CardDescription>
                Based on your skill gaps and career goals, here are projects that will help you grow
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4">
                <Select value={suggestionDomain} onValueChange={setSuggestionDomain}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Domain" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Domains</SelectItem>
                    <SelectItem value="web_development">Web Development</SelectItem>
                    <SelectItem value="machine_learning">Machine Learning</SelectItem>
                    <SelectItem value="mobile_development">Mobile Development</SelectItem>
                    <SelectItem value="data_science">Data Science</SelectItem>
                    <SelectItem value="devops">DevOps</SelectItem>
                    <SelectItem value="iot">IoT</SelectItem>
                  </SelectContent>
                </Select>

                <Select value={suggestionDifficulty} onValueChange={setSuggestionDifficulty}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Difficulty" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Levels</SelectItem>
                    <SelectItem value="beginner">Beginner</SelectItem>
                    <SelectItem value="intermediate">Intermediate</SelectItem>
                    <SelectItem value="advanced">Advanced</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardContent>
          </Card>

          {suggestionsLoading ? (
            <div>Loading suggestions...</div>
          ) : suggestions?.suggestions && suggestions.suggestions.length > 0 ? (
            <div className="space-y-4">
              {suggestions.suggestions.map((suggestion: any, idx: number) => (
                <ProjectSuggestionCard
                  key={suggestion.template_id}
                  suggestion={suggestion}
                  rank={idx + 1}
                  onStartProject={handleStartProject}
                />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="py-12 text-center">
                <p className="text-muted-foreground">
                  No suggestions available. Complete your profile to get personalized recommendations.
                </p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Templates Tab */}
        <TabsContent value="templates" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Browse Project Templates</CardTitle>
              <CardDescription>
                Explore 50+ curated project ideas across different domains
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4">
                <Select value={domain} onValueChange={setDomain}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Domain" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Domains</SelectItem>
                    <SelectItem value="web_development">Web Development</SelectItem>
                    <SelectItem value="machine_learning">Machine Learning</SelectItem>
                    <SelectItem value="mobile_development">Mobile Development</SelectItem>
                    <SelectItem value="data_science">Data Science</SelectItem>
                    <SelectItem value="devops">DevOps</SelectItem>
                    <SelectItem value="iot">IoT</SelectItem>
                  </SelectContent>
                </Select>

                <Select value={difficulty} onValueChange={setDifficulty}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Difficulty" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Levels</SelectItem>
                    <SelectItem value="beginner">Beginner</SelectItem>
                    <SelectItem value="intermediate">Intermediate</SelectItem>
                    <SelectItem value="advanced">Advanced</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardContent>
          </Card>

          {templatesLoading ? (
            <div>Loading templates...</div>
          ) : templates && templates.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2">
              {templates.map((template: any) => (
                <ProjectTemplateCard
                  key={template.id}
                  template={template}
                  onUseTemplate={handleUseTemplate}
                />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="py-12 text-center">
                <p className="text-muted-foreground">
                  No templates found for selected filters.
                </p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Collaboration Tab */}
        <TabsContent value="collaboration" className="space-y-4">
          {/* Collaboration Requests Section */}
          <Card>
            <CardHeader>
              <CardTitle>Collaboration Requests</CardTitle>
              <CardDescription>
                Manage your incoming and outgoing collaboration requests
              </CardDescription>
            </CardHeader>
            <CardContent>
              {requestsLoading ? (
                <div>Loading requests...</div>
              ) : collabRequests && collabRequests.length > 0 ? (
                <div className="space-y-4">
                  {collabRequests.map((request: any) => {
                    // Determine if this is a received or sent request
                    // A received request is one where the current student is the target (student_id matches)
                    const isReceived = request.student_id === profile?.id;
                    const isPending = request.status === 'pending';
                    
                    return (
                      <div key={request.id} className="border rounded-lg p-4">
                        <div className="flex justify-between items-start">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <Badge variant={
                                request.status === 'pending' ? 'default' :
                                request.status === 'accepted' ? 'secondary' :
                                'outline'
                              }>
                                {request.status}
                              </Badge>
                              <Badge variant="outline">
                                {isReceived ? 'Received' : 'Sent'}
                              </Badge>
                            </div>
                            <h4 className="font-semibold">{request.project_title}</h4>
                            <p className="text-sm text-muted-foreground mt-1">
                              {isReceived ? 'From' : 'To'}: {request.student_name || 'Unknown'}
                            </p>
                            {request.message && (
                              <p className="text-sm mt-2 text-muted-foreground italic">
                                &ldquo;{request.message}&rdquo;
                              </p>
                            )}
                            <p className="text-xs text-muted-foreground mt-2">
                              {new Date(request.created_at).toLocaleDateString()}
                            </p>
                          </div>
                          
                          {/* Action buttons for received pending requests */}
                          {isReceived && isPending && (
                            <div className="flex gap-2 ml-4">
                              <Button
                                size="sm"
                                onClick={() => updateRequestStatus.mutate({ 
                                  requestId: request.id, 
                                  status: 'accepted' 
                                })}
                                disabled={updateRequestStatus.isPending}
                              >
                                Accept
                              </Button>
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => updateRequestStatus.mutate({ 
                                  requestId: request.id, 
                                  status: 'declined' 
                                })}
                                disabled={updateRequestStatus.isPending}
                              >
                                Decline
                              </Button>
                            </div>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <p className="text-muted-foreground text-center py-4">
                  No collaboration requests yet
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Find Collaboration Partners</CardTitle>
              <CardDescription>
                Connect with peers who have complementary skills
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Select value={selectedProjectId} onValueChange={setSelectedProjectId}>
                <SelectTrigger>
                  <SelectValue placeholder="Select a project to find collaborators" />
                </SelectTrigger>
                <SelectContent>
                  {projects.map((project) => (
                    <SelectItem key={project.id} value={project.id}>
                      {project.title}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </CardContent>
          </Card>

          {selectedProjectId && (
            matchesLoading ? (
              <div>Finding matches...</div>
            ) : matches?.matches && matches.matches.length > 0 ? (
              <div className="grid gap-4 md:grid-cols-2">
                {matches.matches.map((match: any) => (
                  <CollaborationMatchCard
                    key={match.student_id}
                    match={match}
                    projectTitle={matches.project_title}
                    onSendRequest={handleSendRequest}
                  />
                ))}
              </div>
            ) : (
              <Card>
                <CardContent className="py-12 text-center">
                  <p className="text-muted-foreground">
                    No collaboration matches found for this project.
                  </p>
                </CardContent>
              </Card>
            )
          )}
        </TabsContent>
      </Tabs>

      {/* Project Creation Dialog */}
      <Dialog open={showProjectDialog} onOpenChange={setShowProjectDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create Project from Template</DialogTitle>
            <DialogDescription>
              Customize the template and add it to your projects
            </DialogDescription>
          </DialogHeader>
          <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
              <FormField
                control={form.control}
                name="title"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Title</FormLabel>
                    <FormControl>
                      <Input {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="description"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Description</FormLabel>
                    <FormControl>
                      <textarea
                        className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="tech_stack"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Tech Stack</FormLabel>
                    <FormControl>
                      <Input {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <DialogFooter>
                <Button type="button" variant="outline" onClick={() => setShowProjectDialog(false)}>
                  Cancel
                </Button>
                <Button type="submit" disabled={addMutation.isPending}>
                  {addMutation.isPending ? "Creating..." : "Create Project"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>

      {/* Collaboration Request Dialog */}
      <Dialog open={showCollabDialog} onOpenChange={setShowCollabDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Send Collaboration Request</DialogTitle>
            <DialogDescription>
              Send a message to {selectedMatch?.student_name}
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium">Message</label>
              <textarea
                className="flex min-h-[100px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm mt-2"
                placeholder="Hi! I'd love to collaborate on this project. I have experience with React and you're strong in backend. Let's build this together!"
                value={collabMessage}
                onChange={(e) => setCollabMessage(e.target.value)}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowCollabDialog(false)}>
              Cancel
            </Button>
            <Button
              onClick={() => {
                if (selectedProjectId && selectedMatch && collabMessage) {
                  sendCollabRequest.mutate({
                    projectId: selectedProjectId,
                    targetStudentId: selectedMatch.student_id,
                    message: collabMessage
                  });
                }
              }}
              disabled={!collabMessage || sendCollabRequest.isPending}
            >
              {sendCollabRequest.isPending ? "Sending..." : "Send Request"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
