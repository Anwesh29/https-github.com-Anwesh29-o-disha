"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface YearTrend {
  year: number;
  placement_rate: number;
  avg_ctc: number;
  total_placements: number;
}

interface YearOverYearTrendChartProps {
  trendsData: YearTrend[];
}

export function YearOverYearTrendChart({ trendsData }: YearOverYearTrendChartProps) {
  // Sort data by year
  const sortedData = [...trendsData].sort((a, b) => a.year - b.year);

  // Calculate year-over-year changes for the latest year
  const latestYear = sortedData[sortedData.length - 1];
  const previousYear = sortedData[sortedData.length - 2];

  const placementRateChange = previousYear
    ? ((latestYear.placement_rate - previousYear.placement_rate) / previousYear.placement_rate) * 100
    : 0;

  const ctcChange = previousYear
    ? ((latestYear.avg_ctc - previousYear.avg_ctc) / previousYear.avg_ctc) * 100
    : 0;

  const placementsChange = previousYear
    ? latestYear.total_placements - previousYear.total_placements
    : 0;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Placement Trends (Year-over-Year)</CardTitle>
        <p className="text-sm text-muted-foreground">
          Historical comparison and trend analysis
        </p>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={350}>
          <LineChart data={sortedData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="year"
              tick={{ fontSize: 12 }}
              label={{ value: "Year", position: "insideBottom", offset: -5 }}
            />
            <YAxis
              yAxisId="left"
              tick={{ fontSize: 12 }}
              label={{
                value: "Placement Rate (%)",
                angle: -90,
                position: "insideLeft",
              }}
              domain={[0, 100]}
            />
            <YAxis
              yAxisId="right"
              orientation="right"
              tick={{ fontSize: 12 }}
              label={{
                value: "Average CTC (LPA)",
                angle: 90,
                position: "insideRight",
              }}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="bg-background border border-border p-3 rounded-lg shadow-lg">
                      <p className="font-semibold">Year {data.year}</p>
                      <p className="text-sm">
                        Placement Rate: {data.placement_rate.toFixed(1)}%
                      </p>
                      <p className="text-sm">
                        Average CTC: ₹{data.avg_ctc.toFixed(1)} LPA
                      </p>
                      <p className="text-sm">
                        Total Placements: {data.total_placements}
                      </p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Legend
              wrapperStyle={{ paddingTop: "20px" }}
              iconType="line"
            />
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="placement_rate"
              stroke="#3b82f6"
              strokeWidth={2}
              dot={{ r: 4 }}
              name="Placement Rate (%)"
              activeDot={{ r: 6 }}
            />
            <Line
              yAxisId="right"
              type="monotone"
              dataKey="avg_ctc"
              stroke="#22c55e"
              strokeWidth={2}
              dot={{ r: 4 }}
              name="Average CTC (LPA)"
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>

        {/* Insights Section */}
        <div className="mt-6 space-y-2">
          <h4 className="font-semibold text-sm">Key Insights:</h4>
          <div className="flex flex-wrap gap-2">
            {previousYear && (
              <>
                <Badge variant={placementRateChange > 0 ? "default" : "destructive"}>
                  Placement Rate: {placementRateChange > 0 ? "+" : ""}
                  {placementRateChange.toFixed(1)}%
                </Badge>
                <Badge variant={ctcChange > 0 ? "default" : "destructive"}>
                  Average CTC: {ctcChange > 0 ? "+" : ""}
                  {ctcChange.toFixed(1)}%
                </Badge>
                <Badge variant={placementsChange > 0 ? "default" : "secondary"}>
                  Total Placements: {placementsChange > 0 ? "+" : ""}
                  {placementsChange}
                </Badge>
              </>
            )}
          </div>
          <div className="text-sm text-muted-foreground space-y-1 mt-3">
            {previousYear && placementRateChange !== 0 && (
              <p>
                • Placement rate {placementRateChange > 0 ? "improved" : "decreased"} by{" "}
                {Math.abs(placementRateChange).toFixed(1)}% from {previousYear.year} to{" "}
                {latestYear.year}
              </p>
            )}
            {previousYear && ctcChange !== 0 && (
              <p>
                • Average CTC {ctcChange > 0 ? "increased" : "decreased"} by ₹
                {Math.abs(latestYear.avg_ctc - previousYear.avg_ctc).toFixed(1)} LPA
              </p>
            )}
            {previousYear && placementsChange !== 0 && (
              <p>
                • Total placements {placementsChange > 0 ? "grew" : "decreased"} from{" "}
                {previousYear.total_placements} to {latestYear.total_placements}
              </p>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

