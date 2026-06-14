"use client";

import Link from "next/link";
import { Plus } from "lucide-react";

import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { SegmentList } from "@/components/segments/segment-list";
import { useSegments } from "@/hooks/use-segments";

export default function SegmentsPage() {
  const { data, isLoading, isError } = useSegments();

  return (
    <div className="flex flex-1 flex-col">
      <Header
        title="Segments"
        description="Group customers into targetable audiences."
        actions={
          <Button size="sm" render={<Link href="/segments/new" />}>
            <Plus className="size-4" />
            New Segment
          </Button>
        }
      />

      <div className="flex-1 space-y-4 p-4 sm:p-6">
        {isError ? <p className="text-sm text-destructive">Failed to load segments.</p> : null}

        {isLoading || !data ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-32 rounded-xl" />
            ))}
          </div>
        ) : (
          <SegmentList segments={data.data} />
        )}
      </div>
    </div>
  );
}
