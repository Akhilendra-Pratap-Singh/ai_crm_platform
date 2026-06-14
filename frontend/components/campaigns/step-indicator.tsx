import { Check } from "lucide-react";

import { cn } from "@/lib/utils";

const STEPS = ["Audience", "Channel", "Message", "Review"];

export function StepIndicator({ current }: { current: number }) {
  return (
    <div className="flex items-center">
      {STEPS.map((label, index) => {
        const step = index + 1;
        const isComplete = step < current;
        const isActive = step === current;
        return (
          <div key={label} className="flex flex-1 items-center last:flex-none">
            <div className="flex flex-col items-center gap-1.5">
              <div
                className={cn(
                  "flex size-7 items-center justify-center rounded-full border text-xs font-medium",
                  isActive && "border-primary bg-primary text-primary-foreground",
                  isComplete && "border-primary bg-primary/10 text-primary",
                  !isActive && !isComplete && "border-border text-muted-foreground"
                )}
              >
                {isComplete ? <Check className="size-3.5" /> : step}
              </div>
              <span
                className={cn(
                  "text-xs",
                  isActive ? "font-medium text-foreground" : "text-muted-foreground"
                )}
              >
                {label}
              </span>
            </div>
            {step < STEPS.length ? (
              <div className={cn("mx-2 mb-4 h-px flex-1", isComplete ? "bg-primary" : "bg-border")} />
            ) : null}
          </div>
        );
      })}
    </div>
  );
}
