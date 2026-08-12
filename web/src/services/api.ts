import axios from "axios";

// Base API URL configuration
// Using localhost:8000 for standard FastAPI local dev port
const API_BASE_URL = import.meta.env.VITE_API_URL || "/api";

const apiClient = axios.create({
    baseURL: API_BASE_URL,
});

// Configure Axios Request interceptor to attach bearer token automatically if present
apiClient.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
}, (error) => {
    return Promise.reject(error);
});

// Configure Response interceptor to handle 401 Unauthorized globally
apiClient.interceptors.response.use((response) => {
    return response;
}, (error) => {
    if (error.response && error.response.status === 401) {
        // Clear expired auth session state
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        localStorage.removeItem("remember_me");
        sessionStorage.clear();
        try {
            if ((window as any).google?.accounts?.id) {
                (window as any).google.accounts.id.disableAutoSelect();
            }
        } catch (e) { }

        // Only redirect to login if not already on the login page to avoid loops
        if (!window.location.pathname.startsWith("/login")) {
            window.location.href = `/login?session_expired=true&redirect=${encodeURIComponent(window.location.pathname + window.location.search)}`;
        }
    }
    return Promise.reject(error);
});

export interface Document {
    id: number;
    filename: string;          // unique stored filename
    original_filename: string; // original client filename
    extension: string;         // e.g. .pdf
    mime_type: string;         // MIME content-type
    size: number;              // size in bytes
    status: string;            // status indicator (e.g. uploaded)
    processing_status: string; // AI processing stage (e.g. pending)
    uploaded_at: string;
}

export interface HealthStatus {
    status: string;
    database: string;
    version: string;
}

export interface User {
    id: number;
    google_id: string;
    name: string;
    email: string;
    profile_picture: string | null;
    created_at: string;
    last_login: string;
}

export interface AuthConfig {
    google_enabled: boolean;
    google_client_id?: string;
}


export const apiService = {
    // Check backend server status
    async checkHealth(): Promise<HealthStatus> {
        const response = await apiClient.get<HealthStatus>("/health");
        return response.data;
    },

    // Retrieve OAuth client config from backend
    async getAuthConfig(): Promise<AuthConfig> {
        const response = await apiClient.get<AuthConfig>("/auth/config");
        return response.data;
    },

    // Authenticate with Google ID Token credential
    async loginWithGoogle(credential: string): Promise<{ token: string; user: User }> {
        const response = await apiClient.post<{ token: string; user: User }>("/auth/google", { credential });
        return response.data;
    },

    // Register user account with email & password
    async registerWithEmail(email: string, name: string, password: string): Promise<{ token: string; user: User }> {
        const response = await apiClient.post<{ token: string; user: User }>("/auth/register", { email, name, password });
        return response.data;
    },

    // Authenticate with email & password credentials
    async loginWithEmail(email: string, password: string): Promise<{ token: string; user: User }> {
        const response = await apiClient.post<{ token: string; user: User }>("/auth/login", { email, password });
        return response.data;
    },

    // Initialize password reset request
    async forgotPassword(email: string): Promise<{ message: string; reset_link?: string }> {
        const response = await apiClient.post<{ message: string; reset_link?: string }>("/auth/forgot-password", { email });
        return response.data;
    },

    // Complete password reset
    async resetPassword(token: string, password: string): Promise<{ message: string }> {
        const response = await apiClient.post<{ message: string }>("/auth/reset-password", { token, password });
        return response.data;
    },

    // Revoke user authentication session
    async logout(): Promise<void> {
        try {
            await apiClient.post("/auth/logout");
        } catch (e) {
            console.error("Auth logout endpoint error:", e);
        } finally {
            // Remove JWT Token and User Info
            localStorage.removeItem("token");
            localStorage.removeItem("user");
            localStorage.removeItem("remember_me");

            // Clear Chatbot History
            for (let i = localStorage.length - 1; i >= 0; i--) {
                const key = localStorage.key(i);
                if (key && key.startsWith("chat_history_")) {
                    localStorage.removeItem(key);
                }
            }

            // Clear Session Storage
            sessionStorage.clear();

            // Clear Google Authentication Session if logged in with Google
            try {
                if ((window as any).google?.accounts?.id) {
                    (window as any).google.accounts.id.disableAutoSelect();
                }
            } catch (err) {
                console.error("Failed to disable Google auto-select:", err);
            }
        }
    },

    // Self check current user profile details
    async getCurrentUser(): Promise<User> {
        const response = await apiClient.get<User>("/auth/me");
        return response.data;
    },

    // Get list of uploaded documents
    async getDocuments(): Promise<Document[]> {
        const response = await apiClient.get<Document[]>("/documents");
        return response.data;
    },

    // Get single document by ID
    async getDocumentById(id: number): Promise<Document> {
        const response = await apiClient.get<Document>(`/documents/${id}`);
        return response.data;
    },

    // Upload a document via multipart/form-data to POST /upload
    async uploadDocument(file: File, onUploadProgress?: (progressEvent: any) => void): Promise<Document> {
        const formData = new FormData();
        formData.append("file", file);

        const response = await apiClient.post<Document>("/upload", formData, {
            onUploadProgress,
        });
        return response.data;
    },

    // Delete a document by ID
    async deleteDocument(id: number): Promise<void> {
        await apiClient.delete(`/documents/${id}`);
    },

    // Get report data by document ID
    async getReport(documentId: number): Promise<any> {
        const response = await apiClient.get<any>(`/report/${documentId}`);
        return response.data;
    },

    // Get report status by document ID
    async getReportStatus(documentId: number): Promise<{ status: string }> {
        const response = await apiClient.get<{ status: string }>(`/report/${documentId}/status`);
        return response.data;
    },

    // Trigger analysis manually by document ID
    async triggerAnalysis(documentId: number): Promise<{ status: string; message: string }> {
        const response = await apiClient.post<any>(`/analyze/${documentId}`);
        return response.data;
    },

    // Send chat query to document chatbot endpoint
    async chatWithDocument(documentId: number, message: string): Promise<{ answer: string }> {
        const response = await apiClient.post<{ answer: string }>(`/report/${documentId}/chat`, { message });
        return response.data;
    }
};
