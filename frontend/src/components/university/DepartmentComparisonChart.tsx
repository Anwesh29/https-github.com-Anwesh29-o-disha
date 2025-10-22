"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Cell,
} from "recharts";
import { useRouter } from "next/navigation";

interface Department {
  name: string;
  student_count: number;
  placement_rate: number;
  avg_ctc: number;
  avg_crs: number;
}

interface DepartmentComparisonChartProps {
  departments: Department[];
  metric: "placement_rate" | "avg_ctc" | "student_count";
  collegeAverage: number;
}

export function DepartmentComparisonChart({
  departments,
  metric: initialMetric,
  collegeAverage,
}: DepartmentComparisonChartProps) {
  const [metric, setMetric] = useState<"placement_rate" | "avg_ctc" | "student_count">(
    initialMetric
  );
  const router = useRouter();

  // Transform data based on selected metric
  const chartData = departments.map((dept) => ({
    name: dept.name,
    value: dept[metric],
    aboveAverage:
      metric === "placement_rate"
        ? dept.placement_rate >= collegeAverage
        : dept[metric] >= departments.reduce((sum, d) => sum + d[metric], 0) / departments.length,
    fullData: dept,
  }));

  const average =
    metric === "placement_rate"
      ? collegeAverage
      : departments.reduce((sum, d) => sum + d[metric], 0) / departments.length;

  const getMetricLabel = () => {
    switch (metric) {
      case "placement_rate":
        return "Placement Rate (%)";
      case "avg_ctc":
        return "Average CTC (LPA)";
      case "student_count":
        return "Student Count";
    }
  };

  const formatValue = (value: number) => {
    switch (metric) {
      case "placement_rate":
        return `${value.toFixed(1)}%`;
      case "avg_ctc":
        return `₹${value.toFixed(1)} LPA`;
      case "student_count":
        return value.toString();
    }
  };

  const handleBarClick = (data: any) => {
    if (data && data.name) {
      router.push(`/university/departments/${encodeURIComponent(data.name)}`);
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <CardTitle>Department Performance Comparison</CardTitle>
            <p className="text-sm text-muted-foreground mt-1">
              Click on a bar to view department details
            </p>
          </div>
          <Tabs value={metric} onValueChange={(value) => setMetric(value as any)}>
            <TabsList>
              <TabsTrigger value="placement_rate">Placement Rate</TabsTrigger>
              <TabsTrigger value="avg_ctc">Average CTC</TabsTrigger>
              <TabsTrigger value="student_count">Student Count</TabsTrigger>
            </TabsList>
          </Tabs>
        </div>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart
            data={chartData}
            layout="horizontal"
            margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" tick={{ fontSize: 12 }} />
            <YAxis
              type="category"
              dataKey="name"
              tick={{ fontSize: 12 }}
              width={100}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="bg-background border border-border p-3 rounded-lg shadow-lg">
                      <p className="font-semibold">{data.name}</p>
                      <p className="text-sm">
                        {getMetricLabel()}: {formatValue(data.value)}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        {data.aboveAverage ? "Above" : "Below"} average (
                        {formatValue(average)})
                      </p>
                      <p className="text-xs text-muted-foreground mt-1">
                        Click to view details
                      </p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <ReferenceLine
              x={average}
              stroke="#3b82f6"
              strokeDasharray="3 3"
              label={{ value: "Avg", position: "top", fontSize: 12 }}
            />
            <Bar
              dataKey="value"
              radius={[0, 4, 4, 0]}
              cursor="pointer"
              onClick={handleBarClick}
            >
              {chartData.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.aboveAverage ? "#22c55e" : "#ef4444"}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

