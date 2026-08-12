import React from "react";
import { Loader2 } from "lucide-react";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: "primary" | "secondary" | "danger" | "ghost";
    isLoading?: boolean;
    icon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
    children,
    className = "",
    variant = "primary",
    isLoading = false,
    icon,
    disabled,
    ...props
}) => {
    const baseStyles = "inline-flex items-center justify-center gap-2 rounded-lg text-sm font-semibold transition-all duration-200 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 disabled:pointer-events-none disabled:opacity-50 h-10 px-4 py-2";

    const variants = {
        primary: "bg-primary text-white hover:bg-primary-light shadow-sm shadow-primary/20 focus-visible:outline-primary",
        secondary: "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50 focus-visible:outline-slate-300",
        danger: "bg-danger text-white hover:bg-danger-light shadow-sm shadow-danger/20 focus-visible:outline-danger",
        ghost: "text-slate-600 hover:bg-slate-50 hover:text-slate-900 focus-visible:outline-slate-200",
    };

    return (
        <button
            disabled={disabled || isLoading}
            className={`${baseStyles} ${variants[variant]} ${className}`}
            {...props}
        >
            {isLoading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
                icon && <span className="shrink-0">{icon}</span>
            )}
            {children}
        </button>
    );
};
