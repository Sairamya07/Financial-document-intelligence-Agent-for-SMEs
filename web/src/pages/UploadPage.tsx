import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UploadZone } from "../components/UploadZone";
import { PageHeader } from "../components/PageHeader";
import { Card } from "../components/Card";
import { apiService, Document } from "../services/api";
import {
    FileText,
    FileSpreadsheet,
    FileImage,
    Calendar,
    HardDrive,
    Trash2,
    Clock,
    CheckCircle,
    AlertCircle
} from "lucide-react";
import { Button } from "../components/Button";

export const UploadPage: React.FC = () => {
    const navigate = useNavigate();
    const [documents, setDocuments] = useState<Document[]>([]);
    const [loading, setLoading] = useState(true);
    const [deletingId, setDeletingId] = useState<number | null>(null);

    const fetchDocuments = async () => {
        try {
            const docs = await apiService.getDocuments();
            setDocuments(docs);
        } catch (err) {
            console.error("Failed to load documents", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchDocuments();
    }, []);

    const handleUploadSuccess = (doc?: any) => {
        fetchDocuments();
        if (doc) {
            navigate(`/app/report?docId=${doc.id}`);
        }
    };

    const handleDelete = async (id: number) => {
        if (!confirm("Are you sure you want to delete this file? This will remove its insights.")) return;
        setDeletingId(id);
        try {
            await apiService.deleteDocument(id);
            setDocuments((prev) => prev.filter((d) => d.id !== id));
        } catch (err) {
            console.error("Failed to delete document", err);
        } finally {
            setDeletingId(null);
        }
    };

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return "0 Bytes";
        const k = 1024;
        const decimals = 1;
        const sizes = ["Bytes", "KB", "MB"];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(decimals)) + " " + sizes[i];
    };

    // Helper to match icons to file extension types
    const getFileIcon = (ext: string) => {
        const cleanExt = ext.toLowerCase();

        if (cleanExt === ".pdf") {
            return (
                <div className="rounded-xl bg-rose-50 border border-rose-100 p-2 text-rose-500 shadow-sm shrink-0">
                    <FileText className="h-5 w-5" />
                </div>
            );
        }

        if (cleanExt === ".csv") {
            return (
                <div className="rounded-xl bg-teal-50 border border-teal-100 p-2 text-teal-600 shadow-sm shrink-0">
                    <FileSpreadsheet className="h-5 w-5" />
                </div>
            );
        }

        if (cleanExt === ".xls" || cleanExt === ".xlsx") {
            return (
                <div className="rounded-xl bg-emerald-50 border border-emerald-100 p-2 text-emerald-600 shadow-sm shrink-0">
                    <FileSpreadsheet className="h-5 w-5" />
                </div>
            );
        }

        if ([".png", ".jpg", ".jpeg"].includes(cleanExt)) {
            return (
                <div className="rounded-xl bg-blue-50 border border-blue-105 p-2 text-blue-500 shadow-sm shrink-0">
                    <FileImage className="h-5 w-5" />
                </div>
            );
        }

        return (
            <div className="rounded-xl bg-slate-50 border border-slate-100 p-2 text-slate-550 shadow-sm shrink-0">
                <FileText className="h-5 w-5" />
            </div>
        );
    };

    const getStatusBadge = (status: string, procStatus: string) => {
        const checkState = (status || "").toLowerCase();
        const subCheckState = (procStatus || "").toLowerCase();

        if (checkState === "failed" || subCheckState === "failed") {
            return (
                <span className="inline-flex items-center gap-1 rounded-xl bg-rose-50 px-3 py-1 text-xs font-semibold text-rose-700 border border-rose-100 shrink-0 select-none">
                    <AlertCircle className="h-3 w-3" />
                    Failed
                </span>
            );
        }

        if (subCheckState === "completed" || checkState === "processed" || checkState === "analyzed") {
            return (
                <span className="inline-flex items-center gap-1 rounded-xl bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700 border border-emerald-100 shrink-0 select-none">
                    <CheckCircle className="h-3 w-3" />
                    Ready
                </span>
            );
        }

        return (
            <span className="inline-flex items-center gap-1 rounded-xl bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700 border border-blue-100 shrink-0 select-none">
                <Clock className="h-3 w-3 animate-pulse text-blue-450" />
                Processing
            </span>
        );
    };

    return (
        <div className="space-y-8 max-w-7xl mx-auto">
            <PageHeader
                title="Upload Documents"
                description="Upload your business documents or statements to generate an easy-to-understand health report."
            />

            <div className="grid gap-8 lg:grid-cols-3">
                {/* Left Upload Panel Section */}
                <div className="lg:col-span-1 space-y-6">
                    <Card title="Upload Files" subtitle="Select or drag files here to start">
                        <UploadZone onUploadComplete={handleUploadSuccess} />
                    </Card>

                    <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 shadow-sm">
                        <h4 className="text-xs font-bold text-slate-700 uppercase tracking-widest">Supported Formats</h4>
                        <div className="mt-3.5 space-y-3 text-xs text-slate-600">
                            <div className="flex items-center justify-between">
                                <span className="font-semibold text-slate-700">Financial Reports</span>
                                <span className="font-mono bg-white border border-slate-200 px-2 py-0.5 rounded text-[10px] text-slate-500">PDF</span>
                            </div>
                            <div className="flex items-center justify-between border-t border-slate-100 pt-2.5">
                                <span className="font-semibold text-slate-700">Spreadsheets</span>
                                <span className="font-mono bg-white border border-slate-200 px-2 py-0.5 rounded text-[10px] text-slate-500">CSV / XLSX</span>
                            </div>
                            <div className="flex items-center justify-between border-t border-slate-100 pt-2.5">
                                <span className="font-semibold text-slate-700">Ledger Images</span>
                                <span className="font-mono bg-white border border-slate-200 px-2 py-0.5 rounded text-[10px] text-slate-500">PNG / JPEG</span>
                            </div>
                            <div className="flex items-center justify-between border-t border-slate-150 pt-2.5">
                                <span className="font-semibold text-slate-800">Maximum Upload Size</span>
                                <span className="font-bold text-slate-800">20 MB per file</span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Right Uploaded Documents Logs Directory */}
                <div className="lg:col-span-2">
                    <Card title="Recent Uploads" subtitle="Your files and processing status">
                        {loading ? (
                            <div className="flex h-48 items-center justify-center">
                                <div className="h-8 w-8 animate-spin rounded-full border-4 border-slate-200 border-t-blue-600" />
                            </div>
                        ) : documents.length === 0 ? (
                            <div className="flex h-48 flex-col items-center justify-center text-center">
                                <FileText className="h-10 w-10 text-slate-300" />
                                <p className="mt-4 text-sm font-semibold text-slate-600">No documents uploaded yet</p>
                                <p className="mt-1 text-xs text-slate-400">Upload worksheets through the zone to start the AI analysis.</p>
                            </div>
                        ) : (
                            <div className="divide-y divide-slate-100 -mx-6 -my-4">
                                {documents.map((doc) => (
                                    <div key={doc.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-5 hover:bg-slate-50/50 transition-colors">
                                        <div className="flex items-start gap-3.5 min-w-0 flex-1">
                                            {getFileIcon(doc.extension)}
                                            <div className="space-y-0.5 min-w-0 flex-1">
                                                <p className="text-sm font-semibold text-slate-900 leading-none truncate" title={doc.original_filename}>
                                                    {doc.original_filename}
                                                </p>
                                                <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-500 mt-1.5">
                                                    <span className="flex items-center gap-1">
                                                        <HardDrive className="h-3 w-3 text-slate-400" />
                                                        {formatBytes(doc.size)}
                                                    </span>
                                                    <span className="flex items-center gap-1">
                                                        <Calendar className="h-3 w-3 text-slate-400" />
                                                        {new Date(doc.uploaded_at).toLocaleString()}
                                                    </span>
                                                    <span className="font-mono text-[10px] text-slate-400 uppercase bg-slate-100 px-1 py-0.5 rounded border border-slate-200">
                                                        {doc.extension.substring(1) || "FILE"}
                                                    </span>
                                                </div>
                                            </div>
                                        </div>

                                        <div className="flex items-center gap-3.5 justify-between sm:justify-end">
                                            {getStatusBadge(doc.status, doc.processing_status)}
                                            <Button
                                                variant="secondary"
                                                className="h-8 w-8 !p-0 border-slate-200 text-slate-400 hover:text-danger hover:border-danger rounded-xl"
                                                isLoading={deletingId === doc.id}
                                                onClick={() => handleDelete(doc.id)}
                                            >
                                                <Trash2 className="h-4 w-4" />
                                            </Button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </Card>
                </div>
            </div>
        </div>
    );
};

