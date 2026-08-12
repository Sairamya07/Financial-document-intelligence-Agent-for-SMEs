import React, { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { UploadCloud, AlertCircle, CheckCircle2, Loader2, X } from "lucide-react";
import { apiService } from "../services/api";

interface UploadZoneProps {
    onUploadComplete: (doc?: any) => void;
}

interface UploadFileState {
    id: string;
    name: string;
    size: number;
    progress: number;
    status: "uploading" | "success" | "error";
    message?: string;
}

export const UploadZone: React.FC<UploadZoneProps> = ({ onUploadComplete }) => {
    const [activeUploads, setActiveUploads] = useState<UploadFileState[]>([]);

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return "0 B";
        const k = 1024;
        const sizes = ["B", "KB", "MB"];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
    };

    const onDrop = useCallback(async (acceptedFiles: File[], rejectedFiles: any[]) => {
        // 1. Handle rejected files immediately to alert user
        const errors: UploadFileState[] = rejectedFiles.map((rejection, index) => {
            let msg = "Invalid file type or size.";
            if (rejection.errors[0]?.code === "file-too-large") {
                msg = "File is too large. Limit is 20 MB.";
            }
            return {
                id: `err-${Date.now()}-${index}`,
                name: rejection.file.name,
                size: rejection.file.size,
                progress: 0,
                status: "error",
                message: msg
            };
        });

        if (errors.length > 0) {
            setActiveUploads((prev) => [...prev, ...errors]);
        }

        if (acceptedFiles.length === 0) return;

        // 2. Queue accepted files for concurrent upload
        const uploadsQueue: UploadFileState[] = acceptedFiles.map((file) => ({
            id: `${file.name}-${Date.now()}`,
            name: file.name,
            size: file.size,
            progress: 0,
            status: "uploading"
        }));

        setActiveUploads((prev) => [...prev, ...uploadsQueue]);

        // Trigger upload processes in parallel
        acceptedFiles.forEach(async (file, idx) => {
            const targetId = uploadsQueue[idx].id;

            // Client-side guard for empty files
            if (file.size === 0) {
                setActiveUploads((prev) =>
                    prev.map((item) =>
                        item.id === targetId
                            ? { ...item, status: "error", progress: 0, message: "Empty file rejected: document carries no contents." }
                            : item
                    )
                );
                return;
            }

            try {
                const uploadedDoc = await apiService.uploadDocument(file, (progressEvent) => {
                    const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    setActiveUploads((prev) =>
                        prev.map((item) =>
                            item.id === targetId ? { ...item, progress: percentCompleted } : item
                        )
                    );
                });

                // Update to success status
                setActiveUploads((prev) =>
                    prev.map((item) =>
                        item.id === targetId
                            ? { ...item, status: "success", progress: 100, message: "Uploaded successfully." }
                            : item
                    )
                );

                // Notify parent to sync history table
                onUploadComplete(uploadedDoc);
            } catch (err: any) {
                console.error(err);
                let detail = "Could not connect to API server.";
                if (err.response?.data) {
                    if (typeof err.response.data.detail === "string") {
                        detail = err.response.data.detail;
                    } else if (Array.isArray(err.response.data.detail)) {
                        detail = err.response.data.detail.map((d: any) => d.msg || JSON.stringify(d)).join(", ");
                    } else if (err.response.data.message) {
                        detail = err.response.data.message;
                    } else {
                        detail = JSON.stringify(err.response.data);
                    }
                } else if (err.message) {
                    detail = err.message;
                }
                setActiveUploads((prev) =>
                    prev.map((item) =>
                        item.id === targetId
                            ? { ...item, status: "error", progress: 0, message: detail }
                            : item
                    )
                );
            }
        });
    }, [onUploadComplete]);

    // Dropzone configuration
    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        maxSize: 20 * 1024 * 1024, // 20 MB size limit
        accept: {
            "application/pdf": [".pdf"],
            "text/csv": [".csv"],
            "application/vnd.ms-excel": [".xls"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
            "image/png": [".png"],
            "image/jpeg": [".jpg", ".jpeg"],
        },
    });

    const clearUploadItem = (itemId: string) => {
        setActiveUploads((prev) => prev.filter((item) => item.id !== itemId));
    };

    const isUploading = activeUploads.some((up) => up.status === "uploading");

    return (
        <div className="w-full space-y-5">
            {/* Drag & Drop Box */}
            <div
                {...getRootProps()}
                className={`flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center cursor-pointer transition-all duration-200 select-none ${isDragActive
                    ? "border-primary bg-primary/5 scale-[1.01]"
                    : isUploading
                        ? "border-slate-205 bg-slate-50 cursor-not-allowed opacity-75"
                        : "border-slate-350 hover:border-slate-400 bg-white"
                    }`}
                style={{ pointerEvents: isUploading ? "none" : "auto" }}
            >
                <input {...getInputProps()} disabled={isUploading} />
                <div className="rounded-full bg-slate-50 border border-slate-100 p-4 transition-all duration-200">
                    <UploadCloud className={`h-8 w-8 transition-colors duration-250 ${isDragActive ? "text-primary" : "text-slate-400"}`} />
                </div>
                <h3 className="mt-4 text-sm font-semibold text-slate-800">
                    {isDragActive ? "Drop documents here..." : "Drag & drop financial documents"}
                </h3>
                <p className="mt-1 text-xs text-slate-500 max-w-xs leading-relaxed">
                    Select or drop PDF, CSV, Excel, or Invoices (PNG, JPEG) up to 20 MB.
                </p>
                <button
                    type="button"
                    disabled={isUploading}
                    className={`mt-4 rounded px-3 py-1.5 text-xs font-bold uppercase tracking-wide border shadow-sm transition-all ${isUploading
                        ? "bg-slate-100 border-slate-200 text-slate-450 cursor-not-allowed"
                        : "bg-white border-slate-250 text-slate-700 hover:bg-slate-50 active:scale-95"
                        }`}
                >
                    {isUploading ? "Uploading..." : "Browse Files"}
                </button>
            </div>

            {/* Upload Details and Progress Panel */}
            {activeUploads.length > 0 && (
                <div className="space-y-3">
                    <div className="flex items-center justify-between px-1">
                        <span className="text-[11px] font-bold text-slate-500 uppercase tracking-widest">Active Batch Processing</span>
                        <button
                            onClick={() => setActiveUploads([])}
                            className="text-[10px] font-semibold text-slate-400 hover:text-slate-650"
                        >
                            Clear Panel
                        </button>
                    </div>

                    <div className="space-y-2 border border-slate-150 rounded-xl bg-white p-3 divide-y divide-slate-100 max-h-64 overflow-y-auto">
                        {activeUploads.map((up, idx) => (
                            <div key={up.id} className={`flex items-start justify-between gap-3 text-xs ${idx > 0 ? "pt-2.5" : ""}`}>
                                <div className="flex items-start gap-2.5 min-w-0 flex-1">
                                    <div className="mt-0.5 shrink-0">
                                        {up.status === "uploading" && (
                                            <Loader2 className="h-4.5 w-4.5 text-primary animate-spin" />
                                        )}
                                        {up.status === "success" && (
                                            <CheckCircle2 className="h-4.5 w-4.5 text-emerald-600" />
                                        )}
                                        {up.status === "error" && (
                                            <AlertCircle className="h-4.5 w-4.5 text-rose-600" />
                                        )}
                                    </div>

                                    <div className="min-w-0 flex-1">
                                        <p className="font-semibold text-slate-800 truncate" title={up.name}>
                                            {up.name}
                                        </p>
                                        <p className="text-[10px] text-slate-450 mt-0.5">
                                            {formatBytes(up.size)}
                                        </p>

                                        {up.status === "uploading" && (
                                            <div className="mt-2 flex items-center gap-2">
                                                <div className="h-1 flex-1 bg-slate-100 rounded-full overflow-hidden">
                                                    <div
                                                        className="h-full bg-primary transition-all duration-200"
                                                        style={{ width: `${up.progress}%` }}
                                                    />
                                                </div>
                                                <span className="text-[9px] font-mono text-slate-450 font-bold shrink-0">{up.progress}%</span>
                                            </div>
                                        )}

                                        {up.message && (
                                            <p className={`text-[10px] mt-1 font-medium select-none ${up.status === "success" ? "text-emerald-700" : "text-rose-600"
                                                }`}>
                                                {up.message}
                                            </p>
                                        )}
                                    </div>
                                </div>

                                <button
                                    type="button"
                                    onClick={() => clearUploadItem(up.id)}
                                    className="rounded p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 shrink-0"
                                >
                                    <X className="h-3.5 w-3.5" />
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};
