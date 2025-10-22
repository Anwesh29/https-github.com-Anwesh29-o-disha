import { AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

interface ErrorStateProps {
  error: Error | string;
  title?: string;
  onRetry?: () => void;
  showDetails?: boolean;
  className?: string;
}

export function ErrorState({
  error,
  title = 'Something went wrong',
  onRetry,
  showDetails = false,
  className,
}: ErrorStateProps) {
  const errorMessage =
    typeof error === 'string' ? error : error?.message || 'An unexpected error occurred';

  // Sanitize error message for production (don't expose technical details)
  const displayMessage =
    process.env.NODE_ENV === 'production' && typeof error !== 'string'
      ? 'Unable to load data. Please try again.'
      : errorMessage;

  return (
    <section
      className={cn(
        'flex min-h-[400px] flex-col items-center justify-center p-8 text-center',
        className
      )}
      role="alert"
      aria-live="assertive"
    >
      <AlertCircle className="mb-4 h-24 w-24 text-destructive" aria-hidden="true" />
      <h3 className="mb-2 text-lg font-semibold text-destructive">{title}</h3>
      <p className="mb-6 max-w-md text-sm text-muted-foreground">{displayMessage}</p>

      {showDetails && process.env.NODE_ENV === 'development' && typeof error !== 'string' && (
        <details className="mb-6 max-w-2xl text-left">
          <summary className="cursor-pointer text-sm font-medium text-muted-foreground">
            Technical Details
          </summary>
          <pre className="mt-2 overflow-auto rounded-md bg-muted p-4 text-xs">
            {error.stack || error.toString()}
          </pre>
        </details>
      )}

      <div className="flex gap-2">
        {onRetry && (
          <Button onClick={onRetry} variant="secondary" aria-label="Retry">
            Retry
          </Button>
        )}
        <Button onClick={() => window.history.back()} variant="outline" aria-label="Go back">
          Go Back
        </Button>
      </div>
    </section>
  );
}

/**
 * Usage examples:
 * - API error: <ErrorState error={error} onRetry={refetch} />
 * - Network error: <ErrorState error="Network error. Please check your connection." onRetry={refetch} />
 * - 404 error: <ErrorState title="Not Found" error="The page you're looking for doesn't exist." />
 */

