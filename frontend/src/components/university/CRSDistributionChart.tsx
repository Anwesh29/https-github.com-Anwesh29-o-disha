"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell,
} from "recharts";

interface CRSDistributionChartProps {
  distributionData: {
    "0-40": number;
    "40-60": number;
    "60-80": number;
    "80-100": number;
  };
  totalStudents: number;
  onRangeClick?: (range: string) => void;
}

const rangeLabels: Record<string, string> = {
  "0-40": "Critical",
  "40-60": "Needs Work",
  "60-80": "Good",
  "80-100": "High Ready",
};

const rangeColors: Record<string, string> = {
  "0-40": "#ef4444", // red-500
  "40-60": "#f97316", // orange-500
  "60-80": "#eab308", // yellow-500
  "80-100": "#22c55e", // green-500
};

export function CRSDistributionChart({
  distributionData,
  totalStudents,
  onRangeClick,
}: CRSDistributionChartProps) {
  // Transform data for Recharts
  const chartData = Object.entries(distributionData).map(([range, count]) => ({
    range,
    count,
    percentage: totalStudents > 0 ? ((count / totalStudents) * 100).toFixed(1) : 0,
    label: rangeLabels[range],
    color: rangeColors[range],
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Student Readiness Distribution</CardTitle>
        <p className="text-sm text-muted-foreground">
          Distribution of students across CRS score ranges
        </p>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="range"
              tick={{ fontSize: 12 }}
              label={{ value: "CRS Range", position: "insideBottom", offset: -5 }}
            />
            <YAxis
              tick={{ fontSize: 12 }}
              label={{ value: "Student Count", angle: -90, position: "insideLeft" }}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="bg-background border border-border p-3 rounded-lg shadow-lg">
                      <p className="font-semibold">{data.label}</p>
                      <p className="text-sm text-muted-foreground">Range: {data.range}</p>
                      <p className="text-sm">Students: {data.count}</p>
                      <p className="text-sm">Percentage: {data.percentage}%</p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Legend
              content={() => (
                <div className="flex flex-wrap justify-center gap-4 mt-4">
                  {chartData.map((item) => (
                    <div key={item.range} className="flex items-center gap-2">
                      <div
                        className="w-3 h-3 rounded"
                        style={{ backgroundColor: item.color }}
                      />
                      <span className="text-xs text-muted-foreground">
                        {item.label} ({item.range})
                      </span>
                    </div>
                  ))}
                </div>
              )}
            />
            <Bar 
              dataKey="count" 
              radius={[8, 8, 0, 0]}
              onClick={(data) => {
                if (onRangeClick && data?.range) {
                  onRangeClick(data.range);
                }
              }}
              cursor={onRangeClick ? "pointer" : "default"}
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

