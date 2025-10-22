"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/ui/error-state";
import { EmptyState } from "@/components/ui/empty-state";
import {
  Users,
  TrendingUp,
  DollarSign,
  AlertCircle,
  ArrowUp,
  ArrowDown,
  FileText,
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { MetricsCard } from "@/components/university/MetricsCard";
import dynamic from "next/dynamic";
import { UniversityTour } from "@/components/onboarding/university-tour";

// Lazy load heavy chart components (D3.js heatmap ~200KB, Recharts ~100KB)
const CRSDistributionChart = dynamic(() => import("@/components/university/CRSDistributionChart").then(mod => ({ default: mod.CRSDistributionChart })), {
  loading: () => <Skeleton className="h-80 w-full" />,
  ssr: false,
});

const DepartmentComparisonChart = dynamic(() => import("@/components/university/DepartmentComparisonChart").then(mod => ({ default: mod.DepartmentComparisonChart })), {
  loading: () => <Skeleton className="h-80 w-full" />,
  ssr: false,
});

const YearOverYearTrendChart = dynamic(() => import("@/components/university/YearOverYearTrendChart").then(mod => ({ default: mod.YearOverYearTrendChart })), {
  loading: () => <Skeleton className="h-80 w-full" />,
  ssr: false,
});

const SkillGapHeatmapChart = dynamic(() => import("@/components/university/SkillGapHeatmapChart").then(mod => ({ default: mod.SkillGapHeatmapChart })), {
  loading: () => <Skeleton className="h-80 w-full" />,
  ssr: false,
});

interface UniversityOverviewData {
  total_students: number;
  placement_rate: number;
  avg_ctc: number;
  median_ctc: number;
  highest_ctc: number;
  at_risk_students: {
    total: number;
    critical: number;
    high: number;
    medium: number;
  };
  crs_distribution: {
    "0-40": number;
    "40-60": number;
    "60-80": number;
    "80-100": number;
  };
  branch_distribution: Array<{
    name: string;
    student_count: number;
    placement_rate: number;
    avg_ctc: number;
    avg_crs: number;
  }>;
  year_trends?: Array<{
    year: number;
    placement_rate: number;
    avg_ctc: number;
    total_placements: number;
  }>;
  college_name: string;
  prev_year_placement_rate?: number;
  prev_year_avg_ctc?: number;
}

export default function UniversityDashboard() {
  const router = useRouter();
  const { data, isLoading, error, refetch } = useQuery<UniversityOverviewData>({
    queryKey: ["university-overview"],
    queryFn: async () => {
      const response = await api.get("/api/universities/me/analytics/overview");
      return response.data;
    },
    retry: false, // Don't retry on auth failure
    staleTime: 10 * 60 * 1000, // 10 minutes - university analytics are expensive aggregations
  });

  // Fetch skill gap heatmap data
  const { data: skillGapData } = useQuery({
    queryKey: ["skill-gap-heatmap"],
    queryFn: async () => {
      const response = await api.get("/api/universities/me/analytics/skill-gaps");
      return response.data;
    },
    enabled: !!data, // Only fetch after overview is loaded
    retry: false, // Don't retry on auth failure
    staleTime: 10 * 60 * 1000, // 10 minutes - skill gap data changes slowly
  });

  if (isLoading) {
    return (
      <div className="space-y-6" aria-label="Loading dashboard">
        <Skeleton className="h-10 w-64" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
        <Skeleton className="h-80" />
        <p className="sr-only">Loading analytics...</p>
      </div>
    );
  }

  // Demo mode - show mock data for unauthenticated users
  if (error) {
    const demoData = {
      total_students: 1245,
      placement_rate: 78.5,
      avg_ctc: 6.8,
      median_ctc: 6.2,
      highest_ctc: 18.5,
      at_risk_students: {
        total: 156,
        critical: 23,
        high: 58,
        medium: 75,
      },
      college_name: "Demo Engineering College",
      branch_distribution: [
        { name: "Computer Science", student_count: 420, placement_rate: 85, avg_ctc: 8.2, avg_crs: 72 },
        { name: "Electronics", student_count: 315, placement_rate: 78, avg_ctc: 6.8, avg_crs: 68 },
        { name: "Mechanical", student_count: 280, placement_rate: 72, avg_ctc: 5.9, avg_crs: 64 },
        { name: "Civil", student_count: 230, placement_rate: 68, avg_ctc: 5.2, avg_crs: 61 },
      ],
    };

    return (
      <div className="space-y-6">
        {/* Demo Banner */}
        <Card className="border-2 border-primary bg-primary/5">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <h3 className="text-lg font-semibold">🎯 Demo Mode - Showcasing O-Disha University Analytics</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  You're viewing sample university analytics. Sign in to access your institution's data.
                </p>
              </div>
              <div className="flex gap-2">
                <Link href="/login?type=university_admin">
                  <Button size="sm">Sign In</Button>
                </Link>
                <Link href="/signup-university">
                  <Button size="sm" variant="outline">Create Account</Button>
                </Link>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Page Header */}
        <div>
          <h1 className="text-3xl font-bold text-foreground">Analytics Dashboard</h1>
          <p className="text-muted-foreground mt-1">{demoData.college_name}</p>
        </div>

        {/* Key Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard
            title="Total Students"
            value={demoData.total_students.toString()}
            icon={Users}
            color="blue"
          />
          <MetricsCard
            title="Placement Rate"
            value={`${demoData.placement_rate}%`}
            icon={TrendingUp}
            color="green"
            subtitle="vs previous year"
          />
          <MetricsCard
            title="Average CTC"
            value={`₹${demoData.avg_ctc} LPA`}
            icon={DollarSign}
            color="green"
            subtitle={`Median: ₹${demoData.median_ctc} LPA | Highest: ₹${demoData.highest_ctc} LPA`}
          />
          <MetricsCard
            title="At-Risk Students"
            value={demoData.at_risk_students.total.toString()}
            icon={AlertCircle}
            color="red"
            subtitle={`${demoData.at_risk_students.critical} Critical, ${demoData.at_risk_students.high} High`}
          />
        </div>

        {/* Department Performance */}
        <Card>
          <CardHeader>
            <CardTitle>Department-wise Performance</CardTitle>
            <CardDescription>Placement rates and CTC by department</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {demoData.branch_distribution.map((dept) => (
                <div key={dept.name} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-semibold">{dept.name}</h4>
                      <p className="text-sm text-muted-foreground">
                        {dept.student_count} students • ₹{dept.avg_ctc} LPA avg
                      </p>
                    </div>
                    <Badge variant={dept.placement_rate >= 75 ? "default" : "secondary"}>
                      {dept.placement_rate}% placed
                    </Badge>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary"
                      style={{ width: `${dept.placement_rate}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Get Started with University Analytics</CardTitle>
            <CardDescription>Sign in to access all features</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Access comprehensive placement analytics, at-risk student tracking, skill gap analysis, and automated reports.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link href="/login?type=university_admin">
                <Button>Sign In to Continue</Button>
              </Link>
              <Link href="/signup-university">
                <Button variant="outline">Create Free Account</Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Check if data exists and has valid structure
  if (!data || typeof data.total_students === 'undefined') {
    return (
      <EmptyState
        icon={Users}
        title="No student data available yet"
        description="Students will appear here once they register. Share the platform with your students to get started."
        action={{
          label: "Learn More",
          onClick: () => router.push("/university/settings"),
        }}
      />
    );
  }

  // Show empty state for new colleges with no student data
  if (data.total_students === 0) {
    return (
      <EmptyState
        icon={Users}
        title="No student data available yet"
        description="Students will appear here once they register. Share the platform with your students to get started."
        action={{
          label: "Learn More",
          onClick: () => router.push("/university/settings"),
        }}
      />
    );
  }

  // Calculate trends
  const placementTrend = data.prev_year_placement_rate
    ? ((data.placement_rate - data.prev_year_placement_rate) / data.prev_year_placement_rate) * 100
    : undefined;
  const ctcTrend = data.prev_year_avg_ctc
    ? ((data.avg_ctc - data.prev_year_avg_ctc) / data.prev_year_avg_ctc) * 100
    : undefined;

  // Get color for placement rate
  const getPlacementColor = (rate: number): "green" | "yellow" | "red" => {
    if (rate >= 60) return "green";
    if (rate >= 45) return "yellow";
    return "red";
  };

  // Handle CRS range click to navigate to at-risk page with filter
  const handleCRSRangeClick = (range: string) => {
    router.push(`/university/at-risk?crs_range=${encodeURIComponent(range)}`);
  };

  return (
    <div className="space-y-6">
      {/* Onboarding Tour */}
      <UniversityTour />
      
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Analytics Dashboard</h1>
        <p className="text-muted-foreground mt-1">{data.college_name}</p>
      </div>

      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4" data-tour="overview-metrics">
        <MetricsCard
          title="Total Students"
          value={(data.total_students ?? 0).toString()}
          icon={Users}
          color="blue"
        />
        <MetricsCard
          title="Placement Rate"
          value={`${(data.placement_rate ?? 0).toFixed(1)}%`}
          icon={TrendingUp}
          trend={
            placementTrend
              ? {
                  value: Math.abs(placementTrend),
                  direction: placementTrend > 0 ? "up" : placementTrend < 0 ? "down" : "stable",
                }
              : undefined
          }
          color={getPlacementColor(data.placement_rate ?? 0)}
          subtitle="vs previous year"
        />
        <MetricsCard
          title="Average CTC"
          value={`₹${(data.avg_ctc ?? 0).toFixed(1)} LPA`}
          icon={DollarSign}
          trend={
            ctcTrend
              ? {
                  value: Math.abs(ctcTrend),
                  direction: ctcTrend > 0 ? "up" : ctcTrend < 0 ? "down" : "stable",
                }
              : undefined
          }
          color="green"
          subtitle={`Median: ₹${(data.median_ctc ?? 0).toFixed(1)} LPA | Highest: ₹${(data.highest_ctc ?? 0).toFixed(1)} LPA`}
        />
        <MetricsCard
          title="At-Risk Students"
          value={(data.at_risk_students?.total ?? 0).toString()}
          icon={AlertCircle}
          color="red"
          subtitle={`${data.at_risk_students?.critical ?? 0} Critical, ${data.at_risk_students?.high ?? 0} High, ${data.at_risk_students?.medium ?? 0} Medium`}
          data-tour="at-risk-students"
        />
      </div>

      {/* CRS Distribution Chart */}
      <CRSDistributionChart
        distributionData={data.crs_distribution}
        totalStudents={data.total_students}
        onRangeClick={handleCRSRangeClick}
      />

      {/* Department Comparison Chart */}
      <div data-tour="department-comparison">
        <DepartmentComparisonChart
          departments={data.branch_distribution}
          metric="placement_rate"
          collegeAverage={data.placement_rate}
        />
      </div>

      {/* Year-over-Year Trends */}
      {data.year_trends && data.year_trends.length > 0 && (
        <YearOverYearTrendChart trendsData={data.year_trends} />
      )}

      {/* Skill Gap Heatmap */}
      <div data-tour="skill-gaps">
        {skillGapData && skillGapData.heatmap_data && skillGapData.critical_gaps ? (
          <SkillGapHeatmapChart
            heatmapData={skillGapData.heatmap_data}
            criticalGaps={skillGapData.critical_gaps}
            onCellClick={(department, skill, percentage) => {
              console.log(`Clicked: ${skill} in ${department} (${percentage}% coverage)`);
            }}
          />
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>Skill Gap Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-muted-foreground text-center py-8">
                Skill gap data will appear here once student profiles are analyzed
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-3">
          <Link href="/university/at-risk">
            <Button variant="default">
              <AlertCircle className="mr-2 h-4 w-4" />
              View At-Risk Students
            </Button>
          </Link>
          <Link href="/university/reports">
            <Button variant="outline" data-tour="reports">
              <FileText className="mr-2 h-4 w-4" />
              Generate Report
            </Button>
          </Link>
          <Link href="/university/interventions">
            <Button variant="outline" data-tour="interventions">
              <Users className="mr-2 h-4 w-4" />
              Manage Interventions
            </Button>
          </Link>
          <Link href="/university/departments">
            <Button variant="outline">
              <TrendingUp className="mr-2 h-4 w-4" />
              View Departments
            </Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}

