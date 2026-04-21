"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { Bot, LayoutDashboard, Network, ScrollText, Sparkles } from "lucide-react";

const nav = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/generator", label: "Content Generator", icon: Sparkles },
  { href: "/ontology", label: "Ontology Graph", icon: Network },
  { href: "/logs", label: "Logs", icon: ScrollText },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="w-72 shrink-0 border-r border-border/60 bg-card/30 backdrop-blur supports-[backdrop-filter]:bg-card/20">
      <div className="p-6">
        <div className="flex items-center gap-3">
          <div className="size-10 rounded-2xl bg-gradient-to-br from-indigo-500 to-blue-500 shadow-sm grid place-items-center">
            <Bot className="size-5 text-white" />
          </div>
          <div className="leading-tight">
            <div className="font-semibold">Ontology AI OS</div>
            <div className="text-xs text-muted-foreground">Brand + Agents + Propagation</div>
          </div>
        </div>
      </div>

      <nav className="px-3 pb-6">
        {nav.map(({ href, label, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-3 rounded-2xl px-3 py-2.5 text-sm transition",
                active
                  ? "bg-indigo-500/15 text-foreground ring-1 ring-indigo-500/20"
                  : "text-muted-foreground hover:text-foreground hover:bg-muted/40"
              )}
            >
              <Icon className="size-4" />
              {label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

