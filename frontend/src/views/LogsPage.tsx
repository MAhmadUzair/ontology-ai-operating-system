"use client";

import { AppFrame } from "@/components/os/AppFrame";
import { Card } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useOsStore } from "@/stores/osStore";

export function LogsPage() {
  const logs = useOsStore((s) => s.logs);
  return (
    <AppFrame>
      <div className="space-y-6">
        <div>
          <div className="text-sm text-muted-foreground">Logs</div>
          <h1 className="text-2xl font-semibold tracking-tight">Traceability</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Every run produces agent steps, RAG retrieval, propagation events, and compliance results.
          </p>
        </div>

        <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
          <ScrollArea className="h-[70vh] rounded-2xl border border-border/60 bg-background/40">
            <div className="p-4 space-y-2 text-sm">
              {logs.map((l) => (
                <div key={l.id} className="rounded-2xl border border-border/60 bg-card/40 p-3">
                  <div className="text-xs text-muted-foreground">
                    {new Date(l.ts).toLocaleString()} • {l.type}
                  </div>
                  <div className="mt-1">{l.message}</div>
                </div>
              ))}
              {logs.length === 0 && (
                <div className="text-sm text-muted-foreground">No logs yet. Generate content to start a trace.</div>
              )}
            </div>
          </ScrollArea>
        </Card>
      </div>
    </AppFrame>
  );
}

