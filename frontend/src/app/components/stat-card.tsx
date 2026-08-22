"use client";

import { ReactNode } from "react";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: ReactNode;
  iconClassName?: string;
  valueClassName?: string;
}

export default function StatCard({
  title,
  value,
  subtitle,
  icon,
  iconClassName = "bg-blue-500/10 text-blue-400",
  valueClassName = "text-white",
}: StatCardProps) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 p-5 transition-all duration-300 hover:-translate-y-1 hover:border-slate-700 hover:shadow-xl hover:shadow-black/20">
      
      {/* Background Glow */}
      <div className="pointer-events-none absolute -right-8 -top-8 h-24 w-24 rounded-full bg-blue-500/5 blur-2xl transition-all duration-300 group-hover:bg-blue-500/10" />

      <div className="relative flex items-start justify-between">
        
        {/* Text */}
        <div>
          <p className="text-sm font-medium text-slate-400">
            {title}
          </p>

          <p
            className={`mt-3 text-3xl font-bold tracking-tight ${valueClassName}`}
          >
            {value}
          </p>

          {subtitle && (
            <p className="mt-2 text-xs text-slate-500">
              {subtitle}
            </p>
          )}
        </div>

        {/* Icon */}
        <div
          className={`flex h-11 w-11 items-center justify-center rounded-xl ${iconClassName}`}
        >
          {icon}
        </div>
      </div>
    </div>
  );
}