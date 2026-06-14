"use client";

import { Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { SEGMENT_FIELD_LABELS, SEGMENT_FIELD_OPERATORS, SEGMENT_OPERATOR_LABELS } from "@/lib/constants";
import type { SegmentCondition, SegmentField, SegmentOperator } from "@/types/segment";

const CHURN_RISK_VALUES = ["low", "medium", "high"];

const DAYS_OPERATORS: SegmentOperator[] = ["within_days", "not_within_days"];
const NUMERIC_FIELDS: SegmentField[] = ["total_spend", "order_count", "avg_order_value", "health_score"];
const DATE_FIELDS: SegmentField[] = ["last_order_date", "created_at"];

export function ConditionRow({
  condition,
  onChange,
  onRemove,
}: {
  condition: SegmentCondition;
  onChange: (next: SegmentCondition) => void;
  onRemove: () => void;
}) {
  const field = condition.field as SegmentField;
  const operator = condition.operator as SegmentOperator;
  const operators = SEGMENT_FIELD_OPERATORS[field] ?? [];

  function handleFieldChange(nextField: SegmentField | null) {
    if (!nextField) return;
    const nextOperators = SEGMENT_FIELD_OPERATORS[nextField] ?? [];
    onChange({ field: nextField, operator: nextOperators[0] ?? "eq", value: "" });
  }

  function handleOperatorChange(nextOperator: SegmentOperator | null) {
    if (!nextOperator) return;
    onChange({ ...condition, operator: nextOperator });
  }

  function handleValueChange(value: string | number) {
    onChange({ ...condition, value });
  }

  return (
    <div className="flex flex-wrap items-center gap-2 rounded-lg border border-border/60 bg-muted/30 p-2">
      <Select value={field} onValueChange={handleFieldChange}>
        <SelectTrigger className="w-full sm:w-44">
          <SelectValue placeholder="Field" />
        </SelectTrigger>
        <SelectContent>
          {Object.entries(SEGMENT_FIELD_LABELS).map(([value, label]) => (
            <SelectItem key={value} value={value}>
              {label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select value={operator} onValueChange={handleOperatorChange}>
        <SelectTrigger className="w-full sm:w-44">
          <SelectValue placeholder="Operator" />
        </SelectTrigger>
        <SelectContent>
          {operators.map((op) => (
            <SelectItem key={op} value={op}>
              {SEGMENT_OPERATOR_LABELS[op]}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <ValueInput
        field={field}
        operator={operator}
        value={condition.value}
        onChange={handleValueChange}
      />

      <Button variant="ghost" size="icon-sm" onClick={onRemove} className="ml-auto">
        <Trash2 className="size-4 text-destructive" />
      </Button>
    </div>
  );
}

function ValueInput({
  field,
  operator,
  value,
  onChange,
}: {
  field: SegmentField;
  operator: SegmentOperator;
  value: string | number;
  onChange: (value: string | number) => void;
}) {
  if (field === "churn_risk") {
    return (
      <Select value={String(value)} onValueChange={(next) => next && onChange(next)}>
        <SelectTrigger className="w-full sm:w-40">
          <SelectValue placeholder="Value" />
        </SelectTrigger>
        <SelectContent>
          {CHURN_RISK_VALUES.map((risk) => (
            <SelectItem key={risk} value={risk}>
              {risk.charAt(0).toUpperCase() + risk.slice(1)}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    );
  }

  if (DAYS_OPERATORS.includes(operator)) {
    return (
      <Input
        type="number"
        placeholder="Days"
        className="w-full sm:w-32"
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    );
  }

  if (DATE_FIELDS.includes(field)) {
    return (
      <Input
        type="date"
        className="w-full sm:w-40"
        value={String(value)}
        onChange={(e) => onChange(e.target.value)}
      />
    );
  }

  if (NUMERIC_FIELDS.includes(field)) {
    return (
      <Input
        type="number"
        placeholder="Value"
        className="w-full sm:w-32"
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    );
  }

  return (
    <Input
      placeholder="Value"
      className="w-full sm:w-44"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    />
  );
}
