import React from "react";
import { AlertCircle, CheckCircle, Info, XCircle } from "lucide-react";

interface AlertCardProps {
    type?: "info" | "warning" | "success" | "danger";
    title: string;
    message: string;
    action?: React.ReactNode;
}

export const AlertCard: React.FC<AlertCardProps> = ({
    type = "info",
    title,
    message,
    action,
}) => {
    const styles = {
        info: {
            bg: "bg-blue-50/50 border-blue-100",
            text: "text-blue-800",
            iconColor: "text-blue-500",
            icon: Info,
        },
        warning: {
            bg: "bg-amber-50/50 border-amber-100",
            text: "text-amber-800",
            iconColor: "text-amber-500",
            icon: AlertCircle,
        },
        success: {
            bg: "bg-emerald-50/50 border-emerald-100",
            text: "text-emerald-800",
            iconColor: "text-emerald-500",
            icon: CheckCircle,
        },
        danger: {
            bg: "bg-rose-50/50 border-rose-100",
            text: "text-rose-800",
            iconColor: "text-rose-500",
            icon: XCircle,
        },
    };

    const currentStyle = styles[type];
    const Icon = currentStyle.icon;

    return (
        <div className={`rounded-xl border p-4 flex items-start gap-3.5 transition-all duration-200 ${currentStyle.bg}`}>
            <Icon className={`h-5 w-5 shrink-0 mt-0.5 ${currentStyle.iconColor}`} />
            <div className="flex-1">
                <h4 className={`text-sm font-semibold leading-none ${currentStyle.text}`}>{title}</h4>
                <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{message}</p>
                {action && <div className="mt-3">{action}</div>}
            </div>
        </div>
    );
};
