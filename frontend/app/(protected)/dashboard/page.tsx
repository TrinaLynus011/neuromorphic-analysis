"use client";

import React, { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { patientsService } from "../../../services/patients";
import { intelligenceService } from "../../../services/intelligence";
import { researchService } from "../../../services/research";
import { recommendationsService } from "../../../services/recommendations";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../../../components/ui/card";
import { Button } from "../../../components/ui/button";
import { Badge } from "../../../components/ui/badge";
import { Alert, AlertTitle, AlertDescription } from "../../../components/ui/alert";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "../../../components/ui/table";
import {
  Users,
  AlertTriangle,
  ArrowRight,
  TrendingUp,
  RefreshCw,
  Search,
  SlidersHorizontal,
  Plus,
  Activity,
  Heart,
  Calendar,
} from "lucide-react";
import Link from "next/link";
import { useSearchParams, useRouter } from "next/navigation";
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from "recharts";
import { motion } from "framer-motion";
import { PatientResponse } from "../../../types";

export default function ClinicalDashboard() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const queryClient = useQueryClient();
  const urlSearch = searchParams.get("search") || "";

  const [searchTerm, setSearchTerm] = useState(urlSearch);
  const [selectedRiskFilter, setSelectedRiskFilter] = useState<string>("ALL");

  useEffect(() => {
    setSearchTerm(urlSearch);
  }, [urlSearch]);

  // 1. Fetch Patients list
  const { data: patients = [], isLoading: loadingPatients, refetch: refetchPatients } = useQuery<PatientResponse[]>({
    queryKey: ["patients"],
    queryFn: () => patientsService.listPatients(),
  });

  // Extract Patient IDs for batch prediction
  const patientIds = patients.map((p: PatientResponse) => p.id);

  // 2. Fetch Batch predictions for patients
  const { data: risks = [], isLoading: loadingRisks, refetch: refetchRisks } = useQuery<any[]>({
    queryKey: ["batch-risks", patientIds],
    queryFn: () => intelligenceService.predictBatch({ patient_ids: patientIds }),
    enabled: patientIds.length > 0,
  });

  // 3. Mutator to seed cohort if empty
  const seedCohortMutation = useMutation<any, any, void>({
    mutationFn: () =>
      researchService.generateDataset({
        num_patients: 15,
        disease_prevalence: 0.35,
        vital_anomaly_rate: 0.2,
        version_str: "init_seed_cohort",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["patients"] });
    },
  });

  // Combine Patient data with their predicted risk score
  const patientsWithRisk = patients.map((patient: PatientResponse) => {
    const riskData = risks.find((r: any) => r.patient_id === patient.id);
    return {
      ...patient,
      risk_score: riskData?.risk_score !== undefined ? riskData.risk_score : 0.05,
      classification: riskData?.classification || "LOW",
    };
  });

  // Filtering
  const filteredPatients = patientsWithRisk.filter((p: any) => {
    const matchesSearch =
      p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      p.patient_id.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesRisk =
      selectedRiskFilter === "ALL" || p.classification === selectedRiskFilter;
    return matchesSearch && matchesRisk;
  });

  // Compute stats
  const totalCount = patientsWithRisk.length;
  const criticalCount = patientsWithRisk.filter((p: any) => p.classification === "CRITICAL").length;
  const highCount = patientsWithRisk.filter((p: any) => p.classification === "HIGH").length;
  const mediumCount = patientsWithRisk.filter((p: any) => p.classification === "MEDIUM").length;
  const lowCount = patientsWithRisk.filter((p: any) => p.classification === "LOW").length;

  const distributionData = [
    { name: "Low", value: lowCount, color: "#10b981" },
    { name: "Medium", value: mediumCount, color: "#f59e0b" },
    { name: "High", value: highCount, color: "#f97316" },
    { name: "Critical", value: criticalCount, color: "#f43f5e" },
  ].filter((d) => d.value > 0);

  // Trigger seed action
  const handleSeedCohort = () => {
    seedCohortMutation.mutate();
  };

  const handleRefresh = () => {
    refetchPatients();
    if (patientIds.length > 0) {
      refetchRisks();
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="space-y-6"
    >
      {/* Header Panel */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Clinical Monitoring Control</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Real-time explainable risk analytics for post-discharge home care.
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" size="sm" onClick={handleRefresh}>
            <RefreshCw className="mr-2 h-3.5 w-3.5" />
            Sync Feeds
          </Button>
        </div>
      </div>

      {/* Cohort Seeding CTA if Database is Empty */}
      {!loadingPatients && patients.length === 0 && (
        <Alert variant="info" className="border-emerald-500/20 bg-emerald-500/10">
          <Activity className="h-5 w-5 text-emerald-500" />
          <AlertTitle className="text-sm font-bold text-emerald-600 dark:text-emerald-400">
            Clinical Database Empty
          </AlertTitle>
          <AlertDescription className="text-xs mt-1.5 space-y-3">
            <p>
              No active patient files were found in the TimescaleDB database. You can automatically seed a synthetic cohort of 15 patients with cardiovascular and metabolic histories, complete with simulated vitals and medical events.
            </p>
            <Button
              variant="success"
              size="sm"
              onClick={handleSeedCohort}
              disabled={seedCohortMutation.isPending}
            >
              {seedCohortMutation.isPending ? "Generating clinical data..." : "Initialize Seed Cohort"}
            </Button>
          </AlertDescription>
        </Alert>
      )}

      {/* Metric Cards Summary */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="p-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-500 dark:text-slate-400 font-semibold">Active Care Cohort</span>
            <Users className="h-4 w-4 text-slate-400" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-3xl font-extrabold">{totalCount}</span>
            <span className="text-[10px] text-emerald-500 font-medium">Monitoring active</span>
          </div>
        </Card>

        <Card className="p-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <span className="text-xs text-rose-500 dark:text-rose-400 font-semibold">Critical Alarm</span>
            <AlertTriangle className="h-4 w-4 text-rose-500" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-3xl font-extrabold text-rose-500">{criticalCount}</span>
            <Badge variant="critical">Urgent ICU Review</Badge>
          </div>
        </Card>

        <Card className="p-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <span className="text-xs text-orange-500 dark:text-orange-400 font-semibold">High Risk Drivers</span>
            <TrendingUp className="h-4 w-4 text-orange-500" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-3xl font-extrabold text-orange-500">{highCount}</span>
            <Badge variant="high">Requires Check</Badge>
          </div>
        </Card>

        <Card className="p-4 bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between">
            <span className="text-xs text-emerald-500 dark:text-emerald-400 font-semibold">Stable Recovery</span>
            <Heart className="h-4 w-4 text-emerald-500" />
          </div>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="text-3xl font-extrabold text-emerald-500">{lowCount}</span>
            <Badge variant="low">LOW Risk</Badge>
          </div>
        </Card>
      </div>

      {/* Main Workspace Layout Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Column: Patients Table Directory */}
        <div className="lg:col-span-2 space-y-6">
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-2 sm:space-y-0 pb-4 border-b border-slate-100 dark:border-slate-800">
              <div>
                <CardTitle className="text-md font-bold">Patient Clinical Roster</CardTitle>
                <CardDescription className="text-xs">
                  Filter by risk tier and search demographics or identifiers.
                </CardDescription>
              </div>

              {/* Filters Panel */}
              <div className="flex flex-wrap gap-2">
                <select
                  value={selectedRiskFilter}
                  onChange={(e) => setSelectedRiskFilter(e.target.value)}
                  className="rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-xs px-2.5 py-1.5 focus:border-emerald-500 focus:outline-none"
                >
                  <option value="ALL">All Risks</option>
                  <option value="LOW">Low</option>
                  <option value="MEDIUM">Medium</option>
                  <option value="HIGH">High</option>
                  <option value="CRITICAL">Critical</option>
                </select>
                <div className="relative">
                  <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search name/ID..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-xs pl-8 pr-3.5 py-1.5 focus:border-emerald-500 focus:outline-none w-40"
                  />
                </div>
              </div>
            </CardHeader>
            <CardContent className="p-0">
              {loadingPatients || loadingRisks ? (
                <div className="p-8 text-center space-y-3">
                  <div className="h-8 w-8 animate-spin rounded-full border-4 border-emerald-500 border-t-transparent mx-auto"></div>
                  <p className="text-xs text-slate-500 dark:text-slate-400">Fetching live risk predictions...</p>
                </div>
              ) : filteredPatients.length === 0 ? (
                <div className="p-8 text-center text-xs text-slate-500">
                  No matching patients found.
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow className="border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/20">
                      <TableHead className="text-xs">Clinical ID</TableHead>
                      <TableHead className="text-xs">Patient</TableHead>
                      <TableHead className="text-xs">Demographics</TableHead>
                      <TableHead className="text-xs">SNN Risk score</TableHead>
                      <TableHead className="text-xs">Classification</TableHead>
                      <TableHead className="text-xs"></TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {filteredPatients.map((patient: any) => (
                      <TableRow key={patient.id} className="border-slate-100 dark:border-slate-800">
                        <TableCell className="font-mono text-xs">{patient.patient_id}</TableCell>
                        <TableCell className="font-semibold text-xs">{patient.name}</TableCell>
                        <TableCell className="text-xs text-slate-500">
                          {patient.age}y / {patient.gender}
                        </TableCell>
                        <TableCell className="font-semibold text-xs">
                          {(patient.risk_score * 100).toFixed(0)}%
                        </TableCell>
                        <TableCell>
                          <Badge
                            variant={
                              patient.classification.toLowerCase() as
                                | "low"
                                | "medium"
                                | "high"
                                | "critical"
                            }
                          >
                            {patient.classification}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <Link href={`/patients/${patient.id}`}>
                            <Button variant="ghost" size="sm" className="h-8 px-2">
                              <ArrowRight className="h-4 w-4" />
                            </Button>
                          </Link>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column: Charts and Follow-up Schedule */}
        <div className="space-y-6">
          {/* Risk distribution chart Card */}
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-bold">Cohorts Risk Splitting</CardTitle>
              <CardDescription className="text-[10px]">
                Breakdown of active patients classification tiers.
              </CardDescription>
            </CardHeader>
            <CardContent>
              {distributionData.length === 0 ? (
                <div className="h-48 flex items-center justify-center text-xs text-slate-500">
                  No data to plot. Seed cohort first.
                </div>
              ) : (
                <div className="h-48">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={distributionData}
                        innerRadius={55}
                        outerRadius={75}
                        paddingAngle={4}
                        dataKey="value"
                      >
                        {distributionData.map((entry: any, index: number) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          background: "#020617",
                          border: "1px solid #1e293b",
                          borderRadius: "8px",
                          fontSize: "11px",
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
              {/* Legend */}
              <div className="grid grid-cols-2 gap-2 mt-2 pt-2 border-t border-slate-100 dark:border-slate-800 text-[10px] font-semibold text-slate-500">
                {distributionData.map((d: any) => (
                  <div key={d.name} className="flex items-center space-x-2">
                    <span className="h-2 w-2 rounded-full" style={{ backgroundColor: d.color }} />
                    <span>
                      {d.name}: {d.value} ({((d.value / totalCount) * 100).toFixed(0)}%)
                    </span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Follow-up Schedule Preview Card */}
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-bold">Post-Discharge Schedule</CardTitle>
              <CardDescription className="text-[10px]">
                Clinician follow-up appointments scheduled for today.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-start space-x-3 p-2 bg-slate-50 dark:bg-slate-950/40 rounded border border-slate-100 dark:border-slate-800/40">
                <Calendar className="mt-0.5 h-4 w-4 text-emerald-500 shrink-0" />
                <div className="space-y-0.5">
                  <p className="text-xs font-bold leading-normal">Cardiology clinic review</p>
                  <p className="text-[10px] text-slate-500">PT-90412 / 10:30 AM</p>
                </div>
              </div>
              <div className="flex items-start space-x-3 p-2 bg-slate-50 dark:bg-slate-950/40 rounded border border-slate-100 dark:border-slate-800/40">
                <Calendar className="mt-0.5 h-4 w-4 text-emerald-500 shrink-0" />
                <div className="space-y-0.5">
                  <p className="text-xs font-bold leading-normal">Telehealth check-in</p>
                  <p className="text-[10px] text-slate-500">PT-81023 / 02:00 PM</p>
                </div>
              </div>
              <div className="flex items-start space-x-3 p-2 bg-slate-50 dark:bg-slate-950/40 rounded border border-slate-100 dark:border-slate-800/40">
                <Calendar className="mt-0.5 h-4 w-4 text-slate-400 shrink-0" />
                <div className="space-y-0.5">
                  <p className="text-xs font-bold leading-normal text-slate-500">Adherence medication audit</p>
                  <p className="text-[10px] text-slate-400">PT-77219 / 04:15 PM</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

      </div>
    </motion.div>
  );
}
