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
import { useToast } from "@/hooks/use-toast";
import { Plus, Trash2, Edit2, ExternalLink, CheckCircle } from "lucide-react";

const certificationSchema = z.object({
  certification_name: z.string().min(1, "Certification name is required"),
  issuing_organization: z.string().min(1, "Issuing organization is required"),
  issue_date: z.string().min(1, "Issue date is required"),
  expiry_date: z.string().optional(),
  credential_id: z.string().optional(),
  credential_url: z.string().url("Invalid URL").optional().or(z.literal("")),
  description: z.string().optional(),
});

type CertificationFormValues = z.infer<typeof certificationSchema>;

interface Certification extends CertificationFormValues {
  id: string;
  student_id: string;
  verified: boolean;
  created_at: string;
  updated_at: string;
}

interface StudentProfile {
  certifications: Certification[];
}

export default function CertificationsPage() {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [isAddingCert, setIsAddingCert] = useState(false);
  const [editingCert, setEditingCert] = useState<Certification | null>(null);

  const { data: profile, isLoading } = useQuery({
    queryKey: ["student-profile"],
    queryFn: async () => {
      const response = await api.get<StudentProfile>(
        "/api/students/me/profile"
      );
      return response.data;
    },
  });

  const form = useForm<CertificationFormValues>({
    resolver: zodResolver(certificationSchema),
    defaultValues: {
      certification_name: "",
      issuing_organization: "",
      issue_date: "",
      expiry_date: "",
      credential_id: "",
      credential_url: "",
      description: "",
    },
  });

  const addMutation = useMutation({
    mutationFn: async (data: CertificationFormValues) => {
      const response = await api.post("/api/students/me/certifications", data);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["student-profile"] });
      toast({
        title: "Success",
        description: "Certification added successfully",
      });
      form.reset();
      setIsAddingCert(false);
    },
    onError: (error) => {
      toast({
        title: "Error",
        description: handleApiError(error),
        variant: "destructive",
      });
    },
  });

  const updateMutation = useMutation({
    mutationFn: async ({
      id,
      data,
    }: {
      id: string;
      data: CertificationFormValues;
    }) => {
      const response = await api.put(
        `/api/students/me/certifications/${id}`,
        data
      );
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["student-profile"] });
      toast({
        title: "Success",
        description: "Certification updated successfully",
      });
      form.reset();
      setEditingCert(null);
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
    mutationFn: async (certId: string) => {
      await api.delete(`/api/students/me/certifications/${certId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["student-profile"] });
      toast({
        title: "Success",
        description: "Certification deleted successfully",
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

  const onSubmit = (data: CertificationFormValues) => {
    if (editingCert) {
      updateMutation.mutate({ id: editingCert.id, data });
    } else {
      addMutation.mutate(data);
    }
  };

  const handleEdit = (cert: Certification) => {
    setEditingCert(cert);
    setIsAddingCert(false);
    form.reset({
      certification_name: cert.certification_name,
      issuing_organization: cert.issuing_organization,
      issue_date: cert.issue_date,
      expiry_date: cert.expiry_date || "",
      credential_id: cert.credential_id || "",
      credential_url: cert.credential_url || "",
      description: cert.description || "",
    });
  };

  const handleCancel = () => {
    setIsAddingCert(false);
    setEditingCert(null);
    form.reset();
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  const certifications = profile?.certifications || [];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">My Certifications</h1>
          <p className="text-muted-foreground">
            Manage your professional certifications and credentials
          </p>
        </div>
        <Button
          onClick={() => {
            setIsAddingCert(!isAddingCert);
            setEditingCert(null);
            form.reset();
          }}
        >
          <Plus className="mr-2 h-4 w-4" />
          Add Certification
        </Button>
      </div>

      {(isAddingCert || editingCert) && (
        <Card>
          <CardHeader>
            <CardTitle>
              {editingCert ? "Edit Certification" : "Add New Certification"}
            </CardTitle>
            <CardDescription>
              {editingCert
                ? "Update your certification details"
                : "Add a certification to your profile"}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Form {...form}>
              <form
                onSubmit={form.handleSubmit(onSubmit)}
                className="space-y-4"
              >
                <FormField
                  control={form.control}
                  name="certification_name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Certification Name</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="e.g., AWS Certified Solutions Architect"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="issuing_organization"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Issuing Organization</FormLabel>
                      <FormControl>
                        <Input placeholder="e.g., Amazon Web Services" {...field} />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <div className="grid grid-cols-2 gap-4">
                  <FormField
                    control={form.control}
                    name="issue_date"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Issue Date</FormLabel>
                        <FormControl>
                          <Input type="date" {...field} />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />

                  <FormField
                    control={form.control}
                    name="expiry_date"
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>Expiry Date (Optional)</FormLabel>
                        <FormControl>
                          <Input type="date" {...field} />
                        </FormControl>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                </div>

                <FormField
                  control={form.control}
                  name="credential_id"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Credential ID (Optional)</FormLabel>
                      <FormControl>
                        <Input placeholder="Certificate ID or number" {...field} />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="credential_url"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Credential URL (Optional)</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="https://example.com/verify"
                          {...field}
                        />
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
                      <FormLabel>Description (Optional)</FormLabel>
                      <FormControl>
                        <textarea
                          className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm"
                          placeholder="Brief description of the certification..."
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <div className="flex gap-2">
                  <Button
                    type="submit"
                    disabled={addMutation.isPending || updateMutation.isPending}
                  >
                    {addMutation.isPending || updateMutation.isPending
                      ? editingCert
                        ? "Updating..."
                        : "Adding..."
                      : editingCert
                      ? "Update Certification"
                      : "Add Certification"}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={handleCancel}
                  >
                    Cancel
                  </Button>
                </div>
              </form>
            </Form>
          </CardContent>
        </Card>
      )}

      {certifications.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground">
              No certifications added yet. Add your first certification to get
              started!
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {certifications.map((cert) => (
            <Card key={cert.id}>
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <CardTitle className="text-lg">
                        {cert.certification_name}
                      </CardTitle>
                      {cert.verified && (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      )}
                    </div>
                    <CardDescription className="mt-1">
                      {cert.issuing_organization}
                    </CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleEdit(cert)}
                    >
                      <Edit2 className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => deleteMutation.mutate(cert.id)}
                      disabled={deleteMutation.isPending}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="text-sm">
                    <span className="text-muted-foreground">Issued: </span>
                    {new Date(cert.issue_date).toLocaleDateString()}
                  </div>
                  {cert.expiry_date && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Expires: </span>
                      {new Date(cert.expiry_date).toLocaleDateString()}
                    </div>
                  )}
                  {cert.credential_id && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">ID: </span>
                      {cert.credential_id}
                    </div>
                  )}
                  {cert.description && (
                    <p className="text-sm text-muted-foreground mt-2">
                      {cert.description}
                    </p>
                  )}
                  {cert.credential_url && (
                    <div className="mt-3">
                      <Button
                        variant="outline"
                        size="sm"
                        asChild
                      >
                        <a
                          href={cert.credential_url}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          <ExternalLink className="h-4 w-4 mr-2" />
                          View Credential
                        </a>
                      </Button>
                    </div>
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






