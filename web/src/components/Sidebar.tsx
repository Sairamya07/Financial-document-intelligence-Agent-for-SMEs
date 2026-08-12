import React from "react";
import { NavLink } from "react-router-dom";
import {
    LayoutDashboard,
    UploadCloud,
    FileText,
    Settings,
    TrendingUp,
    X
} from "lucide-react";

interface SidebarProps {
    isOpen: boolean;
    setIsOpen: (isOpen: boolean) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, setIsOpen }) => {
    const navItems = [
        { name: "Summary & Trends", path: "/app/dashboard", icon: LayoutDashboard },
        { name: "Upload Document", path: "/app/upload", icon: UploadCloud },
        { name: "Advisor Report", path: "/app/report", icon: FileText },
        { name: "Settings", path: "/app/settings", icon: Settings },
    ];

    return (
        <>
            {/* Mobile Drawer Overlay */}
            {isOpen && (
                <div
                    className="fixed inset-0 z-40 bg-slate-900/40 backdrop-blur-sm lg:hidden"
                    onClick={() => setIsOpen(false)}
                />
            )}

            <aside
                className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform duration-300 lg:static lg:translate-x-0 ${isOpen ? "translate-x-0" : "-translate-x-full"
                    }`}
            >
                {/* Sidebar Header */}
                <div className="flex h-16 items-center justify-between px-6 border-b border-slate-100">
                    <div className="flex items-center gap-2.5">
                        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-600 text-white shadow-md shadow-blue-600/30">
                            <TrendingUp className="h-5 w-5" />
                        </div>
                        <div>
                            <span className="text-sm font-bold text-slate-900 tracking-tight block">Financial Advisor</span>
                            <p className="text-[10px] text-blue-600 font-semibold leading-none mt-0.5">SMB Advisory</p>
                        </div>
                    </div>

                    <button
                        onClick={() => setIsOpen(false)}
                        className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 lg:hidden"
                    >
                        <X className="h-5 w-5" />
                    </button>
                </div>

                {/* Navigation Links */}
                <nav className="flex-1 space-y-1.5 px-4 py-6">
                    {navItems.map((item) => (
                        <NavLink
                            key={item.name}
                            to={item.path}
                            onClick={() => setIsOpen(false)}
                            className={({ isActive }) =>
                                `flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium transition-all duration-200 ${isActive
                                    ? "bg-primary/10 text-primary shadow-sm"
                                    : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                                }`
                            }
                        >
                            <item.icon className="h-5 w-5 shrink-0" />
                            {item.name}
                        </NavLink>
                    ))}
                </nav>


            </aside>
        </>
    );
};
