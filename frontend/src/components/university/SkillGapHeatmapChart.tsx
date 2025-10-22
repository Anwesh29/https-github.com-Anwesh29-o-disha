"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import * as d3 from "d3";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface CriticalGap {
  department: string;
  skill: string;
  percentage: number;
  severity: "critical" | "high" | "medium";
}

interface SkillGapHeatmapChartProps {
  heatmapData: {
    departments: string[];
    skills: string[];
    matrix: number[][]; // 2D array: matrix[dept_index][skill_index] = percentage
  };
  criticalGaps: CriticalGap[];
  onCellClick?: (department: string, skill: string, percentage: number) => void;
}

export function SkillGapHeatmapChart({
  heatmapData,
  criticalGaps,
  onCellClick,
}: SkillGapHeatmapChartProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [selectedCell, setSelectedCell] = useState<{
    department: string;
    skill: string;
    percentage: number;
  } | null>(null);
  const [size, setSize] = useState<{ width: number; height: number }>({
    width: 0,
    height: 400,
  });
  const resizeFrameRef = useRef<number | null>(null);

  // Measure container on mount and update size state
  useLayoutEffect(() => {
    if (!containerRef.current || !heatmapData) return;

    const computeHeight = () => {
      return Math.max(heatmapData.departments.length * 28, 300);
    };

    const updateSize = () => {
      if (containerRef.current) {
        setSize({
          width: containerRef.current.clientWidth,
          height: computeHeight(),
        });
      }
    };

    // Initial measurement
    updateSize();

    // Set up ResizeObserver with throttling via requestAnimationFrame
    const resizeObserver = new ResizeObserver((entries) => {
      if (resizeFrameRef.current) {
        cancelAnimationFrame(resizeFrameRef.current);
      }
      
      resizeFrameRef.current = requestAnimationFrame(() => {
        for (const entry of entries) {
          setSize({
            width: entry.contentRect.width,
            height: computeHeight(),
          });
        }
      });
    });

    resizeObserver.observe(containerRef.current);

    return () => {
      if (resizeFrameRef.current) {
        cancelAnimationFrame(resizeFrameRef.current);
      }
      resizeObserver.disconnect();
    };
  }, [heatmapData]);

  // D3 rendering effect that responds to size changes
  useEffect(() => {
    if (!svgRef.current || !containerRef.current || !heatmapData || size.width === 0) return;

    const container = containerRef.current;
    const margin = { top: 20, right: 20, bottom: 100, left: 120 };
    const width = size.width - margin.left - margin.right;
    const height = size.height;

    // Clear previous SVG content
    d3.select(svgRef.current).selectAll("*").remove();

    const totalWidth = size.width;
    const totalHeight = height + margin.top + margin.bottom;

    const svg = d3
      .select(svgRef.current)
      .attr("viewBox", `0 0 ${totalWidth} ${totalHeight}`)
      .attr("preserveAspectRatio", "xMidYMid meet")
      .append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // Create scales
    const xScale = d3
      .scaleBand()
      .domain(heatmapData.skills)
      .range([0, width])
      .padding(0.05);

    const yScale = d3
      .scaleBand()
      .domain(heatmapData.departments)
      .range([0, height])
      .padding(0.05);

    // Color scale: red (low) to green (high)
    const colorScale = d3
      .scaleSequential(d3.interpolateRdYlGn)
      .domain([0, 100]);

    // Create tooltip
    const tooltip = d3
      .select(container)
      .append("div")
      .style("position", "absolute")
      .style("visibility", "hidden")
      .style("background-color", "hsl(var(--background))")
      .style("border", "1px solid hsl(var(--border))")
      .style("border-radius", "0.5rem")
      .style("padding", "0.75rem")
      .style("box-shadow", "0 4px 6px rgba(0, 0, 0, 0.1)")
      .style("z-index", "10")
      .style("pointer-events", "none");

    // Check if a cell is a critical gap
    const isCriticalGap = (dept: string, skill: string) => {
      return criticalGaps.some(gap => gap.department === dept && gap.skill === skill);
    };

    // Draw cells
    heatmapData.departments.forEach((dept, deptIndex) => {
      heatmapData.skills.forEach((skill, skillIndex) => {
        const value = heatmapData.matrix[deptIndex][skillIndex];
        const isCritical = isCriticalGap(dept, skill);

        svg
          .append("rect")
          .attr("x", xScale(skill)!)
          .attr("y", yScale(dept)!)
          .attr("width", xScale.bandwidth())
          .attr("height", yScale.bandwidth())
          .attr("fill", colorScale(value))
          .attr("stroke", isCritical ? "#dc2626" : "#fff")
          .attr("stroke-width", isCritical ? 3 : 1)
          .style("cursor", "pointer")
          .on("mouseover", function (event) {
            d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
            tooltip
              .style("visibility", "visible")
              .html(
                `<p class="font-semibold">${dept}</p>
                 <p class="text-sm">Skill: ${skill}</p>
                 <p class="text-sm">Coverage: ${value.toFixed(1)}%</p>
                 ${isCritical ? '<p class="text-sm text-red-600 font-semibold">⚠ Critical Gap</p>' : ''}`
              );
          })
          .on("mousemove", function (event) {
            tooltip
              .style("top", event.pageY - 10 + "px")
              .style("left", event.pageX + 10 + "px");
          })
          .on("mouseout", function () {
            d3.select(this)
              .attr("stroke", isCritical ? "#dc2626" : "#fff")
              .attr("stroke-width", isCritical ? 3 : 1);
            tooltip.style("visibility", "hidden");
          })
          .on("click", function () {
            setSelectedCell({ department: dept, skill, percentage: value });
            if (onCellClick) {
              onCellClick(dept, skill, value);
            }
          });
      });
    });

    // Add X axis with rotated labels
    svg
      .append("g")
      .attr("transform", `translate(0,${height})`)
      .call(d3.axisBottom(xScale))
      .selectAll("text")
      .attr("transform", "rotate(-45)")
      .style("text-anchor", "end")
      .style("font-size", "11px");

    // Add Y axis
    svg
      .append("g")
      .call(d3.axisLeft(yScale))
      .selectAll("text")
      .style("font-size", "11px");

    // Cleanup
    return () => {
      tooltip.remove();
    };
  }, [heatmapData, criticalGaps, onCellClick, size]);

  // Get top 5 critical gaps
  const topCriticalGaps = criticalGaps
    .filter((gap) => gap.severity === "critical")
    .slice(0, 5);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Skill Gap Heatmap</CardTitle>
        <p className="text-sm text-muted-foreground">
          Department-wise skill coverage (% of students with skill)
        </p>
      </CardHeader>
      <CardContent>
        {/* Legend */}
        <div className="mb-4 flex flex-wrap items-center gap-3 text-sm">
          <span className="text-muted-foreground font-medium">Coverage:</span>
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded" style={{ backgroundColor: "#d73027" }} />
            <span className="text-xs">0-30% (Critical)</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded" style={{ backgroundColor: "#fee08b" }} />
            <span className="text-xs">30-60%</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded" style={{ backgroundColor: "#a6d96a" }} />
            <span className="text-xs">60-80%</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-4 h-4 rounded" style={{ backgroundColor: "#1a9850" }} />
            <span className="text-xs">80-100%</span>
          </div>
          <div className="flex items-center gap-1 ml-2">
            <div className="w-4 h-4 rounded border-2 border-red-600" />
            <span className="text-xs">Critical Gap</span>
          </div>
        </div>

        {/* Heatmap */}
        <div ref={containerRef} className="relative w-full overflow-x-auto">
          <svg 
            ref={svgRef}
            style={{
              width: '100%',
              height: size.height + 120, // height + margin.top + margin.bottom
            }}
          />
        </div>

        {/* Critical Gaps */}
        {topCriticalGaps.length > 0 && (
          <div className="mt-6">
            <h4 className="font-semibold text-sm mb-2">Top Critical Skill Gaps:</h4>
            <div className="space-y-2">
              {topCriticalGaps.map((gap, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-2 border rounded-lg"
                >
                  <div>
                    <p className="font-medium text-sm">
                      {gap.skill} in {gap.department}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Only {gap.percentage.toFixed(1)}% coverage
                    </p>
                  </div>
                  <Badge variant="destructive">Critical</Badge>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Selected Cell Info */}
        {selectedCell && (
          <div className="mt-4 p-3 bg-muted rounded-lg">
            <p className="text-sm">
              <span className="font-semibold">Selected:</span> {selectedCell.skill} in{" "}
              {selectedCell.department} ({selectedCell.percentage.toFixed(1)}% coverage)
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

