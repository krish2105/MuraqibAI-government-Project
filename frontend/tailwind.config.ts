import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Governance command-center palette.
        ink: {
          950: "#05070B",
          900: "#0A0E14",
          800: "#0F141C",
          700: "#161C26",
          600: "#1E2733",
        },
        teal: {
          DEFAULT: "#2DD4BF",
          bright: "#14F1D9",
          dim: "#0E8577",
        },
        severity: {
          critical: "#FB4E6D",
          high: "#FB923C",
          medium: "#FACC15",
          low: "#38BDF8",
          info: "#94A3B8",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      boxShadow: {
        glow: "0 0 40px -8px rgba(45, 212, 191, 0.45)",
        panel: "0 8px 40px -12px rgba(0, 0, 0, 0.6)",
      },
      backgroundImage: {
        "grid-teal":
          "linear-gradient(rgba(45,212,191,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(45,212,191,0.06) 1px, transparent 1px)",
        "radial-teal":
          "radial-gradient(circle at 50% 0%, rgba(45,212,191,0.18), transparent 60%)",
      },
      keyframes: {
        "pulse-ring": {
          "0%": { transform: "scale(0.9)", opacity: "0.7" },
          "100%": { transform: "scale(1.8)", opacity: "0" },
        },
        marquee: {
          "0%": { transform: "translateX(0)" },
          "100%": { transform: "translateX(-50%)" },
        },
        shimmer: {
          "100%": { transform: "translateX(100%)" },
        },
      },
      animation: {
        "pulse-ring": "pulse-ring 2s ease-out infinite",
        marquee: "marquee 28s linear infinite",
        shimmer: "shimmer 1.6s infinite",
      },
    },
  },
  plugins: [],
};

export default config;
