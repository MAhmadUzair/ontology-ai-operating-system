"use client";

import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { useOsStore, type LogEvent } from "@/stores/osStore";
import { useEffect } from "react";

type LogsResponse = { logs: LogEvent[] };

function badgeVariant(type: LogEvent["type"]) {
  switch (type) {
    case "propagation":
      return "default";
    case "agent":
      return "secondary";
    case "compliance":
      return "destructive";
    case "rag":
      return "outline";
    case "ontology":
      return "secondary";
    case "system":
    default:
      return "outline";
  }
}

export function ActivityPanel() {
  const setLogs = useOsStore((s) => s.setLogs);
  const logs = useOsStore((s) => s.logs);

  const q = useQuery({
    queryKey: ["logs"],
    queryFn: () => apiGet<LogsResponse>("/logs?limit=250"),
    refetchInterval: 1500,
  });

  useEffect(() => {
    if (q.data?.logs) setLogs(q.data.logs);
  }, [q.data, setLogs]);

  return (
    <aside className="w-[420px] shrink-0 border-l border-border/60 bg-card/30 backdrop-blur supports-[backdrop-filter]:bg-card/20">
      <div className="p-6 flex items-center justify-between">
        <div>
          <div className="font-semibold">Activity</div>
          <div className="text-xs text-muted-foreground">Agents, propagation, retrieval</div>
        </div>
        <div className="text-xs text-muted-foreground">{q.isFetching ? "Syncing…" : "Live"}</div>
      </div>

      <div className="px-6 pb-6">
        <ScrollArea className="h-[calc(100vh-120px)] rounded-2xl border border-border/60 bg-background/40">
          <div className="p-4 space-y-3">
            {logs.map((l) => (
              <div key={l.id} className="rounded-2xl border border-border/60 bg-card/40 p-3">
                <div className="flex items-center justify-between gap-3">
                  <Badge variant={badgeVariant(l.type)} className="rounded-xl">
                    {l.type}
                  </Badge>
                  <div className="text-[11px] text-muted-foreground">
                    {new Date(l.ts).toLocaleTimeString()}
                  </div>
                </div>
                <div className="mt-2 text-sm leading-snug">{l.message}</div>
              </div>
            ))}
            {logs.length === 0 && (
              <div className="text-sm text-muted-foreground">No activity yet.</div>
            )}
          </div>
        </ScrollArea>
      </div>
    </aside>
  );
}

