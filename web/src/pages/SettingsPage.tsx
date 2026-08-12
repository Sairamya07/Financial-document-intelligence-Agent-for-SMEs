import React, { useState } from "react";
import { PageHeader } from "../components/PageHeader";
import { Card } from "../components/Card";
import { Button } from "../components/Button";
import { Save, Key, Database, Folder } from "lucide-react";

export const SettingsPage: React.FC = () => {
    const [apiKey, setApiKey] = useState("");
    const [dbUrl, setDbUrl] = useState("sqlite:///./finance_agent.db");
    const [uploadDir, setUploadDir] = useState("uploads");
    const [saving, setSaving] = useState(false);
    const [saveSuccess, setSaveSuccess] = useState(false);

    const handleSave = (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);
        setSaveSuccess(false);

        // Simulate saving settings (Local Storage or Backend API call)
        setTimeout(() => {
            setSaving(false);
            setSaveSuccess(true);
            setTimeout(() => setSaveSuccess(false), 3000);
        }, 1200);
    };

    return (
        <div className="space-y-8">
            <PageHeader
                title="Settings"
                description="Configure API keys for AI modules, local database connections, and upload paths."
            />

            <div className="max-w-2xl">
                <form onSubmit={handleSave}>
                    <Card
                        title="SME Agent Configurations"
                        subtitle="Parameters control parsing engines and security layers"
                        action={
                            <Button type="submit" variant="primary" isLoading={saving} icon={<Save className="h-4 w-4" />}>
                                Save Changes
                            </Button>
                        }
                    >
                        <div className="space-y-6">

                            {/* OpenAI API Key */}
                            <div className="space-y-2">
                                <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 uppercase tracking-wide">
                                    <Key className="h-4 w-4 text-slate-400" />
                                    OpenAI API Key
                                </label>
                                <input
                                    type="password"
                                    value={apiKey}
                                    onChange={(e) => setApiKey(e.target.value)}
                                    placeholder="sk-or-your-custom-llm-token-here"
                                    className="w-full rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm text-slate-800 placeholder-slate-400 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary shadow-sm"
                                />
                                <p className="text-[11px] text-slate-500">
                                    Required to generate Gap Analysis reports and Forward Risk predictions. Leave empty to run in Sandbox mode.
                                </p>
                            </div>

                            <div className="h-px bg-slate-100" />

                            {/* Database URL */}
                            <div className="space-y-2">
                                <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 uppercase tracking-wide">
                                    <Database className="h-4 w-4 text-slate-400" />
                                    Database URL
                                </label>
                                <input
                                    type="text"
                                    value={dbUrl}
                                    onChange={(e) => setDbUrl(e.target.value)}
                                    className="w-full rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm text-slate-800 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary shadow-sm"
                                />
                                <p className="text-[11px] text-slate-500">
                                    FastAPI SQLAlchemy SQLite connection string. Changes must match the `.env` settings.
                                </p>
                            </div>

                            <div className="h-px bg-slate-100" />

                            {/* Upload Directory */}
                            <div className="space-y-2">
                                <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 uppercase tracking-wide">
                                    <Folder className="h-4 w-4 text-slate-400" />
                                    Upload Directory
                                </label>
                                <input
                                    type="text"
                                    value={uploadDir}
                                    onChange={(e) => setUploadDir(e.target.value)}
                                    className="w-full rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm text-slate-800 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary shadow-sm"
                                />
                                <p className="text-[11px] text-slate-500">
                                    Folder relative path where physical docs are stored upon dropzone upload.
                                </p>
                            </div>

                            {saveSuccess && (
                                <div className="rounded-lg bg-emerald-50 border border-emerald-100 p-3 text-xs font-bold text-emerald-800 text-center transition-all duration-300">
                                    Settings saved successfully! Simulated state synchronized.
                                </div>
                            )}
                        </div>
                    </Card>
                </form>
            </div>
        </div>
    );
};
