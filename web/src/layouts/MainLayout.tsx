import React, { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "../components/Sidebar";
import { Navbar } from "../components/Navbar";

export const MainLayout: React.FC = () => {
    const [sidebarOpen, setSidebarOpen] = useState(false);

    return (
        <div className="flex h-screen w-screen overflow-hidden bg-background-light">
            {/* Sidebar Navigation */}
            <Sidebar isOpen={sidebarOpen} setIsOpen={setSidebarOpen} />

            {/* Main View Area */}
            <div className="flex flex-1 flex-col overflow-hidden">
                {/* Top Navbar */}
                <Navbar onMenuClick={() => setSidebarOpen(true)} />

                {/* Dynamic Route Content */}
                <main className="flex-1 overflow-y-auto px-6 py-8">
                    <div className="mx-auto max-w-7xl">
                        <Outlet />
                    </div>
                </main>
            </div>
        </div>
    );
};
