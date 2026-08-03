import * as React from "react";
import { cn } from "../../lib/utils";

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?:
    | "default"
    | "secondary"
    | "outline"
    | "low"
    | "medium"
    | "high"
    | "critical";
}

function Badge({ className, variant = "default", ...props }: BadgeProps) {
  return (
    <div
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-slate-950 focus:ring-offset-2 dark:focus:ring-slate-300",
        // Default variants
        variant === "default" &&
          "border-transparent bg-slate-900 text-slate-50 dark:bg-slate-50 dark:text-slate-900",
        variant === "secondary" &&
          "border-transparent bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-slate-50",
        variant === "outline" && "text-slate-950 dark:text-slate-50",
        // Clinical variants
        variant === "low" &&
          "border-emerald-500/30 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 dark:bg-emerald-500/15",
        variant === "medium" &&
          "border-amber-500/30 bg-amber-500/10 text-amber-600 dark:text-amber-400 dark:bg-amber-500/15",
        variant === "high" &&
          "border-orange-500/30 bg-orange-500/10 text-orange-600 dark:text-orange-400 dark:bg-orange-500/15",
        variant === "critical" &&
          "border-rose-500/30 bg-rose-500/10 text-rose-600 dark:text-rose-400 dark:bg-rose-500/15",
        className
      )}
      {...props}
    />
  );
}

export { Badge };
