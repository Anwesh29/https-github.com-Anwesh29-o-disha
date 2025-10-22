"use client";

import { Button } from "@/components/ui/button";
import { Mail, BookOpen, UserPlus, Download, X, ClipboardList } from "lucide-react";

interface BulkActionToolbarProps {
  selectedCount: number;
  onSendEmail: () => void;
  onEnrollWorkshop: () => void;
  onAssignCounselor: () => void;
  onAssignIntervention?: () => void;
  onExport: () => void;
  onClearSelection: () => void;
}

export function BulkActionToolbar({
  selectedCount,
  onSendEmail,
  onEnrollWorkshop,
  onAssignCounselor,
  onAssignIntervention,
  onExport,
  onClearSelection,
}: BulkActionToolbarProps) {
  if (selectedCount === 0) return null;

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-primary text-primary-foreground shadow-lg border-t z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between gap-4">
          {/* Left: Selection Count */}
          <div className="flex items-center gap-4">
            <span className="font-semibold">
              {selectedCount} student{selectedCount !== 1 ? "s" : ""} selected
            </span>
          </div>

          {/* Right: Action Buttons */}
          <div className="flex items-center gap-2 flex-wrap">
            {/* Desktop: Buttons with Labels */}
            <div className="hidden md:flex gap-2">
              <Button
                variant="secondary"
                size="sm"
                onClick={onSendEmail}
                className="gap-2"
              >
                <Mail className="h-4 w-4" />
                Send Email
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={onEnrollWorkshop}
                className="gap-2"
              >
                <BookOpen className="h-4 w-4" />
                Enroll in Workshop
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={onAssignCounselor}
                className="gap-2"
              >
                <UserPlus className="h-4 w-4" />
                Assign Counselor
              </Button>
              {onAssignIntervention && (
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={onAssignIntervention}
                  className="gap-2"
                >
                  <ClipboardList className="h-4 w-4" />
                  Assign Intervention
                </Button>
              )}
              <Button
                variant="secondary"
                size="sm"
                onClick={onExport}
                className="gap-2"
              >
                <Download className="h-4 w-4" />
                Export CSV
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={onClearSelection}
                className="gap-2 hover:bg-primary-foreground/10"
              >
                <X className="h-4 w-4" />
                Clear
              </Button>
            </div>

            {/* Mobile: Icon-only Buttons */}
            <div className="flex md:hidden gap-2">
              <Button
                variant="secondary"
                size="icon"
                onClick={onSendEmail}
                title="Send Email"
              >
                <Mail className="h-4 w-4" />
              </Button>
              <Button
                variant="secondary"
                size="icon"
                onClick={onEnrollWorkshop}
                title="Enroll in Workshop"
              >
                <BookOpen className="h-4 w-4" />
              </Button>
              <Button
                variant="secondary"
                size="icon"
                onClick={onAssignCounselor}
                title="Assign Counselor"
              >
                <UserPlus className="h-4 w-4" />
              </Button>
              {onAssignIntervention && (
                <Button
                  variant="secondary"
                  size="icon"
                  onClick={onAssignIntervention}
                  title="Assign Intervention"
                >
                  <ClipboardList className="h-4 w-4" />
                </Button>
              )}
              <Button
                variant="secondary"
                size="icon"
                onClick={onExport}
                title="Export CSV"
              >
                <Download className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                onClick={onClearSelection}
                title="Clear Selection"
                className="hover:bg-primary-foreground/10"
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

