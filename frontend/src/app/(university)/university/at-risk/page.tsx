"use client";

import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { AtRiskStudentCard } from "@/components/university/AtRiskStudentCard";
import { BulkActionToolbar } from "@/components/university/BulkActionToolbar";
import { InterventionDialog } from "@/components/university/InterventionDialog";
import { Search, Filter } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

export default function AtRiskStudentsPage() {
  const [riskLevelFilter, setRiskLevelFilter] = useState<
    "all" | "critical" | "high" | "medium"
  >("all");
  const [departmentFilter, setDepartmentFilter] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedStudents, setSelectedStudents] = useState<Set<string>>(new Set());
  const [isInterventionDialogOpen, setIsInterventionDialogOpen] = useState(false);
  const { toast } = useToast();

  const { data, isLoading } = useQuery({
    queryKey: ["at-risk-students"],
    queryFn: async () => {
      const response = await api.get("/api/universities/me/analytics/at-risk-students");
      return response.data;
    },
  });

  // Fetch available interventions
  const { data: interventionsData } = useQuery({
    queryKey: ["interventions"],
    queryFn: async () => {
      // Mock interventions for now - replace with actual API call
      return {
        interventions: [
          {
            id: "1",
            title: "Resume Building Workshop",
            description: "Hands-on workshop to improve resume quality and presentation",
            duration: "2 weeks",
            estimated_impact: "+15% placement probability",
            priority: "high" as const,
          },
          {
            id: "2",
            title: "Technical Interview Prep",
            description: "Mock interviews and coding practice sessions",
            duration: "4 weeks",
            estimated_impact: "+20% placement probability",
            priority: "critical" as const,
          },
          {
            id: "3",
            title: "Soft Skills Training",
            description: "Communication and presentation skills development",
            duration: "3 weeks",
            estimated_impact: "+10% placement probability",
            priority: "medium" as const,
          },
          {
            id: "4",
            title: "One-on-One Counseling",
            description: "Personalized career counseling and guidance",
            duration: "Ongoing",
            estimated_impact: "+12% placement probability",
            priority: "high" as const,
          },
        ],
      };
    },
  });

  // Get unique departments
  const departments: string[] = data?.students
    ? Array.from(new Set(data.students.map((s: any) => s.branch)))
    : [];

  // Filter students
  const filteredStudents = data?.students?.filter((student: any) => {
    // Risk level filter
    if (riskLevelFilter !== "all" && student.risk_level !== riskLevelFilter) {
      return false;
    }

    // Department filter
    if (departmentFilter !== "all" && student.branch !== departmentFilter) {
      return false;
    }

    // Search filter
    if (searchQuery) {
      const studentName = (student.name || '').toLowerCase();
      const studentId = (student.student_id || '').toLowerCase();
      const query = searchQuery.toLowerCase();
      if (!studentName.includes(query) && !studentId.includes(query)) {
        return false;
      }
    }

    return true;
  }) || [];

  // Sort by risk level and placement probability
  const sortedStudents = [...filteredStudents].sort((a, b) => {
    const riskOrder = { critical: 0, high: 1, medium: 2 };
    const riskDiff = riskOrder[a.risk_level as keyof typeof riskOrder] - riskOrder[b.risk_level as keyof typeof riskOrder];
    if (riskDiff !== 0) return riskDiff;
    return a.placement_probability - b.placement_probability;
  });

  const handleSelectStudent = (studentId: string, selected: boolean) => {
    const newSelected = new Set(selectedStudents);
    if (selected) {
      newSelected.add(studentId);
    } else {
      newSelected.delete(studentId);
    }
    setSelectedStudents(newSelected);
  };

  const handleSelectAll = () => {
    if (selectedStudents.size === sortedStudents.length) {
      setSelectedStudents(new Set());
    } else {
      setSelectedStudents(new Set(sortedStudents.map((s) => s.student_id)));
    }
  };

  const handleClearSelection = () => {
    setSelectedStudents(new Set());
  };

  const handleSendEmail = () => {
    toast({
      title: "Email Feature",
      description: "Email notification feature coming soon",
    });
  };

  const handleEnrollWorkshop = () => {
    toast({
      title: "Workshop Enrollment",
      description: "Workshop enrollment feature coming soon",
    });
  };

  const handleAssignCounselor = () => {
    toast({
      title: "Assign Counselor",
      description: "Counselor assignment feature coming soon",
    });
  };

  const handleAssignIntervention = (studentId?: string) => {
    // If studentId is provided, select only that student
    if (studentId) {
      setSelectedStudents(new Set([studentId]));
    }
    setIsInterventionDialogOpen(true);
  };

  const handleExport = () => {
    // Create CSV data
    const headers = ["Name", "Branch", "Year", "CGPA", "CRS", "Placement Probability", "Risk Level"];
    const rows = Array.from(selectedStudents).map((id) => {
      const student = sortedStudents.find((s) => s.student_id === id);
      if (!student) return [];
      return [
        student.name,
        student.branch,
        student.year,
        student.cgpa,
        student.crs,
        (student.placement_probability * 100).toFixed(1) + "%",
        student.risk_level,
      ];
    });

    const csv = [headers, ...rows].map((row) => row.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `at-risk-students-${new Date().toISOString().split("T")[0]}.csv`;
    link.click();

    toast({
      title: "Export Successful",
      description: `Exported ${selectedStudents.size} students to CSV`,
    });
  };

  const clearFilters = () => {
    setRiskLevelFilter("all");
    setDepartmentFilter("all");
    setSearchQuery("");
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-96" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-3xl font-bold text-foreground">At-Risk Students</h1>
          <Badge variant="destructive" className="text-lg">
            {data?.total_at_risk || 0}
          </Badge>
        </div>
        <p className="text-muted-foreground mt-1">
          Students with placement probability &lt;50% requiring intervention
        </p>
      </div>

      {/* Filters Section */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Filter className="h-5 w-5" />
            Filters
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Risk Level Tabs */}
          <div>
            <label className="text-sm font-medium mb-2 block">Risk Level</label>
            <Tabs value={riskLevelFilter} onValueChange={(v: any) => setRiskLevelFilter(v)}>
              <TabsList className="grid w-full grid-cols-4">
                <TabsTrigger value="all">All</TabsTrigger>
                <TabsTrigger value="critical">Critical (&lt;30%)</TabsTrigger>
                <TabsTrigger value="high">High (30-40%)</TabsTrigger>
                <TabsTrigger value="medium">Medium (40-50%)</TabsTrigger>
              </TabsList>
            </Tabs>
          </div>

          {/* Department and Search */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Department</label>
              <Select value={departmentFilter} onValueChange={setDepartmentFilter}>
                <SelectTrigger>
                  <SelectValue placeholder="All Departments" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Departments</SelectItem>
                  {departments.map((dept: string) => (
                    <SelectItem key={dept} value={dept}>
                      {dept}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="md:col-span-2">
              <label className="text-sm font-medium mb-2 block">Search</label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search by name or student ID..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
          </div>

          {/* Filter Actions */}
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={clearFilters}>
              Clear Filters
            </Button>
            {sortedStudents.length > 0 && (
              <Button variant="outline" size="sm" onClick={handleSelectAll}>
                {selectedStudents.size === sortedStudents.length
                  ? "Deselect All"
                  : "Select All"}
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Results Summary */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Showing {sortedStudents.length} of {data?.total_at_risk || 0} at-risk students
        </p>
        {selectedStudents.size > 0 && (
          <Badge variant="secondary">{selectedStudents.size} selected</Badge>
        )}
      </div>

      {/* Student Cards */}
      {sortedStudents.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sortedStudents.map((student) => (
            <AtRiskStudentCard
              key={student.student_id}
              student={student}
              selected={selectedStudents.has(student.student_id)}
              onSelect={handleSelectStudent}
              onAssignIntervention={handleAssignIntervention}
              onSendEmail={handleSendEmail}
            />
          ))}
        </div>
      ) : (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground">
              No students match the selected filters
            </p>
          </CardContent>
        </Card>
      )}

      {/* Bulk Actions Toolbar */}
      {selectedStudents.size > 0 && (
        <BulkActionToolbar
          selectedCount={selectedStudents.size}
          onSendEmail={handleSendEmail}
          onEnrollWorkshop={handleEnrollWorkshop}
          onAssignCounselor={handleAssignCounselor}
          onAssignIntervention={() => handleAssignIntervention()}
          onExport={handleExport}
          onClearSelection={handleClearSelection}
        />
      )}

      {/* Intervention Dialog */}
      <InterventionDialog
        isOpen={isInterventionDialogOpen}
        onClose={() => {
          setIsInterventionDialogOpen(false);
        }}
        students={Array.from(selectedStudents).map((id) => {
          const student = sortedStudents.find((s) => s.student_id === id);
          return {
            student_id: id,
            name: student?.name || `Student ${id}`,
            branch: student?.branch || "Unknown",
          };
        })}
        interventions={interventionsData?.interventions || []}
      />
    </div>
  );
}

