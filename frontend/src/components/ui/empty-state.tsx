import { LucideIcon } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  action?: {
    label: string;
    onClick: () => void;
  };
  illustration?: React.ReactNode;
  className?: string;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  illustration,
  className,
}: EmptyStateProps) {
  return (
    <section
      className={cn(
        'flex min-h-[400px] flex-col items-center justify-center p-8 text-center',
        className
      )}
      role="status"
      aria-label="Empty state"
    >
      {illustration || (
        <Icon className="mb-4 h-24 w-24 text-muted-foreground" aria-hidden="true" />
      )}
      <h3 className="mb-2 text-lg font-semibold">{title}</h3>
      <p className="mb-6 max-w-md text-sm text-muted-foreground">{description}</p>
      {action && (
        <Button onClick={action.onClick} aria-label={action.label}>
          {action.label}
        </Button>
      )}
    </section>
  );
}

/**
 * Usage examples:
 * - No jobs: <EmptyState icon={Briefcase} title="No jobs found" description="Try adjusting your filters or check back later for new opportunities" action={{ label: "Clear Filters", onClick: clearFilters }} />
 * - No applications: <EmptyState icon={FileText} title="No applications yet" description="Browse jobs and apply to start your career journey" action={{ label: "Find Jobs", onClick: () => router.push('/student/jobs') }} />
 * - No projects: <EmptyState icon={Code} title="No projects yet" description="Add your first project to showcase your skills" action={{ label: "Add Project", onClick: openProjectDialog }} />
 */

