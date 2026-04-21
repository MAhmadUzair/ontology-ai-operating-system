"use client";

import { AppFrame } from "@/components/os/AppFrame";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { apiPost } from "@/lib/api";
import { useOsStore, type ComplianceResult, type LogEvent } from "@/stores/osStore";
import { useMutation } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Copy, RefreshCw } from "lucide-react";
import { toast } from "sonner";

type GenerateResponse = {
  content: string;
  compliance: ComplianceResult;
  logs: LogEvent[];
};

export function GeneratorPage() {
  const prompt = useOsStore((s) => s.prompt);
  const setPrompt = useOsStore((s) => s.setPrompt);
  const output = useOsStore((s) => s.output);
  const setOutput = useOsStore((s) => s.setOutput);
  const compliance = useOsStore((s) => s.compliance);
  const setCompliance = useOsStore((s) => s.setCompliance);
  const setLogs = useOsStore((s) => s.setLogs);

  const gen = useMutation({
    mutationFn: (p: string) => apiPost<GenerateResponse>("/generate", { prompt: p }),
    onSuccess: (res) => {
      setOutput(res.content);
      setCompliance(res.compliance);
      setLogs(res.logs);
      toast.success("Generation complete");
    },
    onError: (e) => toast.error((e as Error).message),
  });

  const onCopy = async () => {
    await navigator.clipboard.writeText(output);
    toast.success("Copied to clipboard");
  };

  return (
    <AppFrame>
      <div className="space-y-6">
        <div>
          <div className="text-sm text-muted-foreground">Content Generator</div>
          <h1 className="text-2xl font-semibold tracking-tight">Ontology-controlled generation</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Planner → Ontology → RAG → Writer → Compliance
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2 rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm font-medium">Input</div>
            <div className="mt-3">
              <Textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe the content you want (channel, length, objective, CTA)."
                className="min-h-[160px] rounded-2xl bg-background/40"
              />
            </div>
            <div className="mt-4 flex items-center gap-3">
              <Button
                className="rounded-2xl"
                disabled={!prompt.trim() || gen.isPending}
                onClick={() => gen.mutate(prompt)}
              >
                {gen.isPending ? "Generating…" : "Generate"}
              </Button>
              <Button
                variant="secondary"
                className="rounded-2xl"
                disabled={!prompt.trim() || gen.isPending}
                onClick={() => gen.mutate(prompt)}
              >
                <RefreshCw className="size-4 mr-2" />
                Regenerate
              </Button>
            </div>
          </Card>

          <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
            <div className="text-sm font-medium">Compliance</div>
            <div className="mt-3">
              {compliance ? (
                <div className="space-y-3">
                  <div className="text-sm">
                    Status:{" "}
                    <span className={compliance.status === "pass" ? "text-emerald-400" : "text-amber-400"}>
                      {compliance.status.toUpperCase()}
                    </span>
                  </div>
                  <div className="text-sm text-muted-foreground">Score: {(compliance.score * 100).toFixed(0)}%</div>
                  <div className="space-y-2">
                    {compliance.issues.map((i) => (
                      <div key={i.code} className="rounded-2xl border border-border/60 bg-background/40 p-3">
                        <div className="text-sm font-medium">{i.message}</div>
                        {i.suggestion && (
                          <div className="mt-1 text-sm text-muted-foreground">{i.suggestion}</div>
                        )}
                      </div>
                    ))}
                    {compliance.issues.length === 0 && (
                      <div className="text-sm text-muted-foreground">No issues detected.</div>
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-sm text-muted-foreground">Generate content to see validation.</div>
              )}
            </div>
          </Card>
        </div>

        <Card className="rounded-3xl p-6 bg-card/40 border-border/60 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="text-sm font-medium">Output</div>
            <Button variant="secondary" className="rounded-2xl" disabled={!output} onClick={onCopy}>
              <Copy className="size-4 mr-2" />
              Copy
            </Button>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.25 }}
            className="mt-4 whitespace-pre-wrap rounded-2xl border border-border/60 bg-background/40 p-4 text-sm leading-relaxed"
          >
            {output || "No output yet."}
          </motion.div>
        </Card>
      </div>
    </AppFrame>
  );
}

