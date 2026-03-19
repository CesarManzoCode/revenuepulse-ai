import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      boxShadow: {
        card: "0 8px 24px rgba(15, 23, 42, 0.08)"
      },
      colors: {
        slate: {
          950: "#020617"
        }
      }
    }
  },
  plugins: []
} satisfies Config;
