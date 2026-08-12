import React, { useEffect, useState, useMemo } from "react";
import { jsPDF } from "jspdf";
import { useSearchParams } from "react-router-dom";
import { Button } from "../components/Button";
import { apiService, Document } from "../services/api";
import { motion, AnimatePresence } from "framer-motion";
import {
    Download,
    FileText,
    Percent,
    Search,
    ShieldAlert,
    AlertTriangle,
    ChevronDown,
    FileCheck,
    Loader2,
    X,
    Sparkles,
    HelpCircle,
    MessageSquare,
    Edit,
    Trash2
} from "lucide-react";

interface MissingInfoItem {
    item: string;
    importance: string;
    blocked: string;
}

interface WatchItem {
    flag: string;
    description: string;
}

const LOADING_STEPS = [
    "Reading documents...",
    "Understanding financial information...",
    "Preparing your business summary...",
    "Generating recommendations...",
    "Almost finished..."
];

const AccordionCard: React.FC<{
    icon: React.ReactNode;
    title: string;
    description: string;
    isOpen: boolean;
    onToggle: () => void;
    children: React.ReactNode;
}> = ({ icon, title, description, isOpen, onToggle, children }) => {
    return (
        <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden transition-all duration-200">
            <button
                type="button"
                onClick={onToggle}
                className="w-full flex items-center justify-between p-5 text-left hover:bg-slate-50/50 transition-colors focus:outline-none"
            >
                <div className="flex items-start gap-4">
                    <div className="p-2.5 bg-blue-50/60 rounded-xl text-blue-600 shrink-0">
                        {icon}
                    </div>
                    <div>
                        <h3 className="text-base font-bold text-slate-800 flex items-center gap-2">
                            {title}
                        </h3>
                        <p className="text-xs text-slate-500 mt-1 font-medium leading-relaxed font-semibold">
                            {description}
                        </p>
                    </div>
                </div>
                <div className="p-2 rounded-xl hover:bg-slate-100 transition-colors">
                    <ChevronDown
                        className={`h-5 w-5 text-slate-400 transition-transform duration-200 ${isOpen ? "rotate-180" : ""
                            }`}
                    />
                </div>
            </button>
            <AnimatePresence initial={false}>
                {isOpen && (
                    <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.2, ease: "easeInOut" }}
                    >
                        <div className="border-t border-slate-100 p-6 bg-slate-50/10">
                            {children}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

export const ReportPage: React.FC = () => {
    const [searchParams, setSearchParams] = useSearchParams();
    const docParam = searchParams.get("docId");

    const [documents, setDocuments] = useState<Document[]>([]);
    const [selectedDocId, setSelectedDocId] = useState<number | null>(null);
    const [report, setReport] = useState<any | null>(null);
    const [loading, setLoading] = useState(false);
    const [loadingDocs, setLoadingDocs] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const [searchQuery, setSearchQuery] = useState("");
    const [loadingStep, setLoadingStep] = useState(0);

    // Accordion states for the sections
    const [openSections, setOpenSections] = useState<Record<string, boolean>>({
        status: true,
        gaps: false,
        insights: false,
        chat: false
    });

    const [chatInput, setChatInput] = useState("");
    interface ChatMessage {
        id: string;
        role: "user" | "assistant";
        text: string;
        timestamp: string;
    }
    const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
    const [chatLoading, setChatLoading] = useState(false);
    const [editingMessageId, setEditingMessageId] = useState<string | null>(null);
    const [editValue, setEditValue] = useState("");
    const chatEndRef = React.useRef<HTMLDivElement>(null);

    const getUserId = () => {
        try {
            const userStr = localStorage.getItem("user");
            if (userStr) {
                const u = JSON.parse(userStr);
                return u.id || "guest";
            }
        } catch (e) {
            console.error("Failed to parse user", e);
        }
        return "guest";
    };

    const saveChatHistory = (messages: ChatMessage[]) => {
        if (!selectedDocId) return;
        const userId = getUserId();
        localStorage.setItem(`chat_history_${userId}_${selectedDocId}`, JSON.stringify(messages));
    };

    // Auto scroll to latest message
    useEffect(() => {
        chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [chatMessages, chatLoading]);

    // Load chat history from localStorage
    useEffect(() => {
        if (!selectedDocId) return;
        const userId = getUserId();
        const stored = localStorage.getItem(`chat_history_${userId}_${selectedDocId}`);
        if (stored) {
            try {
                setChatMessages(JSON.parse(stored));
            } catch (e) {
                console.error(e);
            }
        } else {
            setChatMessages([
                {
                    id: "welcome",
                    role: "assistant",
                    text: "Hello! Ask me any questions about the uploaded financial document.",
                    timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                }
            ]);
        }
    }, [selectedDocId]);

    const triggerSendMessage = async (text: string) => {
        if (!text.trim() || !selectedDocId) return;
        
        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const userMsg: ChatMessage = {
            id: Date.now().toString() + "-" + Math.random().toString(36).substr(2, 9),
            role: "user",
            text: text.trim(),
            timestamp
        };
        
        const newMessages = [...chatMessages, userMsg];
        setChatMessages(newMessages);
        saveChatHistory(newMessages);
        setChatLoading(true);
        
        try {
            const res = await apiService.chatWithDocument(selectedDocId, userMsg.text);
            const botMsg: ChatMessage = {
                id: (Date.now() + 1).toString() + "-" + Math.random().toString(36).substr(2, 9),
                role: "assistant",
                text: res.answer,
                timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            };
            const finalMessages = [...newMessages, botMsg];
            setChatMessages(finalMessages);
            saveChatHistory(finalMessages);
        } catch (err) {
            console.error("Chat error:", err);
            const botMsg: ChatMessage = {
                id: (Date.now() + 1).toString() + "-" + Math.random().toString(36).substr(2, 9),
                role: "assistant",
                text: "Unable to process your request. Please try again.",
                timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            };
            const finalMessages = [...newMessages, botMsg];
            setChatMessages(finalMessages);
            saveChatHistory(finalMessages);
        } finally {
            setChatLoading(false);
        }
    };

    const handleChatSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!chatInput.trim()) return;
        const text = chatInput.trim();
        setChatInput("");
        await triggerSendMessage(text);
    };

    const handleEditMessage = async (msgId: string, newText: string) => {
        if (!newText.trim() || !selectedDocId) return;
        
        const updatedMessages = [...chatMessages];
        const index = updatedMessages.findIndex(m => m.id === msgId);
        if (index === -1) return;
        
        // Update user message
        updatedMessages[index].text = newText;
        
        // Prepare assistant message slot
        let assistantIndex = index + 1;
        let assistantMsgExists = assistantIndex < updatedMessages.length && updatedMessages[assistantIndex].role === "assistant";
        
        if (!assistantMsgExists) {
            const botMsg: ChatMessage = {
                id: (Date.now() + 1).toString() + "-" + Math.random().toString(36).substr(2, 9),
                role: "assistant",
                text: "",
                timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            };
            updatedMessages.splice(assistantIndex, 0, botMsg);
        }
        
        setChatMessages(updatedMessages);
        saveChatHistory(updatedMessages);
        setChatLoading(true);
        setEditingMessageId(null);
        
        try {
            const res = await apiService.chatWithDocument(selectedDocId, newText);
            const finalMessages = [...updatedMessages];
            const finalIndex = finalMessages.findIndex(m => m.id === msgId);
            if (finalIndex !== -1) {
                let finalAssistantIndex = finalIndex + 1;
                if (finalAssistantIndex < finalMessages.length && finalMessages[finalAssistantIndex].role === "assistant") {
                    finalMessages[finalAssistantIndex].text = res.answer;
                    finalMessages[finalAssistantIndex].timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                }
            }
            setChatMessages(finalMessages);
            saveChatHistory(finalMessages);
        } catch (err) {
            console.error("Edit chat error:", err);
        } finally {
            setChatLoading(false);
        }
    };

    const handleDeleteMessage = (msgId: string) => {
        const newMessages = chatMessages.filter(m => m.id !== msgId);
        setChatMessages(newMessages);
        saveChatHistory(newMessages);
    };

    const handleClearChat = () => {
        if (window.confirm("Are you sure you want to clear all chat history?")) {
            setChatMessages([]);
            const userId = getUserId();
            if (selectedDocId) {
                localStorage.removeItem(`chat_history_${userId}_${selectedDocId}`);
            }
        }
    };

    const toggleSection = (section: string) => {
        setOpenSections(prev => ({
            ...prev,
            [section]: !prev[section]
        }));
    };

    // Load initial document list
    useEffect(() => {
        const fetchDocs = async () => {
            try {
                const list = await apiService.getDocuments();
                setDocuments(list);
                if (list.length > 0) {
                    if (docParam) {
                        setSelectedDocId(Number(docParam));
                    } else {
                        setSelectedDocId(list[0].id);
                    }
                }
            } catch (err) {
                console.error("Failed to load documents", err);
            } finally {
                setLoadingDocs(false);
            }
        };
        fetchDocs();
    }, [docParam]);

    // Load report when selected document changes
    useEffect(() => {
        if (selectedDocId === null) return;
        setSearchParams({ docId: String(selectedDocId) });

        let isMounted = true;
        let intervalId: any = null;

        const loadReportAndPoll = async () => {
            setLoading(true);
            setError(null);
            try {
                // Check status first
                let statusRes = await apiService.getReportStatus(selectedDocId);
                let currentStatus = statusRes.status;

                if (currentStatus === "Not Started") {
                    // Trigger analysis if not started
                    await apiService.triggerAnalysis(selectedDocId);
                    currentStatus = "Pending";
                }

                if (currentStatus === "Completed") {
                    const data = await apiService.getReport(selectedDocId);
                    if (isMounted) {
                        setReport(data);
                        setLoading(false);
                    }
                } else if (currentStatus === "Failed") {
                    if (isMounted) {
                        setError("Analysis failed for this document.");
                        setReport(null);
                        setLoading(false);
                    }
                } else {
                    // Status is Pending or Running. Keep loading = true, and start polling.
                    if (isMounted) {
                        setReport(null);
                    }
                    intervalId = setInterval(async () => {
                        try {
                            const pollRes = await apiService.getReportStatus(selectedDocId);
                            if (!isMounted) return;

                            if (pollRes.status === "Completed") {
                                clearInterval(intervalId);
                                const data = await apiService.getReport(selectedDocId);
                                if (isMounted) {
                                    setReport(data);
                                    setLoading(false);
                                }
                            } else if (pollRes.status === "Failed") {
                                clearInterval(intervalId);
                                if (isMounted) {
                                    setError("Analysis failed for this document.");
                                    setReport(null);
                                    setLoading(false);
                                }
                            }
                        } catch (pollErr) {
                            console.error("Error polling report status", pollErr);
                        }
                    }, 1000);
                }
            } catch (err: any) {
                console.error("Failed to load report", err);
                if (isMounted) {
                    const detail = err.response?.data?.detail || "No report generated yet for this document.";
                    setError(detail);
                    setReport(null);
                    setLoading(false);
                }
            }
        };

        loadReportAndPoll();

        return () => {
            isMounted = false;
            if (intervalId) clearInterval(intervalId);
        };
    }, [selectedDocId]);

    // Custom loader step tick
    useEffect(() => {
        let intervalId: any;
        if (loading) {
            setLoadingStep(0);
            intervalId = setInterval(() => {
                setLoadingStep((prev) => (prev < 4 ? prev + 1 : prev));
            }, 1800);
        } else {
            setLoadingStep(0);
        }
        return () => {
            if (intervalId) clearInterval(intervalId);
        };
    }, [loading]);

    const handleDownloadPDF = () => {
        if (!report) return;
        const docName = documents.find(d => d.id === selectedDocId)?.original_filename || "N/A";
        const dateStr = new Date().toLocaleString();

        const doc = new jsPDF({
            orientation: "portrait",
            unit: "pt",
            format: "a4"
        });

        let y = 50;
        const margin = 50;
        const pageWidth = doc.internal.pageSize.getWidth();
        const pageHeight = doc.internal.pageSize.getHeight();
        const contentWidth = pageWidth - 2 * margin;

        const checkPageOverflow = (neededHeight: number) => {
            if (y + neededHeight > pageHeight - 50) {
                doc.addPage();
                y = 50;
            }
        };

        const drawFooter = () => {
            const totalPages = (doc as any).internal.getNumberOfPages();
            for (let i = 1; i <= totalPages; i++) {
                doc.setPage(i);
                doc.setFont("helvetica", "normal");
                doc.setFontSize(8);
                doc.setTextColor(150, 150, 150);
                doc.text("Generated by AI Financial Analyst", margin, pageHeight - 30);
                doc.text(`Page ${i} of ${totalPages}`, pageWidth - margin - 50, pageHeight - 30);
            }
        };

        // Title
        doc.setFont("helvetica", "bold");
        doc.setFontSize(20);
        doc.setTextColor(30, 41, 59); // Slate-800
        doc.text("Financial Document Intelligence Report", margin, y);
        y += 25;

        // Divider Line
        doc.setDrawColor(226, 232, 240); // Slate-200
        doc.setLineWidth(1.5);
        doc.line(margin, y, pageWidth - margin, y);
        y += 20;

        // Document Details
        doc.setFont("helvetica", "normal");
        doc.setFontSize(10);
        doc.setTextColor(100, 116, 139); // Slate-500
        doc.text(`Document Name: ${docName}`, margin, y);
        doc.text(`Generated At: ${dateStr}`, pageWidth - margin - 180, y);
        y += 35;

        // AI Summary Section
        checkPageOverflow(100);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(14);
        doc.setTextColor(37, 99, 235); // Blue-600
        doc.text("AI Summary", margin, y);
        y += 15;

        doc.setFont("helvetica", "normal");
        doc.setFontSize(10);
        doc.setTextColor(51, 65, 85); // Slate-700
        const summaryText = analysisData.executive_summary || businessConditionNarrative;
        const splitSummary = doc.splitTextToSize(summaryText, contentWidth);
        doc.text(splitSummary, margin, y);
        y += splitSummary.length * 12 + 25;

        // Financial Metrics Table Title
        checkPageOverflow(150);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(14);
        doc.setTextColor(37, 99, 235);
        doc.text("Current Financial Status", margin, y);
        y += 15;

        // Draw Metrics Table Grid
        doc.setFillColor(248, 250, 252); // Slate-50
        doc.rect(margin, y, contentWidth, 20, "F");
        doc.setFont("helvetica", "bold");
        doc.setFontSize(9);
        doc.setTextColor(71, 85, 105);
        doc.text("Metric", margin + 10, y + 13);
        doc.text("Value", margin + 250, y + 13);
        y += 20;

        const metricsList = [
            { label: "Revenue", value: formatCurrency(revenue) },
            { label: "Expenses", value: formatCurrency(opex) },
            { label: "Net Profit", value: formatCurrency(netProfit) },
            { label: "Cash Flow", value: netProfit >= 0 ? "Positive" : "Under Pressure" },
            { label: "Business Health", value: healthData.rating }
        ];

        doc.setFont("helvetica", "normal");
        doc.setFontSize(9);
        doc.setTextColor(51, 65, 85);
        metricsList.forEach(m => {
            doc.rect(margin, y, contentWidth, 20);
            if (m.label === "Net Profit") {
                doc.setFont("helvetica", "bold");
            } else {
                doc.setFont("helvetica", "normal");
            }
            doc.text(m.label, margin + 10, y + 13);
            doc.text(m.value, margin + 250, y + 13);
            y += 20;
        });
        y += 25;

        // Gap Detection Section
        checkPageOverflow(120);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(14);
        doc.setTextColor(37, 99, 235);
        doc.text("Gap Detection", margin, y);
        y += 15;

        doc.setFont("helvetica", "normal");
        doc.setFontSize(9);
        doc.setTextColor(51, 65, 85);
        if (missingInfoList.length === 0) {
            doc.text("No missing information detected. All required documents are present.", margin, y);
            y += 15;
        } else {
            missingInfoList.forEach(g => {
                checkPageOverflow(35);
                doc.setFont("helvetica", "bold");
                doc.text(`• Missing Document: ${g.item}`, margin, y);
                doc.setFont("helvetica", "normal");
                const gapDesc = `Reason: ${g.importance || "N/A"}`;
                const splitGapDesc = doc.splitTextToSize(gapDesc, contentWidth - 20);
                doc.text(splitGapDesc, margin + 10, y + 12);
                y += splitGapDesc.length * 11 + 15;
            });
        }
        y += 25;

        // Forward Looking Flags Section
        checkPageOverflow(120);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(14);
        doc.setTextColor(37, 99, 235);
        doc.text("Forward-Looking Flags", margin, y);
        y += 15;

        doc.setFont("helvetica", "normal");
        doc.setFontSize(9);
        doc.setTextColor(51, 65, 85);
        if (watchList.length === 0) {
            doc.text("No critical business observations detected.", margin, y);
            y += 15;
        } else {
            watchList.forEach(w => {
                checkPageOverflow(35);
                doc.setFont("helvetica", "bold");
                doc.text(`• ${w.flag}`, margin, y);
                doc.setFont("helvetica", "normal");
                const watchDesc = w.description;
                const splitWatchDesc = doc.splitTextToSize(watchDesc, contentWidth - 20);
                doc.text(splitWatchDesc, margin + 10, y + 12);
                y += splitWatchDesc.length * 11 + 15;
            });
        }

        drawFooter();
        doc.save(`financial_report_${selectedDocId}.pdf`);
    };

    const handleDownloadJSON = () => {
        if (!report) return;
        const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `financial_report_${selectedDocId}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    const handleTriggerAnalysis = async () => {
        if (selectedDocId === null) return;
        setLoading(true);
        setError(null);
        try {
            await apiService.triggerAnalysis(selectedDocId);
            let attempts = 0;
            const interval = setInterval(async () => {
                attempts += 1;
                try {
                    const statusObj = await apiService.getReportStatus(selectedDocId);
                    if (statusObj.status === "Completed") {
                        clearInterval(interval);
                        const finalReport = await apiService.getReport(selectedDocId);
                        setReport(finalReport);
                        setLoading(false);
                    } else if (statusObj.status === "Failed" || attempts > 12) {
                        clearInterval(interval);
                        setError("We couldn't process your documents. Please try again. If the problem continues, contact support.");
                        setLoading(false);
                    }
                } catch (e) {
                    clearInterval(interval);
                    setError("We couldn't process your documents. Please try again. If the problem continues, contact support.");
                    setLoading(false);
                }
            }, 1200);
        } catch (err: any) {
            setError("We couldn't process your documents. Please try again. If the problem continues, contact support.");
            setLoading(false);
        }
    };

    // Extract raw payload values
    const analysisData = report?.analysis_json || {};
    const currentState = analysisData.current_state || {};
    const rawMetrics = currentState.metrics || {};

    // Normalize metrics
    const revenue = rawMetrics["Total Revenue"] || rawMetrics["Revenue"] || rawMetrics["Sales"] || 0;
    const opex = rawMetrics["Operating Expenses"] || rawMetrics["Expenses"] || rawMetrics["Opex"] || 0;
    const netProfit = rawMetrics["Net Profit"] || rawMetrics["Net Income"] || (revenue - opex);
    const cashBalance = rawMetrics["Cash Balance"] || rawMetrics["Cash Position"] || rawMetrics["Cash"] || 0;
    const totalAssets = rawMetrics["Total Assets"] || rawMetrics["Assets"] || 0;
    const totalLiabilities = rawMetrics["Total Liabilities"] || rawMetrics["Liabilities"] || 0;

    const formatCurrency = (val: number | null | undefined): string => {
        if (val === null || val === undefined) return "Not Available";
        return `₹${Math.round(val).toLocaleString()}`;
    };

    const filterText = (text: string) => {
        if (!searchQuery) return true;
        return text.toLowerCase().includes(searchQuery.toLowerCase());
    };

    // Financial Health calculation
    const healthData = useMemo(() => {
        if (analysisData.health_score !== undefined && analysisData.health_rating) {
            return {
                score: analysisData.health_score,
                rating: analysisData.health_rating
            };
        }
        let score = 75;
        const profitMargin = revenue > 0 ? (netProfit / revenue) * 100 : 0;
        if (profitMargin > 20) {
            score += 10;
        } else if (profitMargin < 0) {
            score -= 15;
        }
        score = Math.max(0, Math.min(100, score));
        let rating = "Good";
        if (score >= 85) rating = "Excellent";
        else if (score >= 70) rating = "Good";
        else if (score >= 50) rating = "Needs Attention";
        else rating = "Critical";

        return { score, rating };
    }, [analysisData.health_score, analysisData.health_rating, revenue, netProfit]);

    // Missing info list mapping (Gap Detection)
    const missingInfoList = useMemo((): MissingInfoItem[] => {
        const list = (analysisData.gap_detection?.gaps || []) as any[];
        return list.map((g) => ({
            item: g.item,
            importance: g.importance,
            blocked: g.blocked_decision
        }));
    }, [analysisData.gap_detection]);

    // Things to Watch / Forward looking observations
    const watchList = useMemo((): WatchItem[] => {
        const list = (analysisData.forward_flags?.flags || []) as any[];
        if (list.length === 0 && opex > 0) {
            const warnings: WatchItem[] = [];
            if (opex > revenue * 0.8) {
                warnings.push({ flag: "High Operating Expenses", description: "Expenses are running higher than standard margins compared to incoming revenue." });
            }
            if (cashBalance < opex * 0.5) {
                warnings.push({ flag: "Thin cash reserves", description: "Cash reserves are low, offering less than one month of operational backup." });
            }
            warnings.push({ flag: "Operating costs increased", description: "Business operating costs show an upward trend this period." });
            return warnings;
        }
        return list.map((f) => ({
            flag: f.flag,
            description: f.description
        }));
    }, [analysisData.forward_flags, opex, revenue, cashBalance]);

    // Clean business condition narrative
    const businessConditionNarrative = useMemo(() => {
        const sentences = [];
        if (healthData.score >= 70) {
            sentences.push("Your business is financially healthy and performing well.");
        } else {
            sentences.push("Your business is navigating some financial challenges that require review.");
        }
        if (revenue > opex) {
            sentences.push("Your profit margin is healthy and current expenses are under control.");
        } else {
            sentences.push("Expenses have grown faster than incoming sales, which decreases margins.");
        }
        return sentences.join(" ");
    }, [healthData.score, revenue, opex]);

    return (
        <div className="space-y-6 max-w-4xl mx-auto pb-16 px-4 sm:px-6 print:p-0 print:space-y-4">

            {/* Header section */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 print:hidden">
                <div>
                    <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight flex items-center gap-2">
                        <Sparkles className="h-6 w-6 text-blue-600" />
                        AI Financial Analyst
                    </h1>
                    <p className="text-sm text-slate-550 mt-1">
                        Select a file to check your simple business report.
                    </p>
                </div>

                {report && (
                    <div className="flex items-center gap-2">
                        <Button variant="secondary" onClick={handleDownloadJSON} icon={<Download className="h-4 w-4" />}>
                            Export JSON
                        </Button>
                        <Button variant="primary" onClick={handleDownloadPDF} icon={<FileCheck className="h-4 w-4" />}>
                            Download PDF Report
                        </Button>
                    </div>
                )}
            </div>

            {/* File Selector & Filters */}
            <div className="grid gap-4 md:grid-cols-2 bg-white border border-slate-200 rounded-2xl p-5 shadow-sm print:hidden">
                <div>
                    <label className="text-xs font-bold text-slate-500 uppercase tracking-widest block mb-2 font-semibold">Select Uploaded File</label>
                    {loadingDocs ? (
                        <div className="flex items-center gap-2 py-2">
                            <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
                            <span className="text-xs text-slate-500 font-semibold">Loading documents...</span>
                        </div>
                    ) : documents.length === 0 ? (
                        <p className="text-xs text-slate-505 font-semibold py-2">No documents found. Please upload worksheets.</p>
                    ) : (
                        <div className="relative">
                            <select
                                value={selectedDocId || ""}
                                onChange={(e) => setSelectedDocId(Number(e.target.value))}
                                className="appearance-none bg-slate-50 border border-slate-200 rounded-xl pl-4 pr-10 py-2.5 w-full text-sm font-bold text-slate-808 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all cursor-pointer"
                            >
                                {documents.map(d => (
                                    <option key={d.id} value={d.id}>
                                        {d.original_filename}
                                    </option>
                                ))}
                            </select>
                            <ChevronDown className="absolute right-3.5 top-3.5 h-4 w-4 text-slate-550 pointer-events-none" />
                        </div>
                    )}
                </div>

                <div>
                    <label className="text-xs font-bold text-slate-505 uppercase tracking-widest block mb-2 font-semibold">Search report</label>
                    <div className="relative">
                        <Search className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
                        <input
                            type="text"
                            placeholder="Type keywords to filter report cards..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="bg-slate-55/40 border border-slate-205 rounded-xl pl-10 pr-4 py-2.5 w-full text-sm font-semibold focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
                        />
                    </div>
                </div>
            </div>

            {/* Print Header */}
            <div className="hidden print:block border-b pb-4 mb-4">
                <h1 className="text-2xl font-bold text-slate-900">AI Financial Report</h1>
                <p className="text-xs text-slate-505 mt-1">Generated: {new Date().toLocaleDateString()}</p>
                {selectedDocId && (
                    <p className="text-xs text-slate-700 mt-1 font-semibold">
                        Source Document: {documents.find(d => d.id === selectedDocId)?.original_filename}
                    </p>
                )}
            </div>

            {/* main report states handling */}
            {loading ? (
                <div className="flex flex-col items-center justify-center py-16 bg-white border border-slate-200 rounded-3xl shadow-sm max-w-xl mx-auto space-y-8">
                    <div className="relative flex items-center justify-center">
                        <div className="h-16 w-16 rounded-full border-4 border-blue-50 border-t-blue-600 animate-spin" />
                        <Sparkles className="absolute h-6 w-6 text-blue-600 animate-pulse" />
                    </div>

                    <div className="text-center space-y-2">
                        <h3 className="text-lg font-bold text-slate-800">Analyzing financial document...</h3>
                        <p className="text-xs text-slate-500 font-medium">Please wait while our financial advisor reviews your files.</p>
                    </div>

                    <div className="w-full max-w-sm px-6 space-y-3">
                        {LOADING_STEPS.map((step, idx) => {
                            const isDone = loadingStep > idx;
                            const isActive = loadingStep === idx;
                            return (
                                <div key={idx} className="flex items-center gap-3.5 text-xs text-left">
                                    <div className={`h-5 w-5 rounded-full flex items-center justify-center shrink-0 font-bold transition-all ${isDone ? "bg-emerald-50 text-emerald-600 border border-emerald-100" :
                                        isActive ? "bg-blue-50 text-blue-600 border border-blue-200 animate-pulse" :
                                            "bg-slate-50 text-slate-400 border border-slate-100"
                                        }`}>
                                        {isDone ? "✓" : idx + 1}
                                    </div>
                                    <span className={`font-semibold transition-all ${isActive ? "text-blue-600 font-bold" :
                                        isDone ? "text-slate-750" : "text-slate-405"
                                        }`}>{step}</span>
                                </div>
                            );
                        })}
                    </div>
                </div>
            ) : error ? (
                <div className="rounded-3xl border border-rose-100 bg-rose-50/20 p-8 text-center space-y-5 max-w-md mx-auto shadow-sm">
                    <div className="inline-flex p-3 bg-rose-50 border border-rose-100 text-rose-500 rounded-2xl mx-auto">
                        <AlertTriangle className="h-8 w-8" />
                    </div>
                    <div className="space-y-2">
                        <h4 className="text-base font-bold text-rose-800">Report Incomplete</h4>
                        <p className="text-xs text-rose-700 leading-relaxed font-semibold">
                            {error.includes("No report generated yet")
                                ? "This file is uploaded but has not been analyzed by our AI system yet."
                                : "We ran into an issue reading this report file."}
                        </p>
                    </div>
                    {selectedDocId !== null && error.includes("No report generated yet") && (
                        <Button variant="primary" onClick={handleTriggerAnalysis} className="w-full rounded-2xl py-2.5">
                            Start Analysis
                        </Button>
                    )}
                </div>
            ) : !report ? (
                <div className="text-center py-20 bg-slate-50/50 border-2 border-dashed border-slate-200 rounded-3xl max-w-md mx-auto">
                    <FileText className="h-12 w-12 text-slate-300 mx-auto" />
                    <p className="text-sm font-bold text-slate-500 mt-4 font-semibold">No report selected</p>
                    <p className="text-xs text-slate-404 mt-1 font-medium font-semibold">Please select a statement to display insights.</p>
                </div>
            ) : (
                <div className="space-y-6">
                    {/* Invalid Document Warning */}
                    {analysisData.validation && analysisData.validation.is_financial === false ? (
                        <div className="bg-white border border-rose-150 rounded-3xl p-8 shadow-sm text-center max-w-md mx-auto space-y-6">
                            <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-rose-50 text-rose-600 border border-rose-100">
                                <X className="h-8 w-8" />
                            </div>
                            <div className="space-y-3">
                                <h2 className="text-lg font-bold text-rose-700">❌ Unsupported File</h2>
                                <p className="text-xs text-slate-550 leading-relaxed font-semibold">
                                    The uploaded file is not recognized as a financial statement.
                                </p>
                                <div className="p-4 bg-slate-50 rounded-2xl text-left text-xs border space-y-2 text-slate-650">
                                    <p className="font-bold text-slate-800">Supported formats include:</p>
                                    <ul className="list-disc pl-5 space-y-1 font-medium text-slate-600">
                                        <li>Bank statements (PDF, CSV)</li>
                                        <li>Invoices and Bills</li>
                                        <li>Profit & Loss Sheets</li>
                                        <li>Balance Sheets (XLSX, CSV)</li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="space-y-4">

                            {/* SECTION 1: Current Financial Status */}
                            <AccordionCard
                                icon={<Percent className="h-5 w-5" />}
                                title="📊 Current Financial Status"
                                description="Explain the current financial condition of the business in simple English."
                                isOpen={openSections.status}
                                onToggle={() => toggleSection("status")}
                            >
                                <div className="space-y-6 text-sm text-slate-700 font-semibold leading-relaxed">
                                    <div className="p-5 bg-blue-50/20 border border-blue-105 rounded-2xl space-y-4">
                                        <p className="text-slate-800 font-bold text-sm">
                                            {businessConditionNarrative}
                                        </p>

                                        <div className="space-y-3 border-t border-slate-100 pt-4 text-xs font-semibold text-slate-700">
                                            <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                <span>Revenue:</span>
                                                <span className="font-bold text-slate-905">{formatCurrency(revenue)}</span>
                                            </div>
                                            <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                <span>Expenses:</span>
                                                <span className="font-bold text-slate-905">{formatCurrency(opex)}</span>
                                            </div>
                                            <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                <span>Net Profit:</span>
                                                <span className={`font-bold ${netProfit >= 0 ? "text-emerald-700" : "text-rose-700"}`}>
                                                    {formatCurrency(netProfit)}
                                                </span>
                                            </div>
                                            <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                <span>Cash Flow:</span>
                                                <span className={`font-bold ${netProfit >= 0 ? "text-emerald-600" : "text-amber-600"}`}>
                                                    {netProfit >= 0 ? "Positive" : "Under Pressure"}
                                                </span>
                                            </div>
                                            <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                <span>Business Health:</span>
                                                <span className={`font-bold uppercase ${healthData.rating === "Excellent" ? "text-emerald-600" :
                                                    healthData.rating === "Good" ? "text-blue-600" :
                                                        healthData.rating === "Needs Attention" ? "text-amber-600" :
                                                            "text-rose-600"
                                                    }`}>{healthData.rating}</span>
                                            </div>

                                            {/* Ratios (Only if available) */}
                                            {totalLiabilities > 0 && totalAssets > 0 && (
                                                <div className="space-y-2 pt-2">
                                                    <p className="text-[10px] uppercase font-bold text-slate-450 tracking-wider">Financial Ratios</p>
                                                    <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                        <span>Current Ratio (Liquidity):</span>
                                                        <span className="font-bold">{(totalAssets / totalLiabilities).toFixed(2)}</span>
                                                    </div>
                                                    {revenue > 0 && (
                                                        <div className="flex justify-between py-1 border-b border-dashed border-slate-200/65">
                                                            <span>Profit Margin (Profitability):</span>
                                                            <span className="font-bold">{((netProfit / revenue) * 100).toFixed(1)}%</span>
                                                        </div>
                                                    )}
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            </AccordionCard>

                            {/* SECTION 2: Gap Detection */}
                            <AccordionCard
                                icon={<HelpCircle className="h-5 w-5" />}
                                title="🔍 Gap Detection"
                                description="Tell the user what information is missing. Explain WHY it matters."
                                isOpen={openSections.gaps}
                                onToggle={() => toggleSection("gaps")}
                            >
                                {missingInfoList.length === 0 ? (
                                    <div className="text-center py-6 text-slate-500 font-semibold text-xs leading-none">
                                        No missing information detected. All required documents are present.
                                    </div>
                                ) : (
                                    <div className="grid gap-4 sm:grid-cols-2">
                                        {missingInfoList.map((m, idx) => (
                                            <div key={idx} className="p-4 rounded-2xl border border-amber-100 bg-amber-50/10 space-y-2.5">
                                                <div className="flex items-center gap-2 text-xs font-bold text-amber-800">
                                                    <span className="h-2 w-2 rounded-full bg-amber-500 shrink-0" />
                                                    <span>Missing Document: {m.item}</span>
                                                </div>
                                                <p className="text-slate-600 text-xs font-medium leading-relaxed font-semibold">
                                                    <strong className="text-slate-800">Reason: </strong> {m.importance || `${m.item} analysis cannot be completed without uploading the document.`}
                                                </p>
                                                <div className="p-2.5 bg-blue-50/30 border border-blue-100 rounded-xl text-[11px] font-semibold text-blue-800">
                                                    <strong>Recommendation: </strong> Upload the latest {m.item}.
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </AccordionCard>

                            {/* SECTION 3: Forward-Looking Insights */}
                            <AccordionCard
                                icon={<ShieldAlert className="h-5 w-5" />}
                                title="📈 Forward-Looking Insights"
                                description="Show observations based on uploaded data. Do NOT make predictions. Do NOT give investment advice."
                                isOpen={openSections.insights}
                                onToggle={() => toggleSection("insights")}
                            >
                                {watchList.length === 0 ? (
                                    <div className="text-center py-6 text-slate-505 font-semibold text-xs leading-none">
                                        No critical business observations detected.
                                    </div>
                                ) : (
                                    <div className="space-y-3">
                                        {watchList.filter(w => filterText(w.flag) || filterText(w.description)).map((w, idx) => (
                                            <div key={idx} className="p-4 bg-slate-50 border border-slate-150 rounded-2xl text-xs font-semibold text-slate-700 flex items-start gap-3">
                                                <AlertTriangle className="h-4.5 w-4.5 text-amber-500 shrink-0 mt-0.5" />
                                                <div className="space-y-1">
                                                    <h5 className="font-extrabold text-slate-800">{w.flag}</h5>
                                                    <p className="leading-relaxed text-slate-600 font-medium">{w.description}</p>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </AccordionCard>

                            <AccordionCard
                                icon={<MessageSquare className="h-5 w-5" />}
                                title="💬 AI Chatbot"
                                description="Ask specific questions about the parsed metrics and document values."
                                isOpen={openSections.chat}
                                onToggle={() => toggleSection("chat")}
                            >
                                <div className="space-y-4">
                                    <div className="flex justify-between items-center pb-2 border-b border-slate-150">
                                        <span className="text-xs font-bold text-slate-500">Conversation</span>
                                        {chatMessages.length > 0 && (
                                            <button
                                                type="button"
                                                onClick={handleClearChat}
                                                className="px-3 py-1 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-600 text-[11px] font-bold transition-all duration-150"
                                                id="clear-chat-button"
                                            >
                                                Clear Chat
                                            </button>
                                        )}
                                    </div>

                                    <div className="max-h-[350px] overflow-y-auto p-4 rounded-2xl bg-slate-50/50 border border-slate-200 space-y-4 flex flex-col">
                                        {chatMessages.map((msg) => (
                                            <div
                                                key={msg.id}
                                                className={`group relative p-3.5 rounded-2xl max-w-[85%] text-xs font-semibold leading-relaxed shadow-sm transition-all ${
                                                    msg.role === "user"
                                                        ? "bg-blue-600 text-white self-end rounded-tr-none"
                                                        : "bg-white text-slate-800 border border-slate-200 self-start rounded-tl-none"
                                                }`}
                                            >
                                                {editingMessageId === msg.id ? (
                                                    <div className="flex flex-col gap-2 min-w-[200px]">
                                                        <textarea
                                                            value={editValue}
                                                            onChange={(e) => setEditValue(e.target.value)}
                                                            className="w-full px-2.5 py-1.5 text-slate-800 border border-slate-300 rounded-xl outline-none text-xs focus:border-blue-500 font-semibold"
                                                            rows={2}
                                                        />
                                                        <div className="flex gap-2 justify-end">
                                                            <button
                                                                type="button"
                                                                onClick={() => handleEditMessage(msg.id, editValue)}
                                                                className="px-2.5 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-[10px] font-bold shadow-sm"
                                                            >
                                                                Save
                                                            </button>
                                                            <button
                                                                type="button"
                                                                onClick={() => setEditingMessageId(null)}
                                                                className="px-2.5 py-1 bg-slate-150 hover:bg-slate-200 text-slate-700 rounded-lg text-[10px] font-bold"
                                                            >
                                                                Cancel
                                                            </button>
                                                        </div>
                                                    </div>
                                                ) : (
                                                    <div>
                                                        <p className="whitespace-pre-wrap">{msg.text}</p>
                                                        <div className="flex items-center justify-between gap-6 mt-2 text-[9px] opacity-70 font-medium">
                                                            <span>{msg.timestamp}</span>
                                                            <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity duration-150">
                                                                {msg.role === "user" && (
                                                                    <button
                                                                        type="button"
                                                                        onClick={() => {
                                                                            setEditingMessageId(msg.id);
                                                                            setEditValue(msg.text);
                                                                        }}
                                                                        title="Edit Message"
                                                                        className="hover:text-blue-200 transition-colors"
                                                                    >
                                                                        <Edit className="h-3 w-3" />
                                                                    </button>
                                                                )}
                                                                <button
                                                                    type="button"
                                                                    onClick={() => handleDeleteMessage(msg.id)}
                                                                    title="Delete Message"
                                                                    className={msg.role === "user" ? "hover:text-red-200 transition-colors" : "hover:text-red-500 transition-colors"}
                                                                >
                                                                    <Trash2 className="h-3 w-3" />
                                                                </button>
                                                            </div>
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        ))}
                                        {chatLoading && (
                                            <div className="flex items-center gap-1.5 self-start p-3 bg-white border border-slate-200 rounded-2xl rounded-tl-none shadow-sm">
                                                <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                                                <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                                                <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                                            </div>
                                        )}
                                        <div ref={chatEndRef} />
                                    </div>

                                    {/* Suggestion Chips */}
                                    <div className="flex gap-2 overflow-x-auto pb-1.5 pt-1 scrollbar-thin scrollbar-thumb-slate-200">
                                        {[
                                            { label: "📊 Status", query: "Current Financial Status" },
                                            { label: "💰 Revenue", query: "Revenue" },
                                            { label: "💸 Expenses", query: "Expenses" },
                                            { label: "📈 Net Profit", query: "Net Profit" },
                                            { label: "📉 Cash Flow", query: "Cash Flow" },
                                            { label: "⚠ Gap Detection", query: "Gap Detection" },
                                            { label: "📅 Monthly Summary", query: "Monthly Summary" },
                                            { label: "📄 Document Summary", query: "Document Summary" },
                                            { label: "🔍 Financial Risks", query: "Financial Risks" },
                                            { label: "📌 Forward Looking Flags", query: "Forward Looking Flags" }
                                        ].map((chip, idx) => (
                                            <button
                                                key={idx}
                                                type="button"
                                                onClick={() => triggerSendMessage(chip.query)}
                                                className="whitespace-nowrap px-3 py-1.5 rounded-full border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold shadow-sm transition-all duration-150 active:scale-95 shrink-0"
                                            >
                                                {chip.label}
                                            </button>
                                        ))}
                                    </div>

                                    <form onSubmit={handleChatSubmit} className="flex gap-2">
                                        <input
                                            type="text"
                                            value={chatInput}
                                            onChange={(e) => setChatInput(e.target.value)}
                                            placeholder="Ask a question about this document..."
                                            className="flex-1 px-4 py-3 rounded-xl border border-slate-350 text-xs font-semibold outline-none focus:border-blue-600 focus:ring-1 focus:ring-blue-600 placeholder-slate-400"
                                            id="chat-input-field"
                                        />
                                        <button
                                            type="submit"
                                            disabled={chatLoading}
                                            id="chat-submit-button"
                                            className="px-5 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow transition-all duration-150"
                                        >
                                            Send
                                        </button>
                                    </form>
                                </div>
                            </AccordionCard>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};
