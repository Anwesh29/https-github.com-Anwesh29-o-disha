"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Card, CardContent } from "@/components/ui/card";
import { FileText, FileSpreadsheet, Loader2, Download } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

type ReportType = "overview" | "department" | "at-risk" | "trends";
type ReportFormat = "pdf" | "excel";

interface ExportReportDialogProps {
  isOpen: boolean;
  onClose: () => void;
}

export function ExportReportDialog({ isOpen, onClose }: ExportReportDialogProps) {
  const [reportType, setReportType] = useState<ReportType>("overview");
  const [format, setFormat] = useState<ReportFormat>("pdf");
  const [department, setDepartment] = useState<string>("");
  const [includeStudentList, setIncludeStudentList] = useState(false);
  const { toast } = useToast();

  const generateMutation = useMutation({
    mutationFn: async (config: {
      report_type: ReportType;
      format: ReportFormat;
      department?: string;
      include_student_list?: boolean;
    }) => {
      const response = await api.post(
        "/api/universities/me/reports/generate",
        config,
        { responseType: "blob" }
      );
      return { blob: response.data, config };
    },
    onSuccess: ({ blob, config }) => {
      // Download file
      const url = window.URL.createObjectURL(new Blob([blob]));
      const link = document.createElement("a");
      link.href = url;
      
      const date = new Date().toISOString().split("T")[0];
      const extension = config.format === "pdf" ? "pdf" : "xlsx";
      const filename = `university_${config.report_type}_report_${date}.${extension}`;
      
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      toast({
        title: "Report Downloaded",
        description: filename,
      });

      handleClose();
    },
    onError: (error: any) => {
      toast({
        title: "Error",
        description: error.response?.data?.message || "Failed to generate report",
        variant: "destructive",
      });
    },
  });

  const handleGenerate = () => {
    const config: any = {
      report_type: reportType,
      format,
    };

    if (reportType === "department") {
      if (!department) {
        toast({
          title: "Department Required",
          description: "Please select a department",
          variant: "destructive",
        });
        return;
      }
      config.department = department;
    }

    if (includeStudentList) {
      config.include_student_list = true;
    }

    generateMutation.mutate(config);
  };

  const handleClose = () => {
    setReportType("overview");
    setFormat("pdf");
    setDepartment("");
    setIncludeStudentList(false);
    onClose();
  };

  // Mock departments
  const departments = ["CSE", "ECE", "Mechanical", "Civil", "EEE"];

  return (
    <Dialog open={isOpen} onOpenChange={handleClose}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Generate Report</DialogTitle>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* Report Type */}
          <div className="space-y-3">
            <Label>Report Type</Label>
            <RadioGroup value={reportType} onValueChange={(v: ReportType) => setReportType(v)}>
              <div className="grid grid-cols-1 gap-3">
                <Card
                  className={`cursor-pointer transition-colors ${
                    reportType === "overview" ? "border-primary" : ""
                  }`}
                  onClick={() => setReportType("overview")}
                >
                  <CardContent className="p-4 flex items-start gap-3">
                    <RadioGroupItem value="overview" id="overview" className="mt-1" />
                    <div>
                      <Label htmlFor="overview" className="cursor-pointer font-medium">
                        <FileText className="inline h-4 w-4 mr-2" />
                        Overview Report
                      </Label>
                      <p className="text-xs text-muted-foreground mt-1">
                        Executive summary with key metrics and insights
                      </p>
                    </div>
                  </CardContent>
                </Card>

                <Card
                  className={`cursor-pointer transition-colors ${
                    reportType === "department" ? "border-primary" : ""
                  }`}
                  onClick={() => setReportType("department")}
                >
                  <CardContent className="p-4 flex items-start gap-3">
                    <RadioGroupItem value="department" id="department" className="mt-1" />
                    <div>
                      <Label htmlFor="department" className="cursor-pointer font-medium">
                        <FileText className="inline h-4 w-4 mr-2" />
                        Department Report
                      </Label>
                      <p className="text-xs text-muted-foreground mt-1">
                        Detailed department analysis
                      </p>
                    </div>
                  </CardContent>
                </Card>

                <Card
                  className={`cursor-pointer transition-colors ${
                    reportType === "at-risk" ? "border-primary" : ""
                  }`}
                  onClick={() => setReportType("at-risk")}
                >
                  <CardContent className="p-4 flex items-start gap-3">
                    <RadioGroupItem value="at-risk" id="at-risk" className="mt-1" />
                    <div>
                      <Label htmlFor="at-risk" className="cursor-pointer font-medium">
                        <FileText className="inline h-4 w-4 mr-2" />
                        At-Risk Students Report
                      </Label>
                      <p className="text-xs text-muted-foreground mt-1">
                        Students requiring intervention
                      </p>
                    </div>
                  </CardContent>
                </Card>

                <Card
                  className={`cursor-pointer transition-colors ${
                    reportType === "trends" ? "border-primary" : ""
                  }`}
                  onClick={() => setReportType("trends")}
                >
                  <CardContent className="p-4 flex items-start gap-3">
                    <RadioGroupItem value="trends" id="trends" className="mt-1" />
                    <div>
                      <Label htmlFor="trends" className="cursor-pointer font-medium">
                        <FileText className="inline h-4 w-4 mr-2" />
                        Year-over-Year Trends
                      </Label>
                      <p className="text-xs text-muted-foreground mt-1">
                        Historical comparison
                      </p>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </RadioGroup>
          </div>

          {/* Department Selection */}
          {reportType === "department" && (
            <div className="space-y-2">
              <Label>Department</Label>
              <Select value={department} onValueChange={setDepartment}>
                <SelectTrigger>
                  <SelectValue placeholder="Select department" />
                </SelectTrigger>
                <SelectContent>
                  {departments.map((dept) => (
                    <SelectItem key={dept} value={dept}>
                      {dept}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          )}

          {/* Format */}
          <div className="space-y-3">
            <Label>Format</Label>
            <RadioGroup
              value={format}
              onValueChange={(v: ReportFormat) => setFormat(v)}
              className="flex gap-4"
            >
              <div className="flex items-center gap-2">
                <RadioGroupItem value="pdf" id="pdf" />
                <Label htmlFor="pdf" className="cursor-pointer flex items-center gap-2">
                  <FileText className="h-4 w-4" />
                  PDF
                </Label>
              </div>
              <div className="flex items-center gap-2">
                <RadioGroupItem value="excel" id="excel" />
                <Label htmlFor="excel" className="cursor-pointer flex items-center gap-2">
                  <FileSpreadsheet className="h-4 w-4" />
                  Excel
                </Label>
              </div>
            </RadioGroup>
          </div>

          {/* Options */}
          {(reportType === "overview" || reportType === "department") && (
            <div className="flex items-center space-x-2">
              <Checkbox
                id="include-list"
                checked={includeStudentList}
                onCheckedChange={(checked) => setIncludeStudentList(checked as boolean)}
              />
              <Label htmlFor="include-list" className="text-sm cursor-pointer">
                Include student list
              </Label>
            </div>
          )}

          {/* Preview */}
          <div className="p-4 border rounded-lg bg-muted/50">
            <h4 className="font-semibold text-sm mb-2">Preview</h4>
            <div className="space-y-1 text-sm text-muted-foreground">
              <p>Report: {reportType.charAt(0).toUpperCase() + reportType.slice(1)}</p>
              <p>Format: {format.toUpperCase()}</p>
              {reportType === "department" && department && <p>Department: {department}</p>}
              {includeStudentList && <p>Includes student list</p>}
            </div>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={handleClose} disabled={generateMutation.isPending}>
            Cancel
          </Button>
          <Button onClick={handleGenerate} disabled={generateMutation.isPending}>
            {generateMutation.isPending ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <Download className="mr-2 h-4 w-4" />
                Generate & Download
              </>
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

