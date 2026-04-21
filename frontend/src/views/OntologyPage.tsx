"use client";

import { AppFrame } from "@/components/os/AppFrame";
import { Card } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { apiGet, apiPost } from "@/lib/api";
import { useOsStore, type ComplianceResult, type LogEvent } from "@/stores/osStore";
import { useMutation, useQuery } from "@tanstack/react-query";
import { toast } from "sonner";

type GraphResponse = {
  nodes: { id: string; type: string; value: unknown }[];
  edges: { source: string; target: string; relation: string }[];
};

type UpdateOntologyResponse = {
  ok: boolean;
  events: { node_id: string; kind: string; message: string; meta: unknown }[];
  regenerated?: { id: string; content: string; compliance: ComplianceResult } | null;
  logs: LogEvent[];
};

export function OntologyPage() {
  const tone = useOsStore((s) => s.tone);
  const setTone = useOsStore((s) => s.setTone);
  const setOutput = useOsStore((s) => s.setOutput);
  const setCompliance = useOsStore((s) => s.setCompliance);
  const setLogs = useOsStore((s) => s.setLogs);

  const graph = useQuery({
    queryKey: ["graph"],
    queryFn: () => apiGet<GraphResponse>("/graph"),
    refetchInterval: 5000,
  });

  const upd = useMutation({
    mutationFn: (newTone: string) =>
      apiPost<UpdateOntologyResponse>("/update-ontology", { node_id: "tone:professional", value: newTone }),
    onSuccess: (res) => {
      setLogs(res.logs);
      toast.message("Ontology updated -> propagating changes…");
      if (res.regenerated) {
        setOutput(res.regenerated.content);
        setCompliance(res.regenerated.compliance);
        toast.success("Regenerated latest output");
      }
    },
    onError: (e) => toast.error((e as Error).message),
  });

  return (
    <AppFrame>
      <div className="space-y-6">
        <div>
          <div className="text-sm text-muted-foreground">Ontology Graph</div>
          <h1 className="text-2xl font-semibold tracking-tight">Structured control plane</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Change ontology nodes and watch propagation update downstream outputs.
          </p>
        </div>

        <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
          <div className="flex items-center justify-between gap-4">
            <div>
              <div className="text-sm font-medium">Tone</div>
              <div className="text-xs text-muted-foreground mt-1">
                Updating tone triggers propagation + auto-regeneration + compliance re-check.
              </div>
            </div>
            <div className="w-[240px]">
              <Select
                value={tone}
                onValueChange={(v) => {
                  if (!v) return;
                  setTone(v);
                  upd.mutate(v);
                }}
              >
                <SelectTrigger className="rounded-2xl bg-background/40">
                  <SelectValue placeholder="Select tone" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Professional">Professional</SelectItem>
                  <SelectItem value="Casual">Casual</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <Separator className="my-6" />

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="rounded-3xl border border-border/60 bg-background/40 p-4">
              <div className="text-sm font-medium">Nodes</div>
              <div className="mt-3 space-y-2 text-sm">
                {(graph.data?.nodes ?? []).map((n) => (
                  <div key={n.id} className="flex items-center justify-between rounded-2xl border border-border/60 bg-card/40 px-3 py-2">
                    <div className="min-w-0">
                      <div className="truncate font-medium">{n.id}</div>
                      <div className="text-xs text-muted-foreground">{n.type}</div>
                    </div>
                    <div className="text-xs text-muted-foreground truncate max-w-[220px]">
                      {typeof n.value === "string" ? n.value : JSON.stringify(n.value)}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-3xl border border-border/60 bg-background/40 p-4">
              <div className="text-sm font-medium">Edges</div>
              <div className="mt-3 space-y-2 text-sm">
                {(graph.data?.edges ?? []).map((e, idx) => (
                  <div key={`${e.source}-${e.target}-${idx}`} className="rounded-2xl border border-border/60 bg-card/40 px-3 py-2">
                    <div className="text-xs text-muted-foreground">{e.relation}</div>
                    <div className="mt-1 font-medium">
                      {e.source} <span className="text-muted-foreground">→</span> {e.target}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Card>
      </div>
    </AppFrame>
  );
}

