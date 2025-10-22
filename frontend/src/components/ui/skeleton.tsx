import { cn } from '@/lib/utils';

interface SkeletonProps extends React.HTMLAttributes<HTMLDivElement> {}

export function Skeleton({ className, ...props }: SkeletonProps) {
  return (
    <div
      className={cn(
        'animate-shimmer rounded-md bg-gradient-to-r from-muted via-muted/50 to-muted bg-[length:200%_100%]',
        className
      )}
      role="status"
      aria-label="Loading..."
      {...props}
    />
  );
}

/**
 * Usage examples:
 * - Card skeleton: <Skeleton className="h-32 w-full" />
 * - Text skeleton: <Skeleton className="h-4 w-3/4" />
 * - Avatar skeleton: <Skeleton className="h-12 w-12 rounded-full" />
 * - Button skeleton: <Skeleton className="h-10 w-24" />
 */

