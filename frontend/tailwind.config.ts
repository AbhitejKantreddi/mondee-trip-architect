import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0A1E3F",       // navy primary
        mblue: "#1D4ED8",     // mondee blue
        sky: "#3B82F6",       // secondary highlight
        coral: "#FF6A3D",     // warm accent
        cloud: "#F4F7FB",     // bg tint
        slatetx: "#42506A",   // body text
        success: "#16A34A",   // high match scores
        hair: "#E3EAF3",      // card border
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "Segoe UI", "sans-serif"],
      },
      borderRadius: {
        "2xl": "1rem",
      },
      boxShadow: {
        card: "0 4px 24px -8px rgba(10, 30, 63, 0.14)",
      },
    },
  },
  plugins: [],
};

export default config;
