"use client";

import { create } from "zustand";

export type LogEvent = {
  id: string;
  ts: string;
  type: "agent" | "ontology" | "propagation" | "rag" | "system" | "compliance";
  message: string;
  meta?: Record<string, unknown>;
};

export type ComplianceIssue = {
  code: string;
  message: string;
  suggestion?: string | null;
};

export type ComplianceResult = {
  status: "pass" | "fail";
  score: number;
  issues: ComplianceIssue[];
};

type State = {
  tone: string;
  setTone: (tone: string) => void;

  prompt: string;
  setPrompt: (v: string) => void;

  output: string;
  setOutput: (v: string) => void;

  compliance: ComplianceResult | null;
  setCompliance: (v: ComplianceResult | null) => void;

  logs: LogEvent[];
  setLogs: (logs: LogEvent[]) => void;
};

export const useOsStore = create<State>((set) => ({
  tone: "Professional",
  setTone: (tone) => set({ tone }),

  prompt: "",
  setPrompt: (prompt) => set({ prompt }),

  output: "",
  setOutput: (output) => set({ output }),

  compliance: null,
  setCompliance: (compliance) => set({ compliance }),

  logs: [],
  setLogs: (logs) => set({ logs }),
}));

