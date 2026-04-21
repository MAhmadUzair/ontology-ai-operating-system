"use client";

import { AppFrame } from "@/components/os/AppFrame";
import { Card } from "@/components/ui/card";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import { useOsStore } from "@/stores/osStore";
import { useEffect } from "react";

type ConstraintsResponse = {
  constraints: {
    brand: { name: string };
    tone: string;
    audience: string;
    voice_rules: string[];
  };
};

export function DashboardPage() {
  const setTone = useOsStore((s) => s.setTone);

  const q = useQuery({
    queryKey: ["constraints"],
    queryFn: () => apiGet<ConstraintsResponse>("/constraints"),
    refetchInterval: 4000,
  });

  const c = q.data?.constraints;
  useEffect(() => {
    if (c?.tone) setTone(c.tone);
  }, [c?.tone, setTone]);

  return (
    <AppFrame>
      <div className="space-y-6">
        <div>
          <div className="text-sm text-muted-foreground">Dashboard</div>
          <h1 className="text-2xl font-semibold tracking-tight">Brand Operating System</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Structured ontology drives agents, retrieval, propagation, and compliance.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm text-muted-foreground">Brand Profile</div>
            <div className="mt-2 text-lg font-medium">{c?.brand?.name ?? "Startup AI Company"}</div>
            <div className="mt-3 text-sm text-muted-foreground">Core ontology root node</div>
          </Card>

          <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm text-muted-foreground">System Status</div>
            <div className="mt-2 text-lg font-medium">{q.isFetching ? "Syncing" : "Online"}</div>
            <div className="mt-3 text-sm text-muted-foreground">Agent pipeline + RAG ready</div>
          </Card>

          <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm text-muted-foreground">Current Tone</div>
            <div className="mt-2 text-lg font-medium">{c?.tone ?? "Professional"}</div>
            <div className="mt-3 text-sm text-muted-foreground">Changes propagate to outputs automatically</div>
          </Card>

          <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm text-muted-foreground">Audience</div>
            <div className="mt-2 text-lg font-medium">{c?.audience ?? "Startup Founders"}</div>
            <div className="mt-3 text-sm text-muted-foreground">Used as a constraint in generation</div>
          </Card>
        </div>
      </div>
    </AppFrame>
  );
}

