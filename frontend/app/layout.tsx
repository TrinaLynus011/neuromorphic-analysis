import type { Metadata } from "next";
import "../styles/globals.css";
import { QueryProvider } from "../providers/query-provider";
import { ThemeProvider } from "../providers/theme-provider";
import { AuthProvider } from "../context/auth-context";

export const metadata: Metadata = {
  title: "NeuCareFlow Platform",
  description: "Continuous Explainable Hospital Readmission Predictions",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="bg-slate-50 text-slate-950 antialiased min-h-screen dark:bg-slate-950 dark:text-slate-50">
        <QueryProvider>
          <ThemeProvider>
            <AuthProvider>{children}</AuthProvider>
          </ThemeProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
