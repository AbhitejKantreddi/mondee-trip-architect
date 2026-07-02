import type { Metadata, Viewport } from "next";
import "./globals.css";

export const viewport: Viewport = {
  themeColor: "#0A1E3F",
};

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "https://mondee-trip-architect.vercel.app";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: "Mondee AI Trip Architect",
  description:
    "An autonomous AI Trip Architect — live web research, multi-step reasoning, and a real day-by-day itinerary. Setting a new standard for meaningful travel.",
  applicationName: "Mondee AI Trip Architect",
  openGraph: {
    title: "Mondee AI Trip Architect",
    description:
      "Describe a trip and watch a six-step AI agent research it live, rank the best-fit options, and hand you a real itinerary, budget, and PDF.",
    type: "website",
    siteName: "Mondee AI Trip Architect",
  },
  twitter: {
    card: "summary_large_image",
    title: "Mondee AI Trip Architect",
    description:
      "Autonomous, tool-using AI travel planner — live search, multi-step reasoning, ranked itinerary + PDF.",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
        {/* respect OS dark mode */}
        <script
          dangerouslySetInnerHTML={{
            __html: `try{if(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches){document.documentElement.classList.add('dark')}}catch(e){}`,
          }}
        />
      </head>
      <body className="min-h-screen font-sans">{children}</body>
    </html>
  );
}
