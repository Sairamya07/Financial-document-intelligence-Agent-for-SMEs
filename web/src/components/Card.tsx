import React from "react";

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
    title?: string;
    subtitle?: string;
    action?: React.ReactNode;
}

export const Card: React.FC<CardProps> = ({
    children,
    className = "",
    title,
    subtitle,
    action,
    ...props
}) => {
    return (
        <div
            className={`rounded-xl border border-slate-200 bg-white shadow-soft transition-all duration-200 ${className}`}
            {...props}
        >
            {(title || subtitle || action) && (
                <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
                    <div>
                        {title && <h3 className="text-sm font-semibold text-slate-900">{title}</h3>}
                        {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
                    </div>
                    {action && <div className="shrink-0">{action}</div>}
                </div>
            )}
            <div className="p-6">{children}</div>
        </div>
    );
};
