import React from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Sparkles, FileText, FileSpreadsheet, FileImage, ShieldCheck } from "lucide-react";
import { Button } from "../components/Button";

export const LandingPage: React.FC = () => {
    return (
        <div className="relative min-h-[calc(100vh-8rem)] overflow-hidden bg-slate-900 text-white rounded-3xl py-12 px-6 sm:px-12 shadow-xl flex flex-col justify-between">
            {/* Background design accents */}
            <div className="absolute top-0 left-1/4 h-[500px] w-[500px] rounded-full bg-blue-600/10 blur-[130px] pointer-events-none" />
            <div className="absolute bottom-10 right-1/4 h-[400px] w-[400px] rounded-full bg-emerald-500/10 blur-[110px] pointer-events-none" />

            <div className="absolute top-6 right-8 flex items-center gap-1.5 text-xs text-blue-300 bg-blue-950/40 border border-blue-800/40 rounded-full px-3 py-1 backdrop-blur-md">
                <Sparkles className="h-3.5 w-3.5 text-amber-400" />
                <span>AI-Powered Insights</span>
            </div>

            {/* Hero Section */}
            <div className="max-w-3xl py-16 text-left z-10">
                <h1 className="text-4xl font-extrabold tracking-tight sm:text-6xl text-white leading-tight">
                    AI Financial <span className="bg-gradient-to-r from-blue-400 via-indigo-300 to-emerald-400 bg-clip-text text-transparent">Assistant</span>
                </h1>
                <p className="mt-6 text-lg sm:text-xl text-slate-300 leading-relaxed max-w-2xl font-light">
                    Upload your financial documents and receive an easy-to-understand business report in less than one minute.
                </p>
                <div className="mt-10 flex flex-wrap gap-4">
                    <Link to="/upload">
                        <Button variant="primary" className="h-14 px-8 text-base rounded-2xl shadow-lg shadow-blue-600/20 hover:scale-[1.02] active:scale-[0.98] transition-all duration-200" icon={<ArrowRight className="h-5 w-5" />}>
                            Upload Documents
                        </Button>
                    </Link>
                </div>
            </div>

            {/* Supported Files Section */}
            <div className="mt-12 border-t border-slate-800/60 pt-8 z-10">
                <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-1.5">
                    <ShieldCheck className="h-4 w-4 text-emerald-450" />
                    Supported Documents & Statements
                </h3>
                <div className="flex flex-wrap gap-2.5">
                    {[
                        { label: "PDF", type: "file" },
                        { label: "Excel", type: "sheet" },
                        { label: "CSV", type: "sheet" },
                        { label: "Images", type: "image" },
                        { label: "Bank Statements", type: "statement" },
                        { label: "Invoices", type: "invoice" },
                        { label: "Balance Sheets", type: "statement" },
                        { label: "Cash Flow", type: "statement" },
                        { label: "Profit & Loss", type: "statement" }
                    ].map((item, idx) => (
                        <div key={idx} className="flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/50 px-3.5 py-2 text-xs font-medium text-slate-350 hover:bg-slate-850 hover:border-slate-700 transition-colors select-none">
                            {item.type === "file" && <FileText className="h-3.5 w-3.5 text-blue-400" />}
                            {item.type === "sheet" && <FileSpreadsheet className="h-3.5 w-3.5 text-emerald-450" />}
                            {item.type === "image" && <FileImage className="h-3.5 w-3.5 text-indigo-400" />}
                            {["statement", "invoice"].includes(item.type) && <span className="h-1.5 w-1.5 rounded-full bg-blue-500" />}
                            <span>{item.label}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* Footer */}
            <div className="mt-12 flex flex-col md:flex-row md:items-center justify-between gap-4 text-slate-500 text-xs">
                <div>
                    Designed for startups, store owners, restaurants, and builders without finance knowledge.
                </div>
                <div>
                    © {new Date().getFullYear()} AI Financial Assistant. Simple. Powerful. Transparent.
                </div>
            </div>
        </div>
    );
};

