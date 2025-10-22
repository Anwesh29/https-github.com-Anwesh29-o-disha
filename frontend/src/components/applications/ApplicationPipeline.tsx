'use client';

import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

interface Application {
  id: string;
  student_id?: string;
  job_id: string;
  status: string;
  match_score?: number;
  applied_at: string;
  student_first_name?: string;
  student_last_name?: string;
  student_branch?: string;
  student_year?: number;
  job?: {
    id: string;
    title: string;
    job_type: string;
    location?: string;
    salary_min?: number;
    salary_max?: number;
    employer_company_name?: string;
  };
}

interface ApplicationPipelineProps {
  applications: Application[];
}

const STATUS_COLUMNS = [
  { id: 'applied', label: 'Applied', color: 'bg-blue-100 text-blue-800 border-blue-200' },
  { id: 'screening', label: 'Screening', color: 'bg-yellow-100 text-yellow-800 border-yellow-200' },
  { id: 'shortlisted', label: 'Shortlisted', color: 'bg-green-100 text-green-800 border-green-200' },
  { id: 'interviewed', label: 'Interviewed', color: 'bg-purple-100 text-purple-800 border-purple-200' },
  { id: 'offered', label: 'Offered', color: 'bg-green-200 text-green-900 border-green-300' },
  { id: 'rejected', label: 'Rejected', color: 'bg-red-100 text-red-800 border-red-200' }
];

export function ApplicationPipeline({ applications }: ApplicationPipelineProps) {
  // Group applications by status
  const groupedApplications = applications.reduce((acc, app) => {
    if (!acc[app.status]) {
      acc[app.status] = [];
    }
    acc[app.status].push(app);
    return acc;
  }, {} as Record<string, Application[]>);

  return (
    <div className="w-full overflow-x-auto pb-4">
      <div className="flex gap-4 min-w-max">
        {STATUS_COLUMNS.map((column) => {
          const columnApplications = groupedApplications[column.id] || [];
          
          return (
            <Card key={column.id} className={`w-80 flex-shrink-0 border-2 ${column.color}`}>
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-lg">{column.label}</CardTitle>
                  <Badge variant="secondary" className="ml-2">
                    {columnApplications.length}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                {columnApplications.length === 0 ? (
                  <div className="text-center py-8 text-muted-foreground text-sm">
                    No applications in this stage
                  </div>
                ) : (
                  <div className="space-y-3">
                    {columnApplications.map((app) => (
                      <Card key={app.id} className="p-4 hover:shadow-md transition-shadow">
                        <div className="space-y-2">
                          <h4 className="font-semibold">{app.job?.title || 'Job Title'}</h4>
                          <p className="text-sm text-muted-foreground">
                            {app.job?.employer_company_name || 'Company'}
                          </p>
                          {app.match_score && (
                            <Badge variant="outline" className="mt-2">
                              Match: {app.match_score}%
                            </Badge>
                          )}
                          <div className="text-xs text-muted-foreground mt-2">
                            Applied: {new Date(app.applied_at).toLocaleDateString()}
                          </div>
                        </div>
                      </Card>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

