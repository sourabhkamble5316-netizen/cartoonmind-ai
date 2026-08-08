import type { Metadata } from "next";
import "./globals.css";
import { Sidebar } from "@/components/layout/Sidebar";
import { Header } from "@/components/layout/Header";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { NetworkStatusBanner } from "@/components/common/NetworkStatusBanner";
import { TelemetryTracker } from "@/components/common/TelemetryTracker";
import { NotificationToast } from "@/components/layout/NotificationToast";
import { AuthProvider } from "@/components/auth/AuthProvider";

export const metadata: Metadata = {
  title: "CartoonMind AI — Production YouTube AI Ingestion Platform",
  description:
    "Enterprise AI platform for YouTube video ingestion, transcript chunking, semantic retrieval, and streaming chat assistant.",
  manifest: "/manifest.json",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark h-full">
      <body className="h-full bg-slate-950 text-slate-100 font-sans antialiased overflow-x-hidden">
        <AuthProvider>
          <TelemetryTracker />
          <NetworkStatusBanner />

          <div className="flex min-h-screen">
            {/* Navigation Sidebar */}
            <Sidebar />

            {/* Main Content Body */}
            <div className="flex-1 flex flex-col min-w-0">
              <Header />

              <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
                <ErrorBoundary fallbackTitle="Application View Error">
                  {children}
                </ErrorBoundary>
              </main>
            </div>
          </div>

          <NotificationToast />
        </AuthProvider>
      </body>
    </html>
  );
}
