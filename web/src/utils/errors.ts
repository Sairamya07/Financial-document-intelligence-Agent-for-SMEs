export const getErrorMessage = (err: any): string => {
    if (err && err.response) {
        // The server responded with a status code that falls out of the range of 2xx
        const data = err.response.data;
        if (data) {
            if (typeof data.detail === "string") return data.detail;
            if (typeof data.message === "string") return data.message;
            if (Array.isArray(data.detail)) {
                // Pydantic validation errors
                return data.detail.map((e: any) => {
                    const field = e.loc ? e.loc.filter((l: any) => l !== "body").join(".") : "field";
                    return `${field}: ${e.msg}`;
                }).join("; ");
            }
        }
        return `Request failed with status ${err.response.status}`;
    } else if (err && err.request) {
        // The request was made but no response was received
        return "Network connection issue. Please check if the server is running.";
    } else {
        // Something happened in setting up the request
        return err?.message || "An unexpected error occurred.";
    }
};
