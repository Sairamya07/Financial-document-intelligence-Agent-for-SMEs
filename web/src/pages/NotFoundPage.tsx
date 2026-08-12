import React from "react";
import { Link } from "react-router-dom";
import { AlertCircle, ArrowLeft } from "lucide-react";
import { Button } from "../components/Button";

export const NotFoundPage: React.FC = () => {
    return (
        <div className="flex min-h-[calc(100vh-12rem)] flex-col items-center justify-center text-center">
            <div className="rounded-full bg-rose-50 border border-rose-100 p-4 text-rose-600 shadow-sm">
                <AlertCircle className="h-10 w-10" />
            </div>

            <h1 className="mt-6 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                Page Not Found
            </h1>

            <p className="mt-2.5 text-sm text-slate-500 max-w-sm leading-relaxed">
                The financial page you are looking for does not exist or has been relocated within the Intelligence platform.
            </p>

            <div className="mt-8">
                <Link to="/app/dashboard">
                    <Button variant="primary" icon={<ArrowLeft className="h-4 w-4" />}>
                        Back to Dashboard
                    </Button>
                </Link>
            </div>
        </div>
    );
};
