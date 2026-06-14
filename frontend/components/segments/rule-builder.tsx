"use client";

import { Plus } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { ConditionRow } from "@/components/segments/condition-row";
import type { SegmentCondition, SegmentLogic, SegmentRules } from "@/types/segment";

const EMPTY_CONDITION: SegmentCondition = { field: "total_spend", operator: "gt", value: 0 };

export function RuleBuilder({
  rules,
  onChange,
}: {
  rules: SegmentRules;
  onChange: (rules: SegmentRules) => void;
}) {
  function setLogic(logic: SegmentLogic) {
    onChange({ ...rules, logic });
  }

  function addCondition() {
    onChange({ ...rules, conditions: [...rules.conditions, { ...EMPTY_CONDITION }] });
  }

  function updateCondition(index: number, condition: SegmentCondition) {
    const conditions = rules.conditions.map((c, i) => (i === index ? condition : c));
    onChange({ ...rules, conditions });
  }

  function removeCondition(index: number) {
    onChange({ ...rules, conditions: rules.conditions.filter((_, i) => i !== index) });
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 text-sm">
        <span className="text-muted-foreground">Match</span>
        <Select value={rules.logic} onValueChange={(value) => setLogic(value as SegmentLogic)}>
          <SelectTrigger className="w-28">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="AND">ALL (AND)</SelectItem>
            <SelectItem value="OR">ANY (OR)</SelectItem>
          </SelectContent>
        </Select>
        <span className="text-muted-foreground">of the following conditions</span>
      </div>

      <div className="space-y-2">
        {rules.conditions.map((condition, index) => (
          <ConditionRow
            key={index}
            condition={condition}
            onChange={(next) => updateCondition(index, next)}
            onRemove={() => removeCondition(index)}
          />
        ))}
      </div>

      <Button variant="outline" size="sm" onClick={addCondition}>
        <Plus className="size-4" />
        Add condition
      </Button>
    </div>
  );
}
