import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f7f7f6",
        surface: "#ffffff",
        line: "#e4e4e0",
        ink: "#18181b",
        muted: "#64645f",
      },
    },
  },
  plugins: [],
};

export default config;
