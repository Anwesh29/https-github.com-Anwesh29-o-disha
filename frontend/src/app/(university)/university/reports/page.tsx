"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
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
import { FileText, FileSpreadsheet, Download, Loader2 } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

type ReportType = "overview" | "department" | "at-risk" | "trends";
type ReportFormat = "pdf" | "excel";

export default function ReportsPage() {
  const [activeTab, setActiveTab] = useState<"quick-export" | "custom-builder">("quick-export");
  const [reportType, setReportType] = useState<ReportType>("overview");
  const [format, setFormat] = useState<ReportFormat>("pdf");
  const [department, setDepartment] = useState<string>("");
  const [includeStudentList, setIncludeStudentList] = useState(false);
  const { toast } = useToast();

  const generateReportMutation = useMutation({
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
      // Create download link
      const url = window.URL.createObjectURL(new Blob([blob]));
      const link = document.createElement("a");
      link.href = url;
      
      // Generate filename
      const date = new Date().toISOString().split("T")[0];
      const extension = config.format === "pdf" ? "pdf" : "xlsx";
      const filename = `university_${config.report_type}_report_${date}.${extension}`;
      
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      toast({
        title: "Report Generated",
        description: `${filename} has been downloaded successfully`,
      });
    },
    onError: (error: any) => {
      toast({
        title: "Error",
        description: error.response?.data?.message || "Failed to generate report",
        variant: "destructive",
      });
    },
  });

  const handleGenerateReport = () => {
    const config: any = {
      report_type: reportType,
      format,
    };

    if (reportType === "department" && department) {
      config.department = department;
    }

    if ((reportType === "overview" || reportType === "department") && includeStudentList) {
      config.include_student_list = true;
    }

    generateReportMutation.mutate(config);
  };

  // Mock departments - should come from API
  const departments = ["CSE", "ECE", "Mechanical", "Civil", "EEE"];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Reports</h1>
        <p className="text-muted-foreground mt-1">
          Generate and export analytics reports
        </p>
      </div>

      {/* Tabs */}
      <Tabs value={activeTab} onValueChange={(v: any) => setActiveTab(v)}>
        <TabsList className="grid w-full max-w-md grid-cols-2">
          <TabsTrigger value="quick-export">Quick Export</TabsTrigger>
          <TabsTrigger value="custom-builder">Custom Builder</TabsTrigger>
        </TabsList>

        {/* Quick Export Tab */}
        <TabsContent value="quick-export" className="space-y-6 mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Generate Standard Reports</CardTitle>
              <p className="text-sm text-muted-foreground">
                Select a report type and format to generate
              </p>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Report Type Selection */}
              <div className="space-y-3">
                <Label>Report Type</Label>
                <RadioGroup value={reportType} onValueChange={(v: ReportType) => setReportType(v)}>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Card
                      className={`cursor-pointer transition-colors ${
                        reportType === "overview" ? "border-primary bg-primary/5" : ""
                      }`}
                      onClick={() => setReportType("overview")}
                    >
                      <CardContent className="p-4 flex items-start gap-3">
                        <RadioGroupItem value="overview" id="overview" />
                        <div>
                          <Label htmlFor="overview" className="cursor-pointer font-semibold">
                            Overview Report
                          </Label>
                          <p className="text-xs text-muted-foreground mt-1">
                            Executive summary with key metrics, trends, and insights
                          </p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card
                      className={`cursor-pointer transition-colors ${
                        reportType === "department" ? "border-primary bg-primary/5" : ""
                      }`}
                      onClick={() => setReportType("department")}
                    >
                      <CardContent className="p-4 flex items-start gap-3">
                        <RadioGroupItem value="department" id="department" />
                        <div className="flex-1">
                          <Label htmlFor="department" className="cursor-pointer font-semibold">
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
                        reportType === "at-risk" ? "border-primary bg-primary/5" : ""
                      }`}
                      onClick={() => setReportType("at-risk")}
                    >
                      <CardContent className="p-4 flex items-start gap-3">
                        <RadioGroupItem value="at-risk" id="at-risk" />
                        <div>
                          <Label htmlFor="at-risk" className="cursor-pointer font-semibold">
                            At-Risk Students Report
                          </Label>
                          <p className="text-xs text-muted-foreground mt-1">
                            Intervention plan for at-risk students
                          </p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card
                      className={`cursor-pointer transition-colors ${
                        reportType === "trends" ? "border-primary bg-primary/5" : ""
                      }`}
                      onClick={() => setReportType("trends")}
                    >
                      <CardContent className="p-4 flex items-start gap-3">
                        <RadioGroupItem value="trends" id="trends" />
                        <div>
                          <Label htmlFor="trends" className="cursor-pointer font-semibold">
                            Year-over-Year Trends
                          </Label>
                          <p className="text-xs text-muted-foreground mt-1">
                            Historical comparison and trend analysis
                          </p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </RadioGroup>
              </div>

              {/* Department Selection (conditional) */}
              {reportType === "department" && (
                <div className="space-y-2">
                  <Label>Select Department</Label>
                  <Select value={department} onValueChange={setDepartment}>
                    <SelectTrigger>
                      <SelectValue placeholder="Choose a department" />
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

              {/* Format Selection */}
              <div className="space-y-3">
                <Label>Export Format</Label>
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

              {/* Additional Options */}
              {(reportType === "overview" || reportType === "department") && (
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="include-students"
                    checked={includeStudentList}
                    onCheckedChange={(checked) => setIncludeStudentList(checked as boolean)}
                  />
                  <Label
                    htmlFor="include-students"
                    className="text-sm cursor-pointer"
                  >
                    Include detailed student list
                  </Label>
                </div>
              )}

              {/* Generate Button */}
              <Button
                onClick={handleGenerateReport}
                disabled={generateReportMutation.isPending || (reportType === "department" && !department)}
                className="w-full"
              >
                {generateReportMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Generating Report...
                  </>
                ) : (
                  <>
                    <Download className="mr-2 h-4 w-4" />
                    Generate Report
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Custom Builder Tab */}
        <TabsContent value="custom-builder" className="space-y-6 mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Custom Report Builder</CardTitle>
              <p className="text-sm text-muted-foreground">
                Advanced drag-and-drop builder coming soon
              </p>
            </CardHeader>
            <CardContent className="py-12 text-center">
              <div className="space-y-4">
                <FileText className="h-16 w-16 mx-auto text-muted-foreground" />
                <div>
                  <h3 className="font-semibold text-lg">Custom Report Builder</h3>
                  <p className="text-sm text-muted-foreground mt-2">
                    Create custom reports with drag-and-drop metrics, charts, and filters.
                    This feature is currently under development.
                  </p>
                </div>
                <Button variant="outline" disabled>
                  Coming Soon
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Recent Reports Section */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Reports</CardTitle>
          <p className="text-sm text-muted-foreground">
            Your recently generated reports
          </p>
        </CardHeader>
        <CardContent className="py-8 text-center">
          <p className="text-muted-foreground">
            Report history tracking coming soon. Generated reports will appear here.
          </p>
        </CardContent>
      </Card>

      {/* Scheduled Reports Section */}
      <Card>
        <CardHeader>
          <CardTitle>Scheduled Reports</CardTitle>
          <p className="text-sm text-muted-foreground">
            Set up automatic report generation
          </p>
        </CardHeader>
        <CardContent className="py-8 text-center">
          <p className="text-muted-foreground mb-4">
            Schedule weekly or monthly reports to be automatically generated and sent to your email.
          </p>
          <Button variant="outline" disabled>
            Schedule Report (Coming Soon)
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

