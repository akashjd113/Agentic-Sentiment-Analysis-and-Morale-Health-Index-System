"use client";

import {
  LayoutDashboard,
  MessageSquareText,
  Sparkles,
  History,
  X,
  Brain,
} from "lucide-react";

interface SidebarProps {
  activePage: string;
  setActivePage: (page: string) => void;
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;
}

export default function Sidebar({
  activePage,
  setActivePage,
  sidebarOpen,
  setSidebarOpen,
}: SidebarProps) {
  const menuItems = [
    {
      id: "dashboard",
      label: "Dashboard",
      icon: LayoutDashboard,
    },
    {
      id: "analyze",
      label: "Analyze Feedback",
      icon: MessageSquareText,
    },
    {
      id: "insights",
      label: "AI Insights",
      icon: Sparkles,
    },
    {
      id: "recent",
      label: "Recent Feedback",
      icon: History,
    },
  ];

  const handleNavigation = (page: string) => {
    setActivePage(page);
    setSidebarOpen(false);
  };

  return (
    <>
      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed left-0 top-0 z-50
          flex h-screen w-72 flex-col
          border-r border-slate-800
          bg-slate-950
          transition-transform duration-300
          lg:translate-x-0
          ${
            sidebarOpen
              ? "translate-x-0"
              : "-translate-x-full"
          }
        `}
      >
        {/* Logo */}
        <div className="flex h-20 items-center justify-between border-b border-slate-800 px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 shadow-lg shadow-blue-500/20">
              <Brain className="h-5 w-5 text-white" />
            </div>

            <div>
              <h1 className="text-lg font-bold text-white">
                MoraleAI
              </h1>

              <p className="text-xs text-slate-500">
                AI Analytics
              </p>
            </div>
          </div>

          {/* Close button - mobile */}
          <button
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-2 text-slate-400 transition hover:bg-slate-800 hover:text-white lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation */}
        <div className="flex-1 px-4 py-6">
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
            Main Menu
          </p>

          <nav className="space-y-2">
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activePage === item.id;

              return (
                <button
                  key={item.id}
                  onClick={() => handleNavigation(item.id)}
                  className={`
                    group flex w-full items-center gap-3
                    rounded-xl px-4 py-3
                    text-sm font-medium
                    transition-all duration-200
                    ${
                      isActive
                        ? "bg-blue-600/15 text-blue-400 shadow-sm"
                        : "text-slate-400 hover:bg-slate-900 hover:text-white"
                    }
                  `}
                >
                  <Icon
                    className={`
                      h-5 w-5 transition
                      ${
                        isActive
                          ? "text-blue-400"
                          : "text-slate-500 group-hover:text-slate-300"
                      }
                    `}
                  />

                  <span>{item.label}</span>

                  {isActive && (
                    <span className="ml-auto h-2 w-2 rounded-full bg-blue-400 shadow-lg shadow-blue-400/50" />
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        {/* System Status */}
        <div className="border-t border-slate-800 p-4">
          <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
            <div className="flex items-center gap-2">
              <span className="relative flex h-2.5 w-2.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-50" />
                <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-emerald-400" />
              </span>

              <span className="text-sm font-medium text-emerald-400">
                AI System Online
              </span>
            </div>

            <p className="mt-2 text-xs leading-relaxed text-slate-500">
              Sentiment, emotion and MHI models are ready.
            </p>
          </div>
        </div>
      </aside>
    </>
  );
}