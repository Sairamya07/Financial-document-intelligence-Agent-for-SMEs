import React, { useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { apiService } from "../services/api";

interface ProtectedRouteProps {
    children: React.ReactNode;
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
    const location = useLocation();
    const [loading, setLoading] = useState(true);
    const [authenticated, setAuthenticated] = useState(false);

    useEffect(() => {
        let isMounted = true;
        const verifyToken = async () => {
            const token = localStorage.getItem("token");
            if (!token) {
                if (isMounted) {
                    setAuthenticated(false);
                    setLoading(false);
                }
                return;
            }

            try {
                await apiService.getCurrentUser();
                if (isMounted) {
                    setAuthenticated(true);
                    setLoading(false);
                }
            } catch (err) {
                console.error("Token verification failed:", err);
                localStorage.removeItem("token");
                localStorage.removeItem("user");
                localStorage.removeItem("remember_me");
                sessionStorage.clear();
                if (isMounted) {
                    setAuthenticated(false);
                    setLoading(false);
                }
            }
        };

        verifyToken();
        return () => {
            isMounted = false;
        };
    }, [location.pathname]);

    if (loading) {
        return (
            <div className="flex h-screen items-center justify-center bg-slate-50">
                <div className="text-sm font-semibold text-slate-500">Verifying session...</div>
            </div>
        );
    }

    if (!authenticated) {
        return <Navigate to="/login" state={{ from: location }} replace />;
    }

    return <>{children}</>;
};
