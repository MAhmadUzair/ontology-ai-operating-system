"use client";

import { Sidebar } from "@/components/os/Sidebar";
import { ActivityPanel } from "@/components/os/ActivityPanel";

export function AppFrame({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex bg-background">
      <Sidebar />
      <main className="flex-1 min-w-0">
        <div className="p-6">{children}</div>
      </main>
      <ActivityPanel />
    </div>
  );
}

