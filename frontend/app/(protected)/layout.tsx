"use client";

import React, { useState, useEffect } from "react";
import { useAuth } from "../../context/auth-context";
import { useTheme } from "../../providers/theme-provider";
import { useRouter, usePathname } from "next/navigation";
import {
  Activity,
  User,
  Users,
  Search,
  Bell,
  Sun,
  Moon,
  LogOut,
  Settings,
  Database,
  SearchCode,
  AlertTriangle,
} from "lucide-react";
import Link from "next/link";
import { Badge } from "../../components/ui/badge";

export default function ProtectedLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { user, isAuthenticated, isLoading, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const router = useRouter();
  const pathname = usePathname();
  
  const [searchQuery, setSearchQuery] = useState("");
  const [alertOpen, setAlertOpen] = useState(false);

  // Mock critical notifications feed for clinicians
  const [notifications, setNotifications] = useState([
    {
      id: "notif-1",
      patientId: "90412",
      patientUuid: "a3b1c2d3-e4f5-6789-0123-456789abcdef", // Dummy Uuid matching DB structure
      message: "PT-90412 Alert: SpO2 dropped below 92% (Hypoxia)",
      severity: "critical",
      time: "2 mins ago",
    },
    {
      id: "notif-2",
      patientId: "81023",
      patientUuid: "b4c2d3e4-f5a6-7890-1234-567890abcdef",
      message: "PT-81023 Warning: Heart rate tachycardia (HR > 105)",
      severity: "medium",
      time: "15 mins ago",
    },
    {
      id: "notif-3",
      patientId: "77219",
      patientUuid: "c5d3e4f5-a6b7-8901-2345-678901abcdef",
      message: "PT-77219 Reminder: Discharge follow-up clinic appointment scheduled",
      severity: "low",
      time: "1 hr ago",
    },
  ]);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isLoading, isAuthenticated, router]);

  if (isLoading) {
    return (
      <div className="flex h-screen w-screen items-center justify-center bg-slate-950 text-slate-50">
        <div className="flex flex-col items-center space-y-4">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-emerald-500 border-t-transparent"></div>
          <p className="text-sm font-medium text-slate-400">Loading clinical workspace...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) return null;

  const sidebarLinks = [
    {
      name: "Clinical Dashboard",
      href: "/dashboard",
      icon: Users,
    },
    {
      name: "Research Hub",
      href: "/research",
      icon: Database,
      permission: "research_metrics",
    },
    {
      name: "Admin Control",
      href: "/admin",
      icon: Settings,
      permission: "admin_control",
    },
  ];

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    
    // Quick search for patient IDs (numeric e.g. 90412 or standard query)
    // In our mockup, search queries redirect to dashboard search or patients page
    router.push(`/dashboard?search=${encodeURIComponent(searchQuery)}`);
    setSearchQuery("");
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-50 text-slate-950 dark:bg-slate-950 dark:text-slate-50">
      {/* Sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col border-r border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900/50 dark:backdrop-blur-xl">
        {/* Brand */}
        <div className="flex h-16 items-center justify-between border-b border-slate-200 px-6 dark:border-slate-800">
          <div className="flex items-center space-x-2">
            <Activity className="h-6 w-6 text-emerald-500 animate-pulse" />
            <span className="text-lg font-bold tracking-tight text-slate-900 dark:text-slate-100">
              NeuCare<span className="text-emerald-500">Flow</span>
            </span>
          </div>
          <span className="text-[10px] uppercase font-bold tracking-widest bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 px-2 py-0.5 rounded border border-emerald-500/20">
            v1.0
          </span>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1.5 px-4 py-6">
          {sidebarLinks.map((link) => {
            // Check permission if link requires it
            if (link.permission) {
              const hasPermission = user?.roles.some((role) =>
                role.permissions.some((p) => p.name === link.permission)
              );
              if (!hasPermission) return null;
            }

            const isActive = pathname === link.href;

            return (
              <Link
                key={link.name}
                href={link.href}
                className={`flex items-center space-x-3 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                  isActive
                    ? "bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-slate-50"
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/50 dark:hover:text-slate-100"
                }`}
              >
                <link.icon className={`h-4.5 w-4.5 ${isActive ? "text-emerald-500" : ""}`} />
                <span>{link.name}</span>
              </Link>
            );
          })}
        </nav>

        {/* Clinician Card */}
        <div className="border-t border-slate-200 p-4 dark:border-slate-800">
          <div className="flex items-center space-x-3 rounded-lg p-2 bg-slate-50 dark:bg-slate-950/40 border border-slate-200/50 dark:border-slate-800/40">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/20">
              {user?.name?.slice(0, 2) || "CL"}
            </div>
            <div className="flex-1 overflow-hidden">
              <p className="truncate text-xs font-semibold text-slate-800 dark:text-slate-200">
                {user?.name || "Clinician User"}
              </p>
              <p className="truncate text-[10px] text-slate-500 dark:text-slate-400">
                {user?.roles?.[0]?.name || "Medical Officer"}
              </p>
            </div>
            <button
              onClick={logout}
              className="text-slate-400 hover:text-rose-500 dark:hover:text-rose-400 transition-colors"
              title="Logout"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Workspace Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Header */}
        <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-6 dark:border-slate-800 dark:bg-slate-950">
          <div className="flex items-center space-x-4 flex-1">
            {/* Mobile Nav Button */}
            <div className="flex items-center space-x-2 md:hidden">
              <Activity className="h-6 w-6 text-emerald-500" />
              <span className="font-bold">NCF</span>
            </div>

            {/* Quick Search */}
            <form onSubmit={handleSearchSubmit} className="hidden sm:flex relative w-80">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="text"
                placeholder="Search patient EHR ID (e.g. 90412)..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full rounded-lg border border-slate-200 bg-slate-50 py-1.5 pl-9 pr-4 text-xs outline-none transition-all focus:border-emerald-500 focus:bg-white dark:border-slate-800 dark:bg-slate-900 dark:focus:border-emerald-500"
              />
            </form>
          </div>

          {/* Action Items */}
          <div className="flex items-center space-x-4">
            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100 transition-colors"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>

            {/* Alert Notifications Center */}
            <div className="relative">
              <button
                onClick={() => setAlertOpen(!alertOpen)}
                className="relative rounded-lg p-2 text-slate-500 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-100 transition-colors"
              >
                <Bell className="h-4 w-4" />
                {notifications.some(n => n.severity === "critical") && (
                  <span className="absolute right-1.5 top-1.5 flex h-2 w-2">
                    <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-rose-400 opacity-75"></span>
                    <span className="relative inline-flex h-2 w-2 rounded-full bg-rose-500"></span>
                  </span>
                )}
              </button>

              {/* Notifications Dropdown */}
              {alertOpen && (
                <>
                  <div
                    className="fixed inset-0 z-30"
                    onClick={() => setAlertOpen(false)}
                  />
                  <div className="absolute right-0 mt-2 w-80 rounded-xl border border-slate-200 bg-white p-2 shadow-lg dark:border-slate-800 dark:bg-slate-900 z-40">
                    <div className="flex items-center justify-between border-b border-slate-200 pb-2 px-3 dark:border-slate-800">
                      <span className="text-xs font-semibold">Active Deterioration Alarms</span>
                      <Badge variant="critical">Live Monitor</Badge>
                    </div>
                    <div className="divide-y divide-slate-100 dark:divide-slate-800">
                      {notifications.map((n) => (
                        <div
                          key={n.id}
                          onClick={() => {
                            setAlertOpen(false);
                            // Navigate directly to search dashboard result
                            router.push(`/dashboard?search=${n.patientId}`);
                          }}
                          className="flex items-start space-x-3 p-3 hover:bg-slate-50 dark:hover:bg-slate-800/40 cursor-pointer transition-colors"
                        >
                          <AlertTriangle className={`mt-0.5 h-4 w-4 shrink-0 ${
                            n.severity === "critical" ? "text-rose-500" : n.severity === "medium" ? "text-amber-500" : "text-sky-500"
                          }`} />
                          <div className="flex-1 space-y-0.5">
                            <p className="text-[11px] font-medium leading-normal text-slate-800 dark:text-slate-200">
                              {n.message}
                            </p>
                            <span className="text-[9px] text-slate-400">{n.time}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              )}
            </div>

            {/* Logout Mobile Link */}
            <button
              onClick={logout}
              className="flex md:hidden rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-rose-500 transition-colors"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* Content Wrapper */}
        <main className="flex-1 overflow-y-auto p-6 bg-slate-50/50 dark:bg-slate-950/20">
          {children}
        </main>
      </div>
    </div>
  );
}
