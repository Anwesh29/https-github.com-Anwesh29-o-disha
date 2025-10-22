import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { LucideIcon, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { cn } from "@/lib/utils";

interface MetricsCardProps extends React.HTMLAttributes<HTMLDivElement> {
  title: string;
  value: string | number;
  icon: LucideIcon;
  trend?: {
    value: number;
    direction: "up" | "down" | "stable";
  };
  subtitle?: string;
  color?: "green" | "yellow" | "red" | "blue";
}

const colorStyles = {
  green: "border-green-500 bg-green-50 dark:bg-green-950",
  yellow: "border-yellow-500 bg-yellow-50 dark:bg-yellow-950",
  red: "border-red-500 bg-red-50 dark:bg-red-950",
  blue: "border-blue-500 bg-blue-50 dark:bg-blue-950",
};

const trendColors = {
  up: "text-green-600",
  down: "text-red-600",
  stable: "text-gray-600",
};

export function MetricsCard({
  title,
  value,
  icon: Icon,
  trend,
  subtitle,
  color,
  ...props
}: MetricsCardProps) {
  const TrendIcon = trend
    ? trend.direction === "up"
      ? TrendingUp
      : trend.direction === "down"
      ? TrendingDown
      : Minus
    : null;

  return (
    <Card className={cn("border-l-4", color && colorStyles[color])} {...props}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        <Icon className="h-5 w-5 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          <div className="flex items-baseline gap-2">
            <div className="text-2xl md:text-3xl font-bold text-foreground">
              {value}
            </div>
            {trend && TrendIcon && (
              <div className={cn("flex items-center text-sm font-medium", trendColors[trend.direction])}>
                <TrendIcon className="h-4 w-4 mr-1" />
                <span>{trend.value.toFixed(1)}%</span>
              </div>
            )}
          </div>
          {subtitle && (
            <p className="text-xs text-muted-foreground">{subtitle}</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

