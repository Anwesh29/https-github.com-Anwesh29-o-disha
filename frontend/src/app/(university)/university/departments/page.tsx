"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ArrowUpDown, Eye, TrendingUp } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

interface Department {
  name: string;
  student_count: number;
  placement_rate: number;
  avg_ctc: number;
  avg_crs: number;
  at_risk_count?: number;
}

export default function DepartmentsPage() {
  const [sortBy, setSortBy] = useState<"placement_rate" | "avg_ctc" | "student_count">(
    "placement_rate"
  );
  const [viewMode, setViewMode] = useState<"table" | "cards">("table");

  const { data, isLoading } = useQuery({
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
        <Skeleton className="h-96" />
      </div>
    );
  }

  if (!data || !data.branch_distribution) {
    return <div>No department data available</div>;
  }

  const departments: Department[] = data.branch_distribution;

  // Sort departments
  const sortedDepartments = [...departments].sort((a, b) => {
    return b[sortBy] - a[sortBy];
  });

  const getPlacementColor = (rate: number): string => {
    if (rate >= 60) return "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300";
    if (rate >= 45) return "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300";
    return "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300";
  };

  const topPerformer = sortedDepartments[0];
  const collegeAverage = data.placement_rate;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Department Analytics</h1>
          <p className="text-muted-foreground mt-1">
            Compare performance across departments
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* Sort Controls */}
          <Select value={sortBy} onValueChange={(value: any) => setSortBy(value)}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Sort by" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="placement_rate">Placement Rate</SelectItem>
              <SelectItem value="avg_ctc">Average CTC</SelectItem>
              <SelectItem value="student_count">Student Count</SelectItem>
            </SelectContent>
          </Select>

          {/* View Mode Toggle */}
          <div className="hidden md:flex gap-2">
            <Button
              variant={viewMode === "table" ? "default" : "outline"}
              size="sm"
              onClick={() => setViewMode("table")}
            >
              Table
            </Button>
            <Button
              variant={viewMode === "cards" ? "default" : "outline"}
              size="sm"
              onClick={() => setViewMode("cards")}
            >
              Cards
            </Button>
          </div>
        </div>
      </div>

      {/* Table View */}
      {viewMode === "table" ? (
        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Department</TableHead>
                    <TableHead className="text-right">Total Students</TableHead>
                    <TableHead className="text-right">Placement Rate</TableHead>
                    <TableHead className="text-right hidden md:table-cell">
                      Average CTC
                    </TableHead>
                    <TableHead className="text-right hidden lg:table-cell">
                      Average CRS
                    </TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {sortedDepartments.map((dept) => {
                    const isTopPerformer = dept.name === topPerformer.name;
                    const aboveAverage = dept.placement_rate >= collegeAverage;

                    return (
                      <TableRow
                        key={dept.name}
                        className={cn(
                          isTopPerformer &&
                            "bg-green-50 dark:bg-green-950/20 border-l-4 border-l-green-500"
                        )}
                      >
                        <TableCell className="font-medium">
                          {dept.name}
                          {isTopPerformer && (
                            <Badge variant="default" className="ml-2">
                              Top Performer
                            </Badge>
                          )}
                        </TableCell>
                        <TableCell className="text-right">
                          {dept.student_count}
                        </TableCell>
                        <TableCell className="text-right">
                          <Badge className={getPlacementColor(dept.placement_rate)}>
                            {dept.placement_rate.toFixed(1)}%
                          </Badge>
                          {aboveAverage && (
                            <span className="ml-2 text-xs text-green-600">▲</span>
                          )}
                        </TableCell>
                        <TableCell className="text-right hidden md:table-cell">
                          ₹{dept.avg_ctc.toFixed(1)} LPA
                        </TableCell>
                        <TableCell className="text-right hidden lg:table-cell">
                          <div className="flex items-center gap-2 justify-end">
                            <Progress value={dept.avg_crs} className="w-20" />
                            <span className="text-sm">{dept.avg_crs.toFixed(0)}</span>
                          </div>
                        </TableCell>
                        <TableCell className="text-right">
                          <Link href={`/university/departments/${encodeURIComponent(dept.name)}`}>
                            <Button variant="ghost" size="sm">
                              <Eye className="h-4 w-4 mr-1" />
                              View
                            </Button>
                          </Link>
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      ) : (
        /* Card View */
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sortedDepartments.map((dept) => {
            const isTopPerformer = dept.name === topPerformer.name;
            const aboveAverage = dept.placement_rate >= collegeAverage;

            return (
              <Card
                key={dept.name}
                className={cn(
                  "cursor-pointer hover:shadow-lg transition-shadow",
                  isTopPerformer && "border-green-500 border-2"
                )}
              >
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <CardTitle className="text-lg">{dept.name}</CardTitle>
                    {isTopPerformer && (
                      <Badge variant="default">Top</Badge>
                    )}
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Students</span>
                    <span className="font-semibold">{dept.student_count}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Placement Rate</span>
                    <Badge className={getPlacementColor(dept.placement_rate)}>
                      {dept.placement_rate.toFixed(1)}%
                    </Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Average CTC</span>
                    <span className="font-semibold">₹{dept.avg_ctc.toFixed(1)} LPA</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">Average CRS</span>
                    <div className="flex items-center gap-2">
                      <Progress value={dept.avg_crs} className="w-20" />
                      <span className="text-sm">{dept.avg_crs.toFixed(0)}</span>
                    </div>
                  </div>
                  {aboveAverage && (
                    <div className="text-xs text-green-600 flex items-center gap-1">
                      <TrendingUp className="h-3 w-3" />
                      Above college average
                    </div>
                  )}
                  <Link href={`/university/departments/${encodeURIComponent(dept.name)}`}>
                    <Button className="w-full mt-2" variant="outline">
                      View Details
                    </Button>
                  </Link>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}

