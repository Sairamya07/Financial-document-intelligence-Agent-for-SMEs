import React, { useEffect, useState, useRef } from "react";
import { Link } from "react-router-dom";
import { TrendingUp, AlertCircle, Loader2, Sparkles, ShieldCheck, Mail, Lock, Eye, EyeOff, KeyRound } from "lucide-react";
import { apiService } from "../services/api";
import { getErrorMessage } from "../utils/errors";

export const LoginPage: React.FC = () => {
    // Form fields
    const [email, setEmail] = useState<string>("");
    const [password, setPassword] = useState<string>("");
    const [showPassword, setShowPassword] = useState<boolean>(false);
    const [rememberMe, setRememberMe] = useState<boolean>(false);

    // Forgot password view state
    const [forgotMode, setForgotMode] = useState<boolean>(false);
    const [forgotEmail, setForgotEmail] = useState<string>("");
    const [resetLink, setResetLink] = useState<string | null>(null);

    // Configuration / status states
    const [clientId, setClientId] = useState<string>("");
    const [loading, setLoading] = useState<boolean>(true);
    const [submitting, setSubmitting] = useState<boolean>(false);
    const [verifyingGoogle, setVerifyingGoogle] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState<string | null>(null);
    const buttonRef = useRef<HTMLDivElement>(null);

    // Skip login page if already authenticated, unless session just expired.
    useEffect(() => {
        const params = new URLSearchParams(window.location.search);
        if (params.get("session_expired") === "true") {
            setError("Your session has expired. Please login again.");
            localStorage.removeItem("token");
            localStorage.removeItem("user");
            return;
        }

        const token = localStorage.getItem("token");
        if (token) {
            apiService.getCurrentUser().then(() => {
                window.location.href = "/app/dashboard";
            }).catch(() => {
                localStorage.removeItem("token");
                localStorage.removeItem("user");
                localStorage.removeItem("remember_me");
                sessionStorage.clear();
            });
        }
    }, []);

    // Load auth config from API
    useEffect(() => {
        const fetchConfig = async () => {
            try {
                const config = await apiService.getAuthConfig();
                if (config.google_enabled && config.google_client_id && config.google_client_id.trim()) {
                    setClientId(config.google_client_id.trim());
                } else {
                    const fallbackId = (import.meta.env.VITE_GOOGLE_CLIENT_ID || import.meta.env.GOOGLE_CLIENT_ID || "").trim();
                    setClientId(fallbackId);
                }
            } catch (err) {
                console.error("Failed to load Google Auth configuration.", err);
                const fallbackId = (import.meta.env.VITE_GOOGLE_CLIENT_ID || import.meta.env.GOOGLE_CLIENT_ID || "").trim();
                setClientId(fallbackId);
            } finally {
                setLoading(false);
            }
        };
        fetchConfig();
    }, []);


    // Initialize official Google Sign-In button
    useEffect(() => {
        if (!clientId || forgotMode) return;

        const scriptId = "google-gis-script";
        let script = document.getElementById(scriptId) as HTMLScriptElement;

        const initGoogleSdk = () => {
            if (!(window as any).google) return;

            try {
                (window as any).google.accounts.id.initialize({
                    client_id: clientId,
                    callback: handleCredentialResponse,
                    auto_select: false
                });

                if (buttonRef.current) {
                    (window as any).google.accounts.id.renderButton(buttonRef.current, {
                        type: "standard",
                        theme: "outline",
                        size: "large",
                        text: "signin_with",
                        shape: "rectangular",
                        logo_alignment: "left",
                        width: buttonRef.current.clientWidth || 320
                    });
                }
            } catch (err) {
                console.error("Google ID SDK initiation error:", err);
            }
        };

        if (!script) {
            script = document.createElement("script");
            script.src = "https://accounts.google.com/gsi/client";
            script.id = scriptId;
            script.async = true;
            script.defer = true;
            document.body.appendChild(script);
            script.onload = initGoogleSdk;
        } else if ((window as any).google) {
            initGoogleSdk();
        }

    }, [clientId, forgotMode]);

    const handleCredentialResponse = async (response: any) => {
        if (!response.credential) return;

        try {
            setError(null);
            setVerifyingGoogle(true);
            const data = await apiService.loginWithGoogle(response.credential);

            // Store credentials securely in localStorage
            localStorage.setItem("token", data.token);
            localStorage.setItem("user", JSON.stringify(data.user));

            setSuccess("Login successful! Redirecting...");
            setTimeout(() => {
                window.location.href = "/app/dashboard";
            }, 1000);
        } catch (err: any) {
            console.error("Failed to authenticate session with Google token.", err);
            setError(getErrorMessage(err));
            setVerifyingGoogle(false);
        }
    };

    const handleEmailLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(null);

        // Simple validation checks
        if (!email.trim() || !email.includes("@")) {
            setError("Please enter a valid email address.");
            return;
        }
        if (!password) {
            setError("Password cannot be blank.");
            return;
        }

        try {
            setSubmitting(true);
            const data = await apiService.loginWithEmail(email, password);

            localStorage.setItem("token", data.token);
            localStorage.setItem("user", JSON.stringify(data.user));

            if (rememberMe) {
                localStorage.setItem("remember_me", "true");
            } else {
                localStorage.removeItem("remember_me");
            }

            setSuccess("Login successful! Redirecting...");
            setTimeout(() => {
                window.location.href = "/app/dashboard";
            }, 1000);
        } catch (err: any) {
            console.error("Email login request rejected.", err);
            setError(getErrorMessage(err));
        } finally {
            setSubmitting(false);
        }
    };

    const handleForgotPassword = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(null);
        setResetLink(null);

        if (!forgotEmail.trim() || !forgotEmail.includes("@")) {
            setError("Please enter a valid email address.");
            return;
        }

        try {
            setSubmitting(true);
            const res = await apiService.forgotPassword(forgotEmail);
            setSuccess("Reset link sent.");
            if (res.reset_link) {
                setResetLink(res.reset_link);
            }
        } catch (err: any) {
            console.error("Forgot password request rejected.", err);
            setError(err.response?.data?.message || err.response?.data?.detail || "Email service unavailable.");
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
                        <h2 className="text-[36px] font-bold text-slate-900 tracking-tight flex items-center justify-center gap-2 leading-tight">
                            <Sparkles className="h-6 w-6 text-blue-600 shrink-0" />
                            Sign In
                        </h2>
                        <p className="text-[18px] text-slate-500 font-normal leading-relaxed">
                            Securely analyze your financial documents with AI.
                        </p>
                    </div>
                </div>

                {/* Error/Success Alert Boxes */}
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

                {/* Loading state indicator */}
                {loading ? (
                    <div className="flex flex-col items-center justify-center py-8 space-y-3">
                        <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
                        <span className="text-xs text-slate-400 font-semibold">Configuring security credentials...</span>
                    </div>
                ) : forgotMode ? (
                    /* FORGOT PASSWORD FORM */
                    <div className="flex flex-col space-y-[24px]">
                        <div className="text-left space-y-2">
                            <h3 className="text-[18px] font-bold text-slate-800 flex items-center gap-2">
                                <KeyRound className="h-5 w-5 text-blue-600" />
                                Reset Password
                            </h3>
                            <p className="text-xs font-semibold text-slate-500 pb-1">
                                Enter your email address to receive password recovery instructions.
                            </p>
                        </div>

                        <form onSubmit={handleForgotPassword} className="flex flex-col space-y-[24px]">
                            <div className="flex flex-col text-left">
                                <label className="text-[13px] font-semibold text-slate-500 uppercase tracking-[1px] mb-[8px] pl-1">
                                    Email Address
                                </label>
                                <div className="relative flex items-center h-[56px] w-full">
                                    <Mail className="absolute left-[16px] top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
                                    <input
                                        type="email"
                                        value={forgotEmail}
                                        onChange={(e) => setForgotEmail(e.target.value)}
                                        placeholder="name@company.com"
                                        required
                                        className="w-full h-full rounded-[14px] border border-[#D1D5DB] pl-[52px] pr-[52px] text-[16px] font-medium text-slate-800 outline-none hover:border-slate-400 focus:border-blue-600 focus:ring-1 focus:ring-blue-600 transition-all duration-200 placeholder-[#94A3B8]"
                                    />
                                </div>
                            </div>

                            <button
                                type="submit"
                                disabled={submitting}
                                className="w-full h-[54px] rounded-[14px] bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold text-sm cursor-pointer shadow-lg shadow-blue-500/25 transition-all hover:scale-[1.01] active:scale-[0.99] flex items-center justify-center gap-2"
                            >
                                {submitting ? (
                                    <Loader2 className="h-5 w-5 animate-spin text-white" />
                               ) : (
                                    <span>Send Reset Link</span>
                                )}
                            </button>

                            {resetLink && (
                                <div className="p-3 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-800 text-center font-semibold break-all">
                                    Development Reset Link: <a href={resetLink} id="dev-reset-link" className="underline text-blue-600 hover:text-blue-800">{resetLink}</a>
                                </div>
                            )}

                            <button
                                type="button"
                                onClick={() => {
                                    setForgotMode(false);
                                    setError(null);
                                    setSuccess(null);
                                }}
                                className="w-full text-center text-xs font-bold text-slate-500 hover:text-slate-705 hover:underline cursor-pointer pt-1"
                            >
                                Back to Log In
                            </button>
                        </form>
                    </div>
                ) : (
                    /* DUAL LOGIN FORM (Google & Email/Password) */
                    <div className="flex flex-col space-y-[24px]">
                        <form onSubmit={handleEmailLogin} className="flex flex-col space-y-[24px]">

                            {/* Email field */}
                            <div className="flex flex-col text-left">
                                <label className="text-[13px] font-semibold text-slate-500 uppercase tracking-[1px] mb-[8px] pl-1">
                                    Email Address
                                </label>
                                <div className="relative flex items-center h-[56px] w-full">
                                    <Mail className="absolute left-[16px] top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
                                    <input
                                        type="email"
                                        value={email}
                                        onChange={(e) => setEmail(e.target.value)}
                                        placeholder="name@company.com"
                                        required
                                        className="w-full h-full rounded-[14px] border border-[#D1D5DB] pl-[52px] pr-[52px] text-[16px] font-medium text-slate-800 outline-none hover:border-slate-400 focus:border-blue-600 focus:ring-1 focus:ring-blue-600 transition-all duration-200 placeholder-[#94A3B8]"
                                    />
                                </div>
                            </div>

                            {/* Password field */}
                            <div className="flex flex-col text-left">
                                <label className="text-[13px] font-semibold text-slate-500 uppercase tracking-[1px] mb-[8px] pl-1">
                                    Password
                                </label>
                                <div className="relative flex items-center h-[56px] w-full">
                                    <Lock className="absolute left-[16px] top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
                                    <input
                                        type={showPassword ? "text" : "password"}
                                        value={password}
                                        onChange={(e) => setPassword(e.target.value)}
                                        placeholder="Enter password"
                                        required
                                        className="w-full h-full rounded-[14px] border border-[#D1D5DB] pl-[52px] text-[16px] font-medium text-slate-800 outline-none hover:border-slate-400 focus:border-blue-600 focus:ring-1 focus:ring-blue-600 transition-all duration-200 placeholder-[#94A3B8]"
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

                            {/* Remember / Forgot Link row */}
                            <div className="flex items-center justify-between text-xs font-bold pl-0.5">
                                <label className="flex items-center gap-2 text-slate-500 select-none cursor-pointer">
                                    <input
                                        type="checkbox"
                                        checked={rememberMe}
                                        onChange={(e) => setRememberMe(e.target.checked)}
                                        className="rounded border-slate-300 text-blue-600 focus:ring-blue-600 h-3.5 w-3.5 cursor-pointer"
                                    />
                                    <span>Remember Me</span>
                                </label>
                                <button
                                    type="button"
                                    onClick={() => {
                                        setForgotMode(true);
                                        setError(null);
                                        setSuccess(null);
                                    }}
                                    className="text-blue-600 hover:text-blue-700 hover:underline cursor-pointer"
                                >
                                    Forgot Password?
                                </button>
                            </div>

                            <button
                                type="submit"
                                disabled={submitting}
                                className="w-full h-[54px] rounded-[14px] bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold text-sm cursor-pointer shadow-lg shadow-blue-500/25 transition-all hover:scale-[1.01] active:scale-[0.99] flex items-center justify-center gap-2"
                            >
                                {submitting ? (
                                    <>
                                        <Loader2 className="h-5 w-5 animate-spin text-white" />
                                        <span>Signing In...</span>
                                    </>
                                ) : (
                                    <span>Login</span>
                                )}
                            </button>
                        </form>

                        {/* Divider */}
                        <div className="flex items-center gap-3">
                            <div className="h-px bg-slate-100 flex-1" />
                            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-widest">---------------- OR ----------------</span>
                            <div className="h-px bg-slate-100 flex-1" />
                        </div>

                        {/* Google Sign-in Container */}
                        {verifyingGoogle ? (
                            <div className="flex flex-col items-center justify-center py-3 bg-slate-50 rounded-2xl border border-dashed text-xs text-slate-500 font-semibold gap-1.5">
                                <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
                                <span>Verifying secure Google session...</span>
                            </div>
                        ) : (
                            <div className="flex flex-col gap-2 w-full items-center">
                                {clientId ? (
                                    <div className="flex w-full justify-center">
                                        <div
                                            ref={buttonRef}
                                            className="w-full min-h-[44px] flex items-center justify-center overflow-hidden rounded-xl border hover:opacity-90 transition-opacity"
                                            id="google-signin-button"
                                        />
                                    </div>
                                ) : (
                                    <div className="flex flex-col items-center gap-1.5 p-4 rounded-xl border border-slate-100 bg-slate-50/50 text-xs font-semibold text-slate-650 w-full">
                                        <AlertCircle className="h-5 w-5 text-slate-400" />
                                        <span className="font-bold text-slate-700 text-center">Google Sign-In is currently unavailable.</span>
                                        <p className="text-center leading-relaxed text-slate-550 font-medium">
                                            You can still login using Email and Password.
                                        </p>
                                    </div>
                                )}
                                {(new URLSearchParams(window.location.search).get("mock") === "true") && (
                                    <button
                                        type="button"
                                        id="mock-google-signin-button"
                                        onClick={() => handleCredentialResponse({ credential: "mock-google-token" })}
                                        className="w-full h-11 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-750 font-semibold text-xs border border-slate-350 transition-all flex items-center justify-center gap-2 mt-2"
                                    >
                                        Mock Google Login
                                    </button>
                                )}
                            </div>
                        )}

                        {/* Sign-Up Redirection footer */}
                        <div className="text-center text-xs font-semibold text-slate-500 pt-1">
                            Don't have an account?{" "}
                            <Link to="/register" className="text-blue-600 hover:underline">
                                Create Account
                            </Link>
                        </div>
                    </div>
                )}

                {/* Footer notes */}
                <div className="border-t border-slate-100 pt-4 text-center text-[10px] text-slate-400 font-semibold flex items-center justify-center gap-1.5 select-none">
                    <ShieldCheck className="h-4 w-4 text-emerald-500 animate-pulse" />
                    <span>OAuth 2.0 Secure Session and Metadata Privacy Guaranteed</span>
                </div>

            </div>
        </div>
    );
};
