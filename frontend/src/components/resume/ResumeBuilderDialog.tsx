"use client"

import { useState } from "react"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { useMutation } from "@tanstack/react-query"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import { useToast } from "@/hooks/use-toast"
import { FileText, Sparkles, CheckCircle } from "lucide-react"
import api from "@/lib/api"

const builderSchema = z.object({
  template_name: z.enum(["modern", "classic", "minimal"]),
  version_name: z.string().min(1, "Version name is required").max(100),
  version_type: z.enum(["technical", "research", "startup", "general", "custom"]),
  auto_generate_summary: z.boolean().default(true),
})

type BuilderFormData = z.infer<typeof builderSchema>

interface Template {
  id: string
  name: string
  description: string
}

const templates: Template[] = [
  {
    id: "modern",
    name: "Modern",
    description: "Clean, ATS-friendly design with modern fonts and layout"
  },
  {
    id: "classic",
    name: "Classic",
    description: "Traditional format with serif fonts, ideal for formal roles"
  },
  {
    id: "minimal",
    name: "Minimal",
    description: "Ultra-clean, minimalist design for tech and startup roles"
  }
]

interface ResumeBuilderDialogProps {
  open: boolean
  onClose: () => void
  onSuccess: (versionId: string) => void
}

export function ResumeBuilderDialog({ open, onClose, onSuccess }: ResumeBuilderDialogProps) {
  const { toast } = useToast()
  const [selectedTemplate, setSelectedTemplate] = useState<string>("modern")
  const [currentStep, setCurrentStep] = useState<1 | 2>(1)

  const form = useForm<BuilderFormData>({
    resolver: zodResolver(builderSchema),
    defaultValues: {
      template_name: "modern",
      version_type: "general",
      version_name: "",
      auto_generate_summary: true,
    },
  })

  const buildResumeMutation = useMutation({
    mutationFn: async (data: BuilderFormData) => {
      const response = await api.post("/api/students/me/resume/build", data)
      return response.data
    },
    onSuccess: (data) => {
      toast({
        title: "Success!",
        description: "Your resume has been generated successfully",
      })
      onSuccess(data.resume_version_id)
      handleClose()
    },
    onError: (error: any) => {
      toast({
        title: "Error",
        description: error.response?.data?.detail || "Failed to generate resume",
        variant: "destructive",
      })
    },
  })

  const handleClose = () => {
    form.reset()
    setCurrentStep(1)
    setSelectedTemplate("modern")
    onClose()
  }

  const onSubmit = (data: BuilderFormData) => {
    buildResumeMutation.mutate(data)
  }

  const handleNext = () => {
    if (currentStep === 1) {
      form.setValue("template_name", selectedTemplate as any)
      setCurrentStep(2)
    }
  }

  const handleBack = () => {
    if (currentStep === 2) {
      setCurrentStep(1)
    }
  }

  return (
    <Dialog open={open} onOpenChange={handleClose}>
      <DialogContent className="sm:max-w-[600px]">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-yellow-500" />
            Build New Resume
          </DialogTitle>
          <DialogDescription>
            Generate a professional ATS-friendly resume from your profile
          </DialogDescription>
        </DialogHeader>

        {/* Progress Indicator */}
        <div className="flex items-center justify-center gap-2 mb-4">
          <div className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${
            currentStep >= 1 ? "border-primary bg-primary text-white" : "border-gray-300"
          }`}>
            {currentStep > 1 ? <CheckCircle className="h-5 w-5" /> : "1"}
          </div>
          <div className={`h-0.5 w-16 ${currentStep >= 2 ? "bg-primary" : "bg-gray-300"}`} />
          <div className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${
            currentStep >= 2 ? "border-primary bg-primary text-white" : "border-gray-300"
          }`}>
            2
          </div>
        </div>

        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
            {/* Step 1: Template Selection */}
            {currentStep === 1 && (
              <div className="space-y-4">
                <h3 className="text-sm font-semibold">Step 1: Choose a Template</h3>
                <div className="grid grid-cols-1 gap-4">
                  {templates.map((template) => (
                    <div
                      key={template.id}
                      onClick={() => setSelectedTemplate(template.id)}
                      className={`p-4 border-2 rounded-lg cursor-pointer transition-all ${
                        selectedTemplate === template.id
                          ? "border-primary bg-primary/5"
                          : "border-gray-200 hover:border-gray-300"
                      }`}
                    >
                      <div className="flex items-start gap-3">
                        <FileText className={`h-6 w-6 flex-shrink-0 ${
                          selectedTemplate === template.id ? "text-primary" : "text-gray-400"
                        }`} />
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-1">
                            <h4 className="font-semibold">{template.name}</h4>
                            {selectedTemplate === template.id && (
                              <CheckCircle className="h-5 w-5 text-primary" />
                            )}
                          </div>
                          <p className="text-sm text-muted-foreground">{template.description}</p>
                          <div className="mt-2">
                            <span className="inline-block px-2 py-1 text-xs bg-green-100 text-green-800 rounded">
                              ATS-Optimized
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="flex justify-end">
                  <Button type="button" onClick={handleNext}>
                    Next
                  </Button>
                </div>
              </div>
            )}

            {/* Step 2: Customization */}
            {currentStep === 2 && (
              <div className="space-y-4">
                <h3 className="text-sm font-semibold">Step 2: Customize Your Resume</h3>

                <FormField
                  control={form.control}
                  name="version_name"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Version Name</FormLabel>
                      <FormControl>
                        <Input placeholder="e.g., Software Engineer Resume" {...field} />
                      </FormControl>
                      <FormDescription>
                        Give this resume version a descriptive name
                      </FormDescription>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="version_type"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Resume Type</FormLabel>
                      <Select onValueChange={field.onChange} defaultValue={field.value}>
                        <FormControl>
                          <SelectTrigger>
                            <SelectValue placeholder="Select resume type" />
                          </SelectTrigger>
                        </FormControl>
                        <SelectContent>
                          <SelectItem value="technical">Technical</SelectItem>
                          <SelectItem value="research">Research</SelectItem>
                          <SelectItem value="startup">Startup</SelectItem>
                          <SelectItem value="general">General</SelectItem>
                          <SelectItem value="custom">Custom</SelectItem>
                        </SelectContent>
                      </Select>
                      <FormDescription>
                        Choose the type that best matches your target roles
                      </FormDescription>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="auto_generate_summary"
                  render={({ field }) => (
                    <FormItem className="flex flex-row items-start space-x-3 space-y-0 rounded-md border p-4">
                      <FormControl>
                        <Checkbox
                          checked={field.value}
                          onCheckedChange={field.onChange}
                        />
                      </FormControl>
                      <div className="space-y-1 leading-none">
                        <FormLabel>
                          Auto-generate professional summary
                        </FormLabel>
                        <FormDescription>
                          We'll create a tailored summary based on your profile
                        </FormDescription>
                      </div>
                    </FormItem>
                  )}
                />

                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <p className="text-sm text-blue-800">
                    <strong>Template:</strong> {templates.find(t => t.id === selectedTemplate)?.name}
                  </p>
                  <p className="text-xs text-blue-600 mt-1">
                    Your resume will be populated with data from your profile
                  </p>
                </div>

                <div className="flex justify-between gap-2">
                  <Button type="button" variant="outline" onClick={handleBack}>
                    Back
                  </Button>
                  <Button
                    type="submit"
                    disabled={buildResumeMutation.isPending}
                  >
                    {buildResumeMutation.isPending ? (
                      <>
                        <span className="animate-spin mr-2">⏳</span>
                        Generating...
                      </>
                    ) : (
                      "Generate Resume"
                    )}
                  </Button>
                </div>
              </div>
            )}
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  )
}

