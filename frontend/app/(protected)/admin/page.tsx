"use client";

import React, { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../../services/api-client";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../../../components/ui/card";
import { Button } from "../../../components/ui/button";
import { Badge } from "../../../components/ui/badge";
import { Alert, AlertTitle, AlertDescription } from "../../../components/ui/alert";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "../../../components/ui/table";
import {
  Settings,
  ShieldCheck,
  Server,
  Activity,
  Archive,
  Terminal,
  CheckCircle,
  Database,
  Trash2,
  RefreshCw,
  SlidersHorizontal,
} from "lucide-react";
import { useAuth } from "../../../context/auth-context";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";

export default function AdminDashboard() {
  const { user, hasPermission } = useAuth();
  const router = useRouter();
  const queryClient = useQueryClient();
  const [logsArchived, setLogsArchived] = useState(false);

  // Check permissions
  React.useEffect(() => {
    if (!hasPermission("admin_control")) {
      // Redirect clinical users away if they lack admin permissions
      router.push("/dashboard");
    }
  }, [hasPermission, router]);

  // 1. Fetch Backend health status
  const { data: health, isLoading: loadingHealth, refetch: refetchHealth } = useQuery<any>({
    queryKey: ["backend-health"],
    queryFn: () => fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/../health`).then(res => res.json()).catch(() => ({ status: "unavailable", environment: "unknown" })),
  });

  // Mutator to archive logs
  const archiveLogsMutation = useMutation<any, any, void>({
    mutationFn: () => apiClient.delete("/admin/audit-logs"),
    onSuccess: () => {
      setLogsArchived(true);
      setTimeout(() => setLogsArchived(false), 5000);
    },
  });

  // Mock active system users database
  const systemUsers = [
    { id: "u-1", name: "DR. JANE DOE", email: "jane.doe@neucare.org", role: "Clinician", permissions: "Read / Write Vitals", status: "Active" },
    { id: "u-2", name: "DR. TRINA LYNUS", email: "researcher@neucare.org", role: "Researcher", permissions: "Read Patient / Run Pipelines", status: "Active" },
    { id: "u-3", name: "ADMIN ARCHITECT", email: "admin@neucareflow.com", role: "Administrator", permissions: "Full Access / Controls", status: "Active" },
  ];

  // Mock active audit logs
  const auditLogs = [
    { id: "a-1", user: "admin@neucareflow.com", action: "CREATE_PATIENT", table: "clinical_patients", timestamp: "2026-07-14 15:32:10", details: "ID: PT-90412" },
    { id: "a-2", user: "jane.doe@neucare.org", action: "LOG_VITALS", table: "clinical_heart_rates", timestamp: "2026-07-14 16:44:02", details: "HR: 92 BPM" },
    { id: "a-3", user: "researcher@neucare.org", action: "RUN_PIPELINE", table: "research_runs", timestamp: "2026-07-14 17:10:55", details: "SNN Benchmark" },
  ];

  // Mock docker container status monitoring parameters
  const dockerServices = [
    { name: "neucareflow-postgres", status: "Healthy", uptime: "24 hours", port: "5432" },
    { name: "neucareflow-neo4j", status: "Healthy", uptime: "24 hours", port: "7474" },
    { name: "neucareflow-kafka", status: "Healthy", uptime: "24 hours", port: "9092" },
    { name: "neucareflow-backend", status: "Healthy", uptime: "24 hours", port: "8000" },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Administrative Diagnostics Control</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Monitor API gateways, docker containers status parameters, audit clinical logs, and govern credentials.
          </p>
        </div>
      </div>

      {/* Grid: Health indicators */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        
        {/* Core System Health Diagnostics card */}
        <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm font-bold flex items-center">
                <Server className="h-4.5 w-4.5 text-emerald-500 mr-2" />
                API Gateway Health
              </CardTitle>
              <Button variant="ghost" size="sm" onClick={() => refetchHealth()} className="h-7 w-7 p-0">
                <RefreshCw className="h-3 w-3" />
              </Button>
            </div>
            <CardDescription className="text-[10px]">
              Verifies backend response latency and environment.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-1">
              <span className="text-slate-500 font-semibold">FastAPI status:</span>
              {loadingHealth ? (
                <span className="h-2 w-2 animate-ping rounded-full bg-emerald-500" />
              ) : health?.status === "healthy" ? (
                <Badge variant="low">HEALTHY (200 OK)</Badge>
              ) : (
                <Badge variant="critical">UNAVAILABLE</Badge>
              )}
            </div>
            <div className="flex justify-between items-center py-1">
              <span className="text-slate-500 font-semibold">Running environment:</span>
              <span className="font-mono text-slate-800 dark:text-slate-200 capitalize">
                {health?.environment || "development"}
              </span>
            </div>
            <div className="flex justify-between items-center py-1">
              <span className="text-slate-500 font-semibold">API Version:</span>
              <span className="font-mono text-slate-800 dark:text-slate-200">
                {health?.api_version || "1.0.0"}
              </span>
            </div>
          </CardContent>
        </Card>

        {/* Docker Containers status card */}
        <Card className="md:col-span-2 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-bold flex items-center">
              <Terminal className="h-4.5 w-4.5 text-emerald-500 mr-2" />
              Docker Container Orchestrator Status
            </CardTitle>
            <CardDescription className="text-[10px]">
              Current status of microservices configured in docker-compose.yml.
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow className="border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/20 text-[10px]">
                  <TableHead className="text-xs">Container name</TableHead>
                  <TableHead className="text-xs">Uptime</TableHead>
                  <TableHead className="text-xs">Port map</TableHead>
                  <TableHead className="text-xs">Orchestration status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {dockerServices.map((srv) => (
                  <TableRow key={srv.name} className="border-slate-100 dark:border-slate-800 text-xs">
                    <TableCell className="font-mono text-[11px] font-bold">{srv.name}</TableCell>
                    <TableCell className="text-slate-500">{srv.uptime}</TableCell>
                    <TableCell className="font-mono text-[11px]">{srv.port}</TableCell>
                    <TableCell>
                      <Badge variant="low" className="flex items-center space-x-1 w-max">
                        <CheckCircle className="h-3 w-3 mr-1 text-emerald-500" />
                        Healthy
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

      </div>

      {/* Audit Log Panel and Clinical users Governing */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left: Audit Log listing */}
        <div className="lg:col-span-2 space-y-6">
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-2 sm:space-y-0 pb-4 border-b border-slate-100 dark:border-slate-800">
              <div>
                <CardTitle className="text-sm font-bold flex items-center">
                  <Activity className="h-4.5 w-4.5 text-emerald-500 mr-2" />
                  EHR Clinical Audit Logs
                </CardTitle>
                <CardDescription className="text-[10px]">
                  Unmodifiable records documenting patient workspace transactions.
                </CardDescription>
              </div>

              {/* Archive logs button */}
              <Button
                variant="outline"
                size="sm"
                className="h-8 text-[10px] py-1 border-rose-500/25 bg-rose-500/5 hover:bg-rose-500/10 text-rose-500"
                onClick={() => archiveLogsMutation.mutate()}
                disabled={archiveLogsMutation.isPending}
              >
                <Archive className="h-3.5 w-3.5 mr-1" />
                Archive Audit Logs
              </Button>
            </CardHeader>
            <CardContent className="p-0">
              {logsArchived && (
                <Alert variant="info" className="m-4 py-2 border-emerald-500/20 bg-emerald-500/10">
                  <CheckCircle className="h-4 w-4 text-emerald-500" />
                  <AlertDescription className="text-xs text-emerald-600 dark:text-emerald-400">
                    Clinical audit logs successfully archived to database records.
                  </AlertDescription>
                </Alert>
              )}

              <Table>
                <TableHeader>
                  <TableRow className="border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/20 text-[10px]">
                    <TableHead className="text-xs">User</TableHead>
                    <TableHead className="text-xs">Action</TableHead>
                    <TableHead className="text-xs">Database table</TableHead>
                    <TableHead className="text-xs">Details</TableHead>
                    <TableHead className="text-xs">Timestamp</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {auditLogs.map((log) => (
                    <TableRow key={log.id} className="border-slate-100 dark:border-slate-800 text-xs">
                      <TableCell className="font-semibold">{log.user}</TableCell>
                      <TableCell>
                        <Badge variant="secondary">{log.action}</Badge>
                      </TableCell>
                      <TableCell className="font-mono text-[10px] text-slate-500">{log.table}</TableCell>
                      <TableCell className="font-mono text-[10px]">{log.details}</TableCell>
                      <TableCell className="text-slate-400 text-[10px] font-mono">{log.timestamp}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>

        {/* Right: Active Credential governances */}
        <div className="space-y-6">
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-bold flex items-center">
                <ShieldCheck className="h-4.5 w-4.5 text-emerald-500 mr-2" />
                Active Clinical Staff Governs
              </CardTitle>
              <CardDescription className="text-[10px]">
                EHR registered clinicians and active roles.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {systemUsers.map((usr) => (
                <div key={usr.id} className="p-3 bg-slate-50 dark:bg-slate-950/40 border border-slate-100 dark:border-slate-800/40 rounded-lg space-y-2 text-xs">
                  <div className="flex justify-between items-center">
                    <span className="font-bold">{usr.name}</span>
                    <Badge variant={usr.role === "Administrator" ? "critical" : usr.role === "Researcher" ? "medium" : "low"}>
                      {usr.role}
                    </Badge>
                  </div>
                  <div className="text-[10px] text-slate-500">
                    <p className="truncate font-semibold">Email: {usr.email}</p>
                    <p className="mt-1">Scopes: <strong className="text-slate-600 dark:text-slate-400 font-mono">{usr.permissions}</strong></p>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

      </div>
    </motion.div>
  );
}
