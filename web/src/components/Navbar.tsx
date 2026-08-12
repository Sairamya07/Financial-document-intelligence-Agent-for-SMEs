import React, { useEffect, useState, useRef } from "react";
import { Menu, Bell, ShieldCheck, ShieldAlert, Cpu, LogOut, ChevronDown, User, Settings } from "lucide-react";
import { apiService, HealthStatus } from "../services/api";

interface NavbarProps {
    onMenuClick: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ onMenuClick }) => {
    const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null);
    const [user, setUser] = useState<any>(null);
    const [dropdownOpen, setDropdownOpen] = useState<boolean>(false);
    const [showConfirmModal, setShowConfirmModal] = useState<boolean>(false);
    const dropdownRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const storedUser = localStorage.getItem("user");
        if (storedUser) {
            try {
                setUser(JSON.parse(storedUser));
            } catch (e) {
                console.error("Failed to parse stored user", e);
            }
        }
    }, []);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
                setDropdownOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => {
            document.removeEventListener("mousedown", handleClickOutside);
        };
    }, []);

    const handleLogout = async () => {
        try {
            await apiService.logout();
        } catch (e) {
            console.error("Logout exception:", e);
        } finally {
            window.location.href = "/login";
        }
    };

    useEffect(() => {
        const fetchHealth = async () => {
            try {
                const health = await apiService.checkHealth();
                setHealthStatus(health);
            } catch (err) {
                console.error("Backend health probe failed.", err);
                setHealthStatus({ status: "offline", database: "unhealthy", version: "1.0.0" });
            }
        };

        fetchHealth();
        const interval = setInterval(fetchHealth, 10000); // Probe every 10s
        return () => clearInterval(interval);
    }, []);

    const getHealthBadge = () => {
        if (!healthStatus) return { text: "Connecting...", color: "bg-slate-100 text-slate-500 border-slate-200" };
        if (healthStatus.status === "online" && healthStatus.database === "healthy") {
            return {
                text: "Agent Connected",
                color: "bg-emerald-50 text-emerald-700 border-emerald-100",
                icon: ShieldCheck
            };
        }
        return {
            text: "Agent Server Offline",
            color: "bg-rose-50 text-rose-700 border-rose-100",
            icon: ShieldAlert
        };
    };

    const badge = getHealthBadge();
    const BadgeIcon = badge.icon;

    return (
        <header className="sticky top-0 z-30 flex h-16 w-full items-center justify-between border-b border-slate-200 bg-white/80 px-6 backdrop-blur-md">
            <div className="flex items-center gap-4">
                {/* Mobile menu trigger */}
                <button
                    onClick={onMenuClick}
                    className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-50 lg:hidden"
                >
                    <Menu className="h-6 w-6" />
                </button>

                <div>
                    <h1 className="text-lg font-semibold text-slate-800 hidden sm:block">
                        Financial Document Intelligence
                    </h1>
                </div>
            </div>

            <div className="flex items-center gap-4">
                {/* API connection status badge */}
                <div className={`flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold shadow-sm transition-all duration-300 ${badge.color}`}>
                    {BadgeIcon && <BadgeIcon className="h-3.5 w-3.5" />}
                    <span>{badge.text}</span>
                </div>

                {/* Neural Analysis Ready Indicator */}
                <div className="flex items-center gap-1 text-xs font-medium text-slate-400 bg-slate-50 border border-slate-150 px-2 py-1 rounded-md">
                    <Cpu className="h-3 w-3 animate-pulse text-indigo-500" />
                    <span className="hidden md:inline">Core ready</span>
                </div>

                {/* Notifications */}
                <button className="relative rounded-full p-2 text-slate-500 hover:bg-slate-50 border border-slate-100 hover:text-slate-800">
                    <Bell className="h-4.5 w-4.5" />
                    <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-accent" />
                </button>

                {/* User Workspace Profile Display */}
                {user && (
                    <>
                        <div className="h-6 w-px bg-slate-200" />
                        <div className="relative" ref={dropdownRef}>
                            <button
                                onClick={() => setDropdownOpen(!dropdownOpen)}
                                className="flex items-center gap-3 pl-1 focus:outline-none hover:bg-slate-50 rounded-xl p-1.5 transition-all text-left"
                            >
                                {user.profile_picture ? (
                                    <img
                                        src={user.profile_picture}
                                        alt={user.name}
                                        referrerPolicy="no-referrer"
                                        className="h-8 w-8 rounded-full border border-slate-150 object-cover shadow-sm"
                                        onError={(e) => {
                                            // Fallback if image fails to load
                                            (e.target as HTMLElement).style.display = 'none';
                                        }}
                                    />
                                ) : (
                                    <div className="h-8 w-8 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center font-bold text-xs uppercase border border-blue-200 shadow-sm">
                                        {user.name ? user.name[0] : "U"}
                                    </div>
                                )}
                                <div className="hidden md:block text-left">
                                    <p className="text-xs font-bold text-slate-800 leading-tight">{user.name}</p>
                                    <p className="text-[10px] font-semibold text-slate-500 max-w-[120px] truncate leading-none mt-0.5">{user.email}</p>
                                </div>
                                <ChevronDown className={`h-4 w-4 text-slate-400 transition-transform duration-200 ${dropdownOpen ? 'rotate-185' : ''}`} />
                            </button>

                            {dropdownOpen && (
                                <div className="absolute right-0 mt-2 w-56 origin-top-right rounded-2xl border border-slate-100 bg-white p-1 text-slate-800 shadow-xl ring-1 ring-black ring-opacity-5 focus:outline-none transition-all duration-200 z-50 animate-in fade-in slide-in-from-top-2">
                                    <div className="px-3 py-2 border-b border-slate-100">
                                        <p className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Workspace Account</p>
                                        <p className="text-xs font-bold text-slate-800 mt-1 truncate">{user.name}</p>
                                        <p className="text-[10px] font-semibold text-slate-500 truncate leading-none mt-0.5">{user.email}</p>
                                    </div>
                                    <div className="py-1">
                                        <button
                                            onClick={() => {
                                                setDropdownOpen(false);
                                            }}
                                            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50 transition-colors"
                                        >
                                            <User className="h-4 w-4 text-slate-400" />
                                            <span>My Profile</span>
                                        </button>
                                        <a
                                            href="/app/settings"
                                            onClick={(e) => {
                                                e.preventDefault();
                                                setDropdownOpen(false);
                                                window.location.href = "/app/settings";
                                            }}
                                            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50 transition-colors"
                                        >
                                            <Settings className="h-4 w-4 text-slate-400" />
                                            <span>Settings</span>
                                        </a>
                                    </div>
                                    <div className="border-t border-slate-100 py-1">
                                        <button
                                            onClick={() => {
                                                setDropdownOpen(false);
                                                setShowConfirmModal(true);
                                            }}
                                            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-bold text-rose-600 hover:bg-rose-50/70 transition-colors"
                                        >
                                            <LogOut className="h-4 w-4 text-rose-550 shrink-0" />
                                            <span>Logout</span>
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </>
                )}
            </div>

            {/* Logout Confirmation Modal */}
            {showConfirmModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm animate-in fade-in duration-200">
                    <div className="w-full max-w-sm overflow-hidden rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl animate-in zoom-in-95 ease-out duration-200">
                        <div className="flex flex-col items-center text-center">
                            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-rose-55 text-rose-600 shadow-inner">
                                <LogOut className="h-6 w-6 animate-pulse" />
                            </div>
                            <h3 className="mt-4 text-lg font-bold text-slate-900">Logout</h3>
                            <p className="mt-2 text-sm text-slate-500">
                                Are you sure you want to logout?
                            </p>
                        </div>
                        <div className="mt-6 flex gap-3">
                            <button
                                onClick={() => setShowConfirmModal(false)}
                                className="flex-1 rounded-xl border border-slate-200 py-2.5 text-xs font-bold text-slate-500 hover:bg-slate-50 transition-colors"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={handleLogout}
                                className="flex-1 rounded-xl bg-rose-600 hover:bg-rose-700 py-2.5 text-xs font-bold text-white shadow-md shadow-rose-600/20 transition-all hover:scale-[1.01] active:scale-[0.99]"
                            >
                                Logout
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </header>
    );
};

