'use client';

import { useState } from 'react';
import { DndContext, DragEndEvent, closestCenter, PointerSensor, useSensor, useSensors, useDroppable } from '@dnd-kit/core';
import { SortableContext, useSortable, verticalListSortingStrategy } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useToast } from '@/hooks/use-toast';
import { api } from '@/lib/api';
import { GripVertical, User, Mail, Award, Briefcase } from 'lucide-react';

interface Application {
  id: string;
  student_id: string;
  job_id: string;
  status: string;
  match_score?: number;
  applied_at: string;
  student_first_name?: string;
  student_last_name?: string;
  student_branch?: string;
  student_year?: number;
  student_cgpa?: number;
  student_career_readiness_score?: number;
  student_skills?: Array<{ skill_name: string; proficiency: string }>;
}

interface CandidatePipelineProps {
  jobId: string;
  candidates: Application[];
}

const STATUS_COLUMNS = [
  { id: 'applied', label: 'Applied', color: 'bg-blue-100 text-blue-800 border-blue-200' },
  { id: 'screening', label: 'Screening', color: 'bg-yellow-100 text-yellow-800 border-yellow-200' },
  { id: 'shortlisted', label: 'Shortlisted', color: 'bg-green-100 text-green-800 border-green-200' },
  { id: 'interviewed', label: 'Interviewed', color: 'bg-purple-100 text-purple-800 border-purple-200' },
  { id: 'offered', label: 'Offered', color: 'bg-green-200 text-green-900 border-green-300' },
  { id: 'rejected', label: 'Rejected', color: 'bg-red-100 text-red-800 border-red-200' }
];

function SortableApplicationCard({ application }: { application: Application }) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging
  } = useSortable({ id: application.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  return (
    <Card 
      ref={setNodeRef} 
      style={style}
      className="cursor-move hover:shadow-md transition-shadow"
    >
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          <div {...attributes} {...listeners} className="cursor-grab active:cursor-grabbing mt-1">
            <GripVertical className="h-5 w-5 text-muted-foreground" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <User className="h-4 w-4 text-muted-foreground" />
              <h4 className="font-semibold">
                {application.student_first_name} {application.student_last_name}
              </h4>
            </div>
            
            {application.student_branch && (
              <div className="text-sm text-muted-foreground flex items-center gap-2 mb-1">
                <Briefcase className="h-3 w-3" />
                {application.student_branch} • Year {application.student_year}
              </div>
            )}
            
            <div className="flex flex-wrap gap-2 mt-2">
              {application.match_score && (
                <Badge variant="default" className="text-xs">
                  Match: {application.match_score}%
                </Badge>
              )}
              {application.student_cgpa && (
                <Badge variant="outline" className="text-xs">
                  CGPA: {application.student_cgpa.toFixed(2)}
                </Badge>
              )}
              {application.student_career_readiness_score && (
                <Badge variant="secondary" className="text-xs">
                  <Award className="h-3 w-3 mr-1" />
                  CRS: {application.student_career_readiness_score}
                </Badge>
              )}
            </div>
            
            {application.student_skills && application.student_skills.length > 0 && (
              <div className="flex flex-wrap gap-1 mt-2">
                {application.student_skills.slice(0, 3).map((skill, idx) => (
                  <Badge key={idx} variant="outline" className="text-xs">
                    {skill.skill_name}
                  </Badge>
                ))}
                {application.student_skills.length > 3 && (
                  <Badge variant="outline" className="text-xs">
                    +{application.student_skills.length - 3} more
                  </Badge>
                )}
              </div>
            )}
            
            <div className="text-xs text-muted-foreground mt-2">
              Applied: {new Date(application.applied_at).toLocaleDateString()}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function DroppableColumn({ 
  column, 
  candidates 
}: { 
  column: typeof STATUS_COLUMNS[0]; 
  candidates: Application[] 
}) {
  const { setNodeRef } = useDroppable({
    id: column.id,
  });

  return (
    <Card 
      ref={setNodeRef}
      className={`w-80 flex-shrink-0 border-2 ${column.color}`}
    >
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg">{column.label}</CardTitle>
          <Badge variant="secondary" className="ml-2">
            {candidates.length}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="space-y-3 min-h-[200px]">
        {candidates.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground text-sm">
            Drop candidates here
          </div>
        ) : (
          candidates.map((candidate) => (
            <SortableApplicationCard
              key={candidate.id}
              application={candidate}
            />
          ))
        )}
      </CardContent>
    </Card>
  );
}

export function CandidatePipeline({ jobId, candidates }: CandidatePipelineProps) {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  
  // Set up drag sensors
  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: {
        distance: 8, // 8px movement required to start drag
      },
    })
  );

  // Group candidates by status
  const [groupedCandidates, setGroupedCandidates] = useState(() => {
    return candidates.reduce((acc, candidate) => {
      if (!acc[candidate.status]) {
        acc[candidate.status] = [];
      }
      acc[candidate.status].push(candidate);
      return acc;
    }, {} as Record<string, Application[]>);
  });

  // Status update mutation
  const statusMutation = useMutation({
    mutationFn: async ({ applicationId, newStatus }: { applicationId: string; newStatus: string }) => {
      const response = await api.put(`/api/applications/${applicationId}/status`, {
        status: newStatus
      });
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['job-applications', jobId] });
      toast({
        title: 'Status Updated',
        description: 'Candidate status has been updated successfully.',
      });
    },
    onError: (error: any) => {
      toast({
        title: 'Update Failed',
        description: error.response?.data?.detail || 'Failed to update status.',
        variant: 'destructive',
      });
      // Revert optimistic update
      queryClient.invalidateQueries({ queryKey: ['job-applications', jobId] });
    },
  });

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;

    if (!over) return;

    const applicationId = active.id as string;
    const newStatus = over.id as string;

    // Validate that newStatus is a valid status column
    const validStatuses = STATUS_COLUMNS.map(col => col.id);
    if (!validStatuses.includes(newStatus)) {
      toast({
        title: 'Invalid Status',
        description: 'Cannot move candidate to this status.',
        variant: 'destructive',
      });
      return;
    }

    // Find the application
    const application = candidates.find(c => c.id === applicationId);
    if (!application) return;

    // If status hasn't changed, do nothing
    if (application.status === newStatus) return;

    // Optimistic update
    setGroupedCandidates(prev => {
      const updated = { ...prev };
      
      // Remove from old status
      updated[application.status] = updated[application.status].filter(c => c.id !== applicationId);
      
      // Add to new status
      if (!updated[newStatus]) {
        updated[newStatus] = [];
      }
      updated[newStatus] = [...updated[newStatus], { ...application, status: newStatus }];
      
      return updated;
    });

    // Update on server
    statusMutation.mutate({ applicationId, newStatus });
  };

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCenter}
      onDragEnd={handleDragEnd}
    >
      <div className="w-full overflow-x-auto pb-4">
        <div className="flex gap-4 min-w-max">
          {STATUS_COLUMNS.map((column) => {
            const columnCandidates = groupedCandidates[column.id] || [];
            
            return (
              <SortableContext
                key={column.id}
                id={column.id}
                items={columnCandidates.map(c => c.id)}
                strategy={verticalListSortingStrategy}
              >
                <DroppableColumn
                  column={column}
                  candidates={columnCandidates}
                />
              </SortableContext>
            );
          })}
        </div>
      </div>
    </DndContext>
  );
}

