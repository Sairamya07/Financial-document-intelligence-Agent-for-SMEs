import React from "react";

interface PageHeaderProps {
    title: string;
    description?: string;
    action?: React.ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({
    title,
    description,
    action,
}) => {
    return (
        <div className="flex flex-col gap-1 border-b border-slate-200 pb-5 sm:flex-row sm:items-center sm:justify-between sm:gap-4 mb-8">
            <div>
                <h2 className="text-2xl font-bold tracking-tight text-slate-900">{title}</h2>
                {description && (
                    <p className="text-sm text-slate-500 mt-1">{description}</p>
                )}
            </div>
            {action && <div className="shrink-0 mt-4 sm:mt-0">{action}</div>}
        </div>
    );
};
