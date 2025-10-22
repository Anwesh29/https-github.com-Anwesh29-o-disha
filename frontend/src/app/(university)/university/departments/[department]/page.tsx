"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { ArrowLeft, TrendingUp, TrendingDown, AlertCircle } from "lucide-react";
import Link from "next/link";
import { MetricsCard } from "@/components/university/MetricsCard";

export default function DepartmentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const department = decodeURIComponent(params.department as string);
  const [riskFilter, setRiskFilter] = useState<"all" | "at-risk">("all");

  const { data, isLoading } = useQuery({
    queryKey: ["department-analytics", department],
    queryFn: async () => {
      const response = await api.get(
        `/api/universities/me/analytics/department/${encodeURIComponent(department)}`
      );
      return response.data;
    },
  });

  // Fetch college-level overview for placement comparison
  const { data: overviewData } = useQuery({
    queryKey: ["university-overview"],
    queryFn: async () => {
      const response = await api.get("/api/universities/me/analytics/overview");
      return response.data;
    },
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
      </div>
    );
  }

  if (!data) {
    return <div>Department not found</div>;
  }

  // Calculate comparison to college average
  const collegePlacementRate = overviewData?.placement_rate ?? data.placement_rate;
  const placementDiff = data.placement_rate - collegePlacementRate;

  // Filter students
  const filteredStudents =
    riskFilter === "at-risk"
      ? data.students?.filter((s: any) => s.at_risk) || []
      : data.students || [];

  return (
    <div className="space-y-6">
      {/* Breadcrumb and Header */}
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <Link href="/university/dashboard">Dashboard</Link>
        <span>/</span>
        <Link href="/university/departments">Departments</Link>
        <span>/</span>
        <span className="text-foreground">{department}</span>
      </div>

      <div className="flex items-center gap-4">
        <Button variant="ghost" size="sm" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back
        </Button>
        <h1 className="text-3xl font-bold text-foreground">{department}</h1>
      </div>

      {/* Department Overview Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricsCard
          title="Total Students"
          value={data.student_count}
          icon={TrendingUp}
          color="blue"
        />
        <MetricsCard
          title="Placement Rate"
          value={`${data.placement_rate.toFixed(1)}%`}
          icon={placementDiff >= 0 ? TrendingUp : TrendingDown}
          color={data.placement_rate >= 60 ? "green" : data.placement_rate >= 45 ? "yellow" : "red"}
          subtitle={`${placementDiff >= 0 ? "+" : ""}${placementDiff.toFixed(1)}% vs college avg`}
        />
        <MetricsCard
          title="Average CTC"
          value={`₹${data.avg_ctc.toFixed(1)} LPA`}
          icon={TrendingUp}
          color="green"
        />
        <MetricsCard
          title="Average CRS"
          value={data.avg_crs.toFixed(0)}
          icon={TrendingUp}
          color="blue"
        />
      </div>

      {/* Top Skills Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Top Skills in {department}</CardTitle>
          <p className="text-sm text-muted-foreground">
            Most common skills and average proficiency
          </p>
        </CardHeader>
        <CardContent>
          {data.top_skills && data.top_skills.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.top_skills.slice(0, 10)} layout="horizontal">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" />
                <YAxis type="category" dataKey="skill_name" width={100} tick={{ fontSize: 12 }} />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-background border border-border p-3 rounded-lg shadow-lg">
                          <p className="font-semibold">{data.skill_name}</p>
                          <p className="text-sm">Students: {data.student_count}</p>
                          <p className="text-sm">
                            Avg Proficiency: {data.avg_proficiency?.toFixed(1) || "N/A"}
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar dataKey="student_count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-muted-foreground text-center py-8">No skill data available</p>
          )}
        </CardContent>
      </Card>

      {/* Skill Gaps Table */}
      {data.skill_gaps && data.skill_gaps.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Critical Skill Gaps</CardTitle>
            <p className="text-sm text-muted-foreground">
              Skills that need attention in this department
            </p>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Skill Name</TableHead>
                  <TableHead className="text-right">Students with Skill</TableHead>
                  <TableHead>Gap Severity</TableHead>
                  <TableHead className="hidden md:table-cell">Recommended Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.skill_gaps.map((gap: any, index: number) => (
                  <TableRow key={index}>
                    <TableCell className="font-medium">{gap.skill_name}</TableCell>
                    <TableCell className="text-right">{gap.percentage?.toFixed(1) || 0}%</TableCell>
                    <TableCell>
                      <Badge
                        variant={
                          gap.severity === "critical"
                            ? "destructive"
                            : gap.severity === "high"
                            ? "default"
                            : "secondary"
                        }
                      >
                        {gap.severity || "Medium"}
                      </Badge>
                    </TableCell>
                    <TableCell className="hidden md:table-cell text-sm text-muted-foreground">
                      {gap.recommendation || `Organize ${gap.skill_name} workshop`}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* Student List */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Students</CardTitle>
            <Tabs value={riskFilter} onValueChange={(v: any) => setRiskFilter(v)}>
              <TabsList>
                <TabsTrigger value="all">All Students</TabsTrigger>
                <TabsTrigger value="at-risk">At-Risk Only</TabsTrigger>
              </TabsList>
            </Tabs>
          </div>
        </CardHeader>
        <CardContent>
          {filteredStudents.length > 0 ? (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Name</TableHead>
                    <TableHead className="text-center">Year</TableHead>
                    <TableHead className="text-right">CGPA</TableHead>
                    <TableHead className="text-right">CRS</TableHead>
                    <TableHead className="text-right hidden md:table-cell">
                      Placement Probability
                    </TableHead>
                    <TableHead className="text-right hidden lg:table-cell">
                      Skills Count
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredStudents.slice(0, 20).map((student: any) => (
                    <TableRow key={student.student_id}>
                      <TableCell className="font-medium">
                        {student.name || `Student ${student.student_id}`}
                      </TableCell>
                      <TableCell className="text-center">{student.year || "N/A"}</TableCell>
                      <TableCell className="text-right">{student.cgpa?.toFixed(2) || "N/A"}</TableCell>
                      <TableCell className="text-right">
                        <Badge
                          variant={
                            student.crs >= 60 ? "default" : student.crs >= 40 ? "secondary" : "destructive"
                          }
                        >
                          {student.crs?.toFixed(0) || "N/A"}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right hidden md:table-cell">
                        {student.placement_probability ? (
                          <div className="flex items-center gap-2 justify-end">
                            <Progress value={student.placement_probability * 100} className="w-20" />
                            <span className="text-sm">
                              {(student.placement_probability * 100).toFixed(0)}%
                            </span>
                          </div>
                        ) : (
                          "N/A"
                        )}
                      </TableCell>
                      <TableCell className="text-right hidden lg:table-cell">
                        {student.skills_count || 0}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              {filteredStudents.length > 20 && (
                <p className="text-sm text-muted-foreground text-center mt-4">
                  Showing 20 of {filteredStudents.length} students
                </p>
              )}
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">
              {riskFilter === "at-risk" ? "No at-risk students" : "No student data available"}
            </p>
          )}
        </CardContent>
      </Card>

      {/* Recommended Interventions */}
      {data.recommended_interventions && data.recommended_interventions.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Recommended Interventions</CardTitle>
            <p className="text-sm text-muted-foreground">
              AI-powered suggestions to improve department performance
            </p>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {data.recommended_interventions.map((intervention: any, index: number) => (
                <div
                  key={index}
                  className="flex items-start justify-between p-4 border rounded-lg"
                >
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <h4 className="font-semibold">{intervention.title}</h4>
                      <Badge variant={intervention.priority === "high" ? "destructive" : "default"}>
                        {intervention.priority || "Medium"}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground mb-2">
                      {intervention.description}
                    </p>
                    <div className="flex gap-4 text-xs text-muted-foreground">
                      <span>Target: {intervention.target_count} students</span>
                      <span>Impact: {intervention.estimated_impact}</span>
                      {intervention.duration && <span>Duration: {intervention.duration}</span>}
                    </div>
                  </div>
                  <Button variant="outline" size="sm" disabled>
                    Implement
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

