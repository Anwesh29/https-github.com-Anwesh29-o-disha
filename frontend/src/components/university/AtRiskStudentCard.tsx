"use client";

import { useState } from "react";
import { Card, CardContent, CardFooter, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Progress } from "@/components/ui/progress";
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";
import { AlertCircle, Mail, UserPlus, ChevronDown, ChevronUp } from "lucide-react";

interface Intervention {
  title: string;
  description: string;
  priority: "critical" | "high" | "medium";
  estimated_impact: string;
}

interface AtRiskStudent {
  student_id: string;
  name: string;
  branch: string;
  year: number;
  cgpa: number;
  crs: number;
  placement_probability: number;
  risk_level: "critical" | "high" | "medium";
  weaknesses: string[];
  recommended_interventions: Intervention[];
}

interface AtRiskStudentCardProps {
  student: AtRiskStudent;
  selected: boolean;
  onSelect: (studentId: string, selected: boolean) => void;
  onAssignIntervention?: (studentId: string) => void;
  onSendEmail?: (studentId: string) => void;
}

const riskColors = {
  critical: "bg-red-100 text-red-800 border-red-300 dark:bg-red-900 dark:text-red-300",
  high: "bg-orange-100 text-orange-800 border-orange-300 dark:bg-orange-900 dark:text-orange-300",
  medium: "bg-yellow-100 text-yellow-800 border-yellow-300 dark:bg-yellow-900 dark:text-yellow-300",
};

const riskLabels = {
  critical: "Critical",
  high: "High",
  medium: "Medium",
};

export function AtRiskStudentCard({
  student,
  selected,
  onSelect,
  onAssignIntervention,
  onSendEmail,
}: AtRiskStudentCardProps) {
  const [showInterventions, setShowInterventions] = useState(false);

  const probabilityPercentage = (student.placement_probability * 100).toFixed(0);
  const probabilityColor =
    student.placement_probability < 0.3
      ? "text-red-600"
      : student.placement_probability < 0.4
      ? "text-orange-600"
      : "text-yellow-600";

  return (
    <Card className="relative">
      {/* Selection Checkbox */}
      <div className="absolute top-4 left-4 z-10">
        <Checkbox
          checked={selected}
          onCheckedChange={(checked) => onSelect(student.student_id, checked as boolean)}
        />
      </div>

      {/* Risk Level Badge */}
      <div className="absolute top-4 right-4">
        <Badge className={riskColors[student.risk_level]}>
          {riskLabels[student.risk_level]}
        </Badge>
      </div>

      <CardHeader className="pt-12 pb-4">
        <div className="space-y-2">
          <h3 className="text-lg font-semibold">{student.name}</h3>
          <div className="flex flex-wrap gap-2">
            <Badge variant="outline">{student.branch}</Badge>
            <Badge variant="outline">Year {student.year}</Badge>
            <Badge variant="secondary">CGPA: {student.cgpa.toFixed(2)}</Badge>
            <Badge
              variant={student.crs >= 60 ? "default" : student.crs >= 40 ? "secondary" : "destructive"}
            >
              CRS: {student.crs.toFixed(0)}
            </Badge>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Placement Probability Section */}
        <div>
          <div className="flex items-baseline justify-between mb-2">
            <span className="text-sm font-medium">Placement Probability</span>
            <span className={`text-2xl font-bold ${probabilityColor}`}>
              {probabilityPercentage}%
            </span>
          </div>
          <Progress
            value={student.placement_probability * 100}
            className="h-2"
          />
          <p className="text-xs text-muted-foreground mt-1">
            {student.placement_probability < 0.3
              ? "High risk of not being placed"
              : student.placement_probability < 0.4
              ? "Moderate risk - needs intervention"
              : "Low to moderate risk"}
          </p>
        </div>

        {/* Key Weaknesses Section */}
        <div>
          <h4 className="text-sm font-semibold mb-2 flex items-center gap-1">
            <AlertCircle className="h-4 w-4 text-destructive" />
            Key Weaknesses
          </h4>
          {(student.weaknesses ?? []).length > 0 ? (
            <ul className="space-y-1">
              {(student.weaknesses ?? []).slice(0, 5).map((weakness, index) => (
                <li key={index} className="text-sm text-muted-foreground flex items-start gap-2">
                  <span className="text-destructive">•</span>
                  <span>{weakness}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-muted-foreground">No specific weaknesses identified</p>
          )}
        </div>

        {/* Recommended Interventions Section */}
        <div>
          <Button
            variant="ghost"
            size="sm"
            className="w-full justify-between p-0 h-auto font-semibold text-sm"
            onClick={() => setShowInterventions(!showInterventions)}
          >
            <span>Recommended Interventions ({student.recommended_interventions.length})</span>
            {showInterventions ? (
              <ChevronUp className="h-4 w-4" />
            ) : (
              <ChevronDown className="h-4 w-4" />
            )}
          </Button>

          {showInterventions && (
            <div className="mt-3 space-y-2">
              {student.recommended_interventions.map((intervention, index) => (
                <div
                  key={index}
                  className="p-3 border rounded-lg bg-muted/50 space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <h5 className="font-medium text-sm">{intervention.title}</h5>
                    <Badge
                      variant={
                        intervention.priority === "critical"
                          ? "destructive"
                          : intervention.priority === "high"
                          ? "default"
                          : "secondary"
                      }
                      className="text-xs"
                    >
                      {intervention.priority}
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    {intervention.description}
                  </p>
                  <p className="text-xs font-medium">
                    Impact: {intervention.estimated_impact}
                  </p>
                  {onAssignIntervention && (
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full mt-2"
                      onClick={() => onAssignIntervention(student.student_id)}
                    >
                      Assign Intervention
                    </Button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </CardContent>

      <CardFooter className="flex flex-wrap gap-2">
        <Button variant="outline" size="sm" className="flex-1" disabled>
          <UserPlus className="h-4 w-4 mr-1" />
          View Profile
        </Button>
        {onSendEmail && (
          <Button
            variant="outline"
            size="sm"
            className="flex-1"
            onClick={() => onSendEmail(student.student_id)}
          >
            <Mail className="h-4 w-4 mr-1" />
            Send Email
          </Button>
        )}
      </CardFooter>
    </Card>
  );
}

