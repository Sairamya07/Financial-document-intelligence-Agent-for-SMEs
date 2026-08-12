import React, { useState, useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import { TrendingUp, AlertCircle, Loader2, Sparkles, ShieldCheck, Lock, Eye, EyeOff } from "lucide-react";
import { apiService } from "../services/api";

export const ResetPasswordPage: React.FC = () => {
    const location = useLocation();
    const [token, setToken] = useState<string>("");
    const [password, setPassword] = useState<string>("");
    const [confirmPassword, setConfirmPassword] = useState<string>("");

    // Password visibility toggle states
    const [showPassword, setShowPassword] = useState<boolean>(false);

    // Status states
    const [submitting, setSubmitting] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState<string | null>(null);

    // Extract token query parameter on mount
    useEffect(() => {
        const params = new URLSearchParams(location.search);
        const tokenParam = params.get("token");
        if (tokenParam) {
            setToken(tokenParam);
        } else {
            setError("Authentication token is missing. Please initiate a new password reset request.");
        }
    }, [location]);

    const handleResetPassword = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(null);

        if (!token) {
            setError("Invalid or missing reset token.");
            return;
        }

        if (password.length < 8) {
            setError("Password must be at least 8 characters long.");
            return;
        }

        if (password !== confirmPassword) {
            setError("Passwords do not match.");
            return;
        }

        try {
            setSubmitting(true);
            const res = await apiService.resetPassword(token, password);
            setSuccess(res.message || "Password updated successfully.");
            setTimeout(() => {
                window.location.href = "/login";
            }, 1500);
        } catch (err: any) {
            console.error("Password reset request rejected.", err);
            setError(err.response?.data?.detail || err.response?.data?.message || "Expired reset link.");
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="min-h-screen w-screen flex items-center justify-center bg-slate-50/50 p-4 font-sans selection:bg-blue-100">
            {/* Inner frame wrapper */}
            <div className="w-full max-w-[460px] bg-white border border-slate-200 rounded-[24px] p-[40px] shadow-xl flex flex-col space-y-[32px]">

                {/* Logo & Header */}
                <div className="flex flex-col items-center text-center space-y-4">
                    <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-600 text-white shadow-lg shadow-blue-600/30">
                        <TrendingUp className="h-7 w-7" />
                    </div>
                    <div className="space-y-2">
                        <h2 className="text-[32px] font-bold text-slate-900 tracking-tight flex items-center justify-center gap-2 leading-tight">
                            <Sparkles className="h-6 w-6 text-blue-600 shrink-0" />
                            New Password
                        </h2>
                        <p className="text-[16px] text-slate-500 font-normal leading-relaxed">
                            Create a secure password to overwrite your old credentials.
                        </p>
                    </div>
                </div>

                {/* Alert Cards */}
                {error && (
                    <div className="flex items-start gap-2.5 p-3.5 rounded-xl border border-rose-100 bg-rose-50/20 text-xs font-semibold text-rose-800">
                        <AlertCircle className="h-4.5 w-4.5 shrink-0 text-rose-600 mt-0.5" />
                        <span>{error}</span>
                    </div>
                )}

                {success && (
                    <div className="flex items-start gap-2.5 p-3.5 rounded-xl border border-emerald-100 bg-emerald-50/20 text-xs font-semibold text-emerald-800">
                        <ShieldCheck className="h-4.5 w-4.5 shrink-0 text-emerald-600 mt-0.5" />
                        <span>{success}</span>
                    </div>
                )}

                <form onSubmit={handleResetPassword} className="flex flex-col space-y-[24px]">
                    {/* New Password field */}
                    <div className="flex flex-col text-left">
                        <label className="text-[13px] font-semibold text-slate-500 uppercase tracking-[1px] mb-[8px] pl-1">
                            New Password
                        </label>
                        <div className="relative flex items-center h-[56px] w-full">
                            <Lock className="absolute left-[16px] top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
                            <input
                                type={showPassword ? "text" : "password"}
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                placeholder="At least 8 characters"
                                required
                                disabled={!token}
                                className="w-full h-full rounded-[14px] border border-[#D1D5DB] pl-[52px] pr-[52px] text-[16px] font-medium text-slate-800 outline-none hover:border-slate-400 focus:border-blue-600 focus:ring-1 focus:ring-blue-600 transition-all duration-200 placeholder-[#94A3B8] disabled:bg-slate-50 disabled:cursor-not-allowed"
                            />
                            <button
                                type="button"
                                onClick={() => setShowPassword(!showPassword)}
                                className="absolute right-[16px] top-1/2 -translate-y-1/2 p-1 text-slate-400 hover:text-slate-600 rounded-lg transition-colors"
                            >
                                {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                            </button>
                        </div>
                    </div>

                    {/* Confirm Password field */}
                    <div className="flex flex-col text-left">
                        <label className="text-[13px] font-semibold text-slate-500 uppercase tracking-[1px] mb-[8px] pl-1">
                            Confirm Password
                        </label>
                        <div className="relative flex items-center h-[56px] w-full">
                            <Lock className="absolute left-[16px] top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
                            <input
                                type={showPassword ? "text" : "password"}
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                placeholder="Re-enter password"
                                required
                                disabled={!token}
                                className="w-full h-full rounded-[14px] border border-[#D1D5DB] pl-[52px] pr-[52px] text-[16px] font-medium text-slate-800 outline-none hover:border-slate-400 focus:border-blue-600 focus:ring-1 focus:ring-blue-600 transition-all duration-200 placeholder-[#94A3B8] disabled:bg-slate-50 disabled:cursor-not-allowed"
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        disabled={submitting || !token}
                        className="w-full h-[54px] rounded-[14px] bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold text-sm cursor-pointer shadow-lg shadow-blue-500/25 transition-all hover:scale-[1.01] active:scale-[0.99] flex items-center justify-center gap-2 disabled:from-slate-400 disabled:to-slate-400 disabled:cursor-not-allowed disabled:shadow-none"
                    >
                        {submitting ? (
                            <>
                                <Loader2 className="h-5 w-5 animate-spin text-white" />
                                <span>Resetting Password...</span>
                            </>
                        ) : (
                            <span>Reset Password</span>
                        )}
                    </button>
                </form>

                {/* Sign-in Redirection footer */}
                <div className="text-center text-xs font-semibold text-slate-500">
                    <Link to="/login" className="text-blue-600 hover:underline">
                        Back to Login
                    </Link>
                </div>

                {/* Footer notes */}
                <div className="border-t border-slate-100 pt-4 text-center text-[10px] text-slate-400 font-semibold flex items-center justify-center gap-1.5 select-none">
                    <ShieldCheck className="h-4 w-4 text-emerald-500" />
                    <span>Secure End-to-End Cryptography Standard Sessions</span>
                </div>

            </div>
        </div>
    );
};
