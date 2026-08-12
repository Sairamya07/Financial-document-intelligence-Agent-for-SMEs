import React from "react";
import { ArrowUpRight, ArrowDownRight } from "lucide-react";

interface MetricCardProps {
    title: string;
    value: string;
    change?: string;
    trend?: "up" | "down" | "neutral";
    timeline?: string;
    icon?: React.ReactNode;
    loading?: boolean;
}

export const MetricCard: React.FC<MetricCardProps> = ({
    title,
    value,
    change,
    trend,
    timeline = "vs last month",
    icon,
    loading = false,
}) => {
    if (loading) {
        return (
            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-soft animate-pulse">
                <div className="flex items-center justify-between">
                    <div className="h-4 w-24 rounded bg-slate-100" />
                    <div className="h-8 w-8 rounded-full bg-slate-100" />
                </div>
                <div className="mt-4 h-8 w-32 rounded bg-slate-150" />
                <div className="mt-2 h-4 w-40 rounded bg-slate-100" />
            </div>
        );
    }

    const isUp = trend === "up";
    const isDown = trend === "down";

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-soft transition-all duration-200 hover:shadow-md">
            <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500 tracking-wider uppercase">{title}</span>
                {icon && (
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-50 text-slate-600 border border-slate-100">
                        {icon}
                    </div>
                )}
            </div>

            <div className="mt-4 flex items-baseline gap-2">
                <span className="text-2xl font-bold tracking-tight text-slate-900">{value}</span>
            </div>

            {(change || trend) && (
                <div className="mt-2 flex items-center gap-1.5 text-xs">
                    {trend && (
                        <span
                            className={`flex items-center gap-0.5 rounded-full px-1.5 py-0.5 font-bold ${isUp
                                    ? "bg-emerald-50 text-emerald-700"
                                    : isDown
                                        ? "bg-rose-50 text-rose-700"
                                        : "bg-slate-50 text-slate-600"
                                }`}
                        >
                            {isUp && <ArrowUpRight className="h-3 w-3" />}
                            {isDown && <ArrowDownRight className="h-3 w-3" />}
                            {change}
                        </span>
                    )}
                    <span className="text-slate-500">{timeline}</span>
                </div>
            )}
        </div>
    );
};
