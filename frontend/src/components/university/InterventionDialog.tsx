"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Checkbox } from "@/components/ui/checkbox";
import { Badge } from "@/components/ui/badge";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { X, Loader2 } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

interface Student {
  student_id: string;
  name: string;
  branch: string;
}

interface Intervention {
  id: string;
  title: string;
  description: string;
  duration?: string;
  estimated_impact: string;
  priority: "critical" | "high" | "medium";
}

interface InterventionDialogProps {
  isOpen: boolean;
  onClose: () => void;
  students: Student[];
  interventions: Intervention[];
}

export function InterventionDialog({
  isOpen,
  onClose,
  students,
  interventions,
}: InterventionDialogProps) {
  const [selectedIntervention, setSelectedIntervention] = useState<string | null>(null);
  const [customMessage, setCustomMessage] = useState("");
  const [sendNotification, setSendNotification] = useState(true);
  const { toast } = useToast();

  const assignMutation = useMutation({
    mutationFn: async (data: {
      student_ids: string[];
      intervention_id: string;
      message: string;
      send_notification: boolean;
    }) => {
      // This would be the actual API call
      // const response = await api.post("/api/universities/me/interventions/assign", data);
      // return response.data;
      
      // Mock implementation for now
      return new Promise((resolve) => setTimeout(resolve, 1000));
    },
    onSuccess: () => {
      toast({
        title: "Intervention Assigned",
        description: `Successfully assigned intervention to ${students.length} student${
          students.length !== 1 ? "s" : ""
        }`,
      });
      handleClose();
    },
    onError: (error: any) => {
      toast({
        title: "Error",
        description: error.message || "Failed to assign intervention",
        variant: "destructive",
      });
    },
  });

  const handleAssign = () => {
    if (!selectedIntervention) {
      toast({
        title: "No Intervention Selected",
        description: "Please select an intervention to assign",
        variant: "destructive",
      });
      return;
    }

    assignMutation.mutate({
      student_ids: students.map((s) => s.student_id),
      intervention_id: selectedIntervention,
      message: customMessage,
      send_notification: sendNotification,
    });
  };

  const handleClose = () => {
    setSelectedIntervention(null);
    setCustomMessage("");
    setSendNotification(true);
    onClose();
  };

  const selectedInterventionData = interventions.find((i) => i.id === selectedIntervention);

  return (
    <Dialog open={isOpen} onOpenChange={handleClose}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>
            Assign Intervention to {students.length} Student{students.length !== 1 ? "s" : ""}
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* Student List Section */}
          <div className="space-y-2">
            <Label>Selected Students</Label>
            <div className="flex flex-wrap gap-2 p-3 border rounded-lg bg-muted/50 max-h-32 overflow-y-auto">
              {students.map((student) => (
                <Badge key={student.student_id} variant="secondary">
                  {student.name} ({student.branch})
                </Badge>
              ))}
            </div>
          </div>

          {/* Intervention Selector */}
          <div className="space-y-3">
            <Label>Select Intervention</Label>
            <RadioGroup
              value={selectedIntervention || ""}
              onValueChange={setSelectedIntervention}
            >
              <div className="space-y-3">
                {interventions.map((intervention) => (
                  <div
                    key={intervention.id}
                    className={`border rounded-lg p-4 cursor-pointer transition-colors ${
                      selectedIntervention === intervention.id
                        ? "border-primary bg-primary/5"
                        : "hover:bg-muted/50"
                    }`}
                    onClick={() => setSelectedIntervention(intervention.id)}
                  >
                    <div className="flex items-start gap-3">
                      <RadioGroupItem
                        value={intervention.id}
                        id={intervention.id}
                        className="mt-1"
                      />
                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-1">
                          <Label
                            htmlFor={intervention.id}
                            className="cursor-pointer font-semibold"
                          >
                            {intervention.title}
                          </Label>
                          <Badge
                            variant={
                              intervention.priority === "critical"
                                ? "destructive"
                                : intervention.priority === "high"
                                ? "default"
                                : "secondary"
                            }
                          >
                            {intervention.priority}
                          </Badge>
                        </div>
                        <p className="text-sm text-muted-foreground mb-2">
                          {intervention.description}
                        </p>
                        <div className="flex gap-4 text-xs text-muted-foreground">
                          {intervention.duration && (
                            <span>Duration: {intervention.duration}</span>
                          )}
                          <span>Impact: {intervention.estimated_impact}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </RadioGroup>
          </div>

          {/* Customization Section */}
          <div className="space-y-3">
            <Label htmlFor="custom-message">Custom Message (Optional)</Label>
            <Textarea
              id="custom-message"
              placeholder="Add a personalized message for the students..."
              value={customMessage}
              onChange={(e) => setCustomMessage(e.target.value)}
              rows={4}
            />
          </div>

          {/* Notification Checkbox */}
          <div className="flex items-center space-x-2">
            <Checkbox
              id="send-notification"
              checked={sendNotification}
              onCheckedChange={(checked) => setSendNotification(checked as boolean)}
            />
            <Label
              htmlFor="send-notification"
              className="text-sm cursor-pointer"
            >
              Send email notification to students
            </Label>
          </div>

          {/* Preview Section */}
          {selectedInterventionData && (
            <div className="p-4 border rounded-lg bg-muted/50">
              <h4 className="font-semibold text-sm mb-2">Summary</h4>
              <div className="space-y-1 text-sm text-muted-foreground">
                <p>
                  <span className="font-medium">Intervention:</span>{" "}
                  {selectedInterventionData.title}
                </p>
                <p>
                  <span className="font-medium">Students:</span> {students.length}
                </p>
                <p>
                  <span className="font-medium">Notification:</span>{" "}
                  {sendNotification ? "Will be sent" : "Will not be sent"}
                </p>
              </div>
            </div>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={handleClose} disabled={assignMutation.isPending}>
            Cancel
          </Button>
          <Button
            onClick={handleAssign}
            disabled={!selectedIntervention || assignMutation.isPending}
          >
            {assignMutation.isPending ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Assigning...
              </>
            ) : (
              "Assign Intervention"
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

