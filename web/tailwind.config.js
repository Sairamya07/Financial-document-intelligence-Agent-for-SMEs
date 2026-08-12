/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                primary: {
                    DEFAULT: "#2563EB",
                    light: "#3B82F6",
                    dark: "#1D4ED8",
                },
                accent: {
                    DEFAULT: "#10B981",
                    light: "#34D399",
                    dark: "#059669",
                },
                background: {
                    light: "#F8FAFC",
                    dark: "#020617",
                },
                text: {
                    light: "#0F172A",
                    muted: "#64748B",
                },
                danger: {
                    DEFAULT: "#EF4444",
                    light: "#F87171",
                },
                warning: {
                    DEFAULT: "#F59E0B",
                    light: "#FBBF24",
                }
            },
            fontFamily: {
                sans: ["Inter", "sans-serif"],
            },
            boxShadow: {
                soft: "0 4px 20px -2px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)",
                glass: "0 8px 32px 0 rgba(31, 38, 135, 0.07)",
            }
        },
    },
    plugins: [],
}
