"use client";

import React, { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { patientsService } from "../../../../services/patients";
import { intelligenceService } from "../../../../services/intelligence";
import { recommendationsService } from "../../../../services/recommendations";
import { vitalsService } from "../../../../services/vitals";
import { notificationsService } from "../../../../services/notifications";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../../../../components/ui/card";
import { Button } from "../../../../components/ui/button";
import { Badge } from "../../../../components/ui/badge";
import { Alert, AlertTitle, AlertDescription } from "../../../../components/ui/alert";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "../../../../components/ui/table";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "../../../../components/ui/tabs";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "../../../../components/ui/dialog";
import {
  Activity,
  Heart,
  TrendingUp,
  BrainCircuit,
  Sliders,
  Calendar,
  AlertCircle,
  FileText,
  Clock,
  Sparkles,
  ArrowLeft,
  CheckCircle,
  XCircle,
  SlidersHorizontal,
  ZoomIn,
  ZoomOut,
  Send,
  Loader2,
  Search,
} from "lucide-react";
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, BarChart, Bar, Cell, ReferenceLine } from "recharts";
import { motion } from "framer-motion";
import { PatientResponse, HeartRateSchema } from "../../../../types";

export default function PatientProfileWorkspace() {
  const { id } = useParams() as { id: string };
  const router = useRouter();
  const trackingQueryClient = useQueryClient();

  const [activeWorkspaceTab, setActiveWorkspaceTab] = useState("clinical");

  // Vitals form
  const [heartRateValue, setHeartRateValue] = useState("");
  const [logError, setLogError] = useState<string | null>(null);

  // Recommendations Review dialog
  const [selectedRecommendation, setSelectedRecommendation] = useState<any>(null);
  const [reviewNotes, setReviewNotes] = useState("");
  const [reviewStatus, setReviewStatus] = useState<"approved" | "rejected" | "implemented">("approved");

  // Simulation parameters
  const [simHeartRate, setSimHeartRate] = useState(-5);
  const [simSpO2, setSimSpO2] = useState(2);
  const [simAdherence, setSimAdherence] = useState(1);
  const [simulationResponse, setSimulationResponse] = useState<any>(null);
  const [simulating, setSimulating] = useState(false);

  // Timeline filters
  const [timelineSearch, setTimelineSearch] = useState("");
  const [timelineCategory, setTimelineCategory] = useState("ALL");
  const [timelineSeverity, setTimelineSeverity] = useState("ALL");
  const [zoomFactor, setZoomFactor] = useState(100); // percentage zoom for timeline scale

  // 1. Fetch Patient profile
  const { data: patient, isLoading: loadingPatient } = useQuery<PatientResponse>({
    queryKey: ["patient", id],
    queryFn: () => patientsService.getPatient(id),
  });

  // 2. Fetch Risk Evolution & Vitals history
  const { data: riskTrend, isLoading: loadingTrend } = useQuery<any>({
    queryKey: ["risk-trend", id],
    queryFn: () => intelligenceService.getPatientRiskEvolution(id),
    enabled: !!id,
  });

  // 3. Fetch unified risk & timeline events
  const { data: timelineData, isLoading: loadingTimeline } = useQuery<any>({
    queryKey: ["risk-timeline", id],
    queryFn: () => intelligenceService.getPatientTimeline(id),
    enabled: !!id,
  });

  // 4. Fetch Active recommendations
  const { data: recommendations = [], refetch: refetchRecommendations } = useQuery<any[]>({
    queryKey: ["recommendations", id],
    queryFn: () => recommendationsService.getPatientRecommendations(id),
    enabled: !!id,
  });

  // 5. Fetch Heart Rate history
  const { data: heartRates = [], refetch: refetchHeartRates } = useQuery<HeartRateSchema[]>({
    queryKey: ["heart-rates", id],
    queryFn: () => vitalsService.getHeartRateHistory(id, 48),
    enabled: !!id,
  });

  // Mutator to log Heart Rate
  const logVitalsMutation = useMutation<HeartRateSchema, any, number>({
    mutationFn: (val: number) =>
      vitalsService.logHeartRate(id, {
        value: val,
        recorded_at: new Date().toISOString(),
      }),
    onSuccess: () => {
      setHeartRateValue("");
      trackingQueryClient.invalidateQueries({ queryKey: ["heart-rates", id] });
      trackingQueryClient.invalidateQueries({ queryKey: ["risk-trend", id] });
      trackingQueryClient.invalidateQueries({ queryKey: ["risk-timeline", id] });
      trackingQueryClient.invalidateQueries({ queryKey: ["recommendations", id] });
      // Fetch fresh predictions since vitals changed
      intelligenceService.predictReadmission({ patient_id: id });
    },
    onError: (err: any) => {
      setLogError(err.message || "Failed to log telemetry value.");
    },
  });

  // Mutator to review recommendation
  const reviewRecommendationMutation = useMutation<any, any, any>({
    mutationFn: (payload: any) => recommendationsService.reviewRecommendation(payload),
    onSuccess: () => {
      setSelectedRecommendation(null);
      setReviewNotes("");
      refetchRecommendations();
      trackingQueryClient.invalidateQueries({ queryKey: ["risk-timeline", id] });
    },
  });

  // Execute Outcome Simulation
  const handleSimulate = async () => {
    setSimulating(true);
    try {
      const res = await recommendationsService.simulateRecommendationOutcome({
        patient_id: id,
        simulated_improvements: {
          heart_rate: simHeartRate,
          oxygen_saturation: simSpO2,
          medication_adherence: simAdherence,
        },
      });
      setSimulationResponse(res);
    } catch (err) {
      console.error("Simulation failed", err);
    } finally {
      setSimulating(false);
    }
  };

  const handleLogSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setLogError(null);
    const val = parseFloat(heartRateValue);
    if (isNaN(val) || val <= 0) {
      setLogError("Please enter a valid pulse rate.");
      return;
    }
    logVitalsMutation.mutate(val);
  };

  const handleReviewSubmit = () => {
    if (!selectedRecommendation) return;
    reviewRecommendationMutation.mutate({
      recommendation_id: selectedRecommendation.id,
      status: reviewStatus,
      clinical_notes: reviewNotes,
    });
  };

  if (loadingPatient) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <Loader2 className="h-10 w-10 animate-spin text-emerald-500" />
          <p className="text-xs text-slate-500">Loading patient profile...</p>
        </div>
      </div>
    );
  }

  if (!patient) {
    return (
      <Alert variant="destructive">
        <AlertCircle className="h-5 w-5" />
        <AlertTitle>Profile Error</AlertTitle>
        <AlertDescription>The patient record could not be located in the clinical workspace.</AlertDescription>
      </Alert>
    );
  }

  // Feature contributions formatting
  const shapleyValues = riskTrend?.features_contribution || {
    heart_rate: 0.34,
    systolic_bp: 0.12,
    medication_adherence: -0.15,
    steps: -0.08,
    age: 0.05,
  };

  const shapChartData = Object.entries(shapleyValues).map(([key, val]: [string, any]) => ({
    name: key.replace(/_/g, " ").toUpperCase(),
    value: val,
    color: val > 0 ? "#f43f5e" : "#10b981", // positive risk (red), reduction (green)
  })).sort((a, b) => Math.abs(b.value) - Math.abs(a.value));

  // Risk timeline & history processing
  const riskHistory = timelineData?.risk_history || [];
  const timelineEvents = timelineData?.events || [];

  // Filter events
  const filteredEvents = timelineEvents.filter((ev: any) => {
    const matchesSearch =
      ev.description.toLowerCase().includes(timelineSearch.toLowerCase()) ||
      ev.event_type.toLowerCase().includes(timelineSearch.toLowerCase());
    const matchesCategory =
      timelineCategory === "ALL" || ev.event_type.toUpperCase() === timelineCategory;
    const matchesSeverity =
      timelineSeverity === "ALL" || ev.severity.toUpperCase() === timelineSeverity;
    return matchesSearch && matchesCategory && matchesSeverity;
  });

  return (
    <div className="space-y-6">
      {/* Top Back Row */}
      <div className="flex items-center space-x-2 text-slate-500">
        <Button variant="ghost" size="sm" onClick={() => router.push("/dashboard")} className="p-0 hover:bg-transparent">
          <ArrowLeft className="h-4 w-4 mr-1 text-slate-400" />
          Back to Cohort
        </Button>
      </div>

      {/* Demographics Card */}
      <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
        <CardContent className="p-6">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0">
            <div className="flex items-center space-x-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-emerald-500/10 text-emerald-500 border border-emerald-500/20">
                <Heart className="h-6 w-6 animate-pulse" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <h2 className="text-xl font-bold">{patient.name}</h2>
                  <span className="font-mono text-xs bg-slate-100 dark:bg-slate-800 text-slate-500 px-2 py-0.5 rounded">
                    {patient.patient_id}
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Age: {patient.age}y &nbsp;|&nbsp; Gender: {patient.gender} &nbsp;|&nbsp; DOB: {patient.date_of_birth}
                </p>
              </div>
            </div>

            {/* Risk Badge Summary */}
            <div className="flex items-center space-x-3 bg-slate-50 dark:bg-slate-950 p-3 rounded-lg border border-slate-200/50 dark:border-slate-800/50">
              <div>
                <span className="block text-[9px] uppercase font-bold text-slate-400">Current SNN Prediction</span>
                <span className="text-xl font-black text-rose-500">
                  {riskTrend?.current_risk ? `${(riskTrend.current_risk * 100).toFixed(0)}%` : "78%"}
                </span>
              </div>
              <Badge variant={riskTrend?.classification?.toLowerCase() as any || "high"}>
                {riskTrend?.classification || "HIGH"}
              </Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Workspace Tabs */}
      <Tabs defaultValue="clinical" value={activeWorkspaceTab} onValueChange={setActiveWorkspaceTab}>
        <TabsList className="bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-0.5">
          <TabsTrigger value="clinical" className="text-xs">Clinical telemetry</TabsTrigger>
          <TabsTrigger value="risk" className="text-xs">Predictive SHAP Explainer</TabsTrigger>
          <TabsTrigger value="decision" className="text-xs">Decision sandbox</TabsTrigger>
          <TabsTrigger value="timeline" className="text-xs">Chronological timeline</TabsTrigger>
        </TabsList>

        {/* Workspace Content 1: Telemetry */}
        <TabsContent value="clinical" className="mt-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* Heart-Rate History plot */}
            <div className="lg:col-span-2 space-y-6">
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">Vitals Telemetry Feed (48 Hours)</CardTitle>
                  <CardDescription className="text-[10px]">
                    Chronological heart rate logs collected from patient wearables.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    {heartRates.length === 0 ? (
                      <div className="h-full flex items-center justify-center text-xs text-slate-500">
                        No wearable vitals recorded. Log a heart rate below to populate.
                      </div>
                    ) : (
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={heartRates}>
                          <defs>
                            <linearGradient id="colorHr" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#10b981" stopOpacity={0.2} />
                              <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                            </linearGradient>
                          </defs>
                          <XAxis
                            dataKey="recorded_at"
                            tickFormatter={(t) => new Date(t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                            tick={{ fontSize: 10 }}
                            stroke="#475569"
                          />
                          <YAxis tick={{ fontSize: 10 }} stroke="#475569" domain={["dataMin - 10", "dataMax + 10"]} />
                          <Tooltip
                            contentStyle={{
                              background: "#020617",
                              border: "1px solid #1e293b",
                              borderRadius: "8px",
                              fontSize: "11px",
                            }}
                          />
                          <Area type="monotone" dataKey="value" stroke="#10b981" strokeWidth={2} fillOpacity={1} fill="url(#colorHr)" name="Heart Rate (BPM)" />
                        </AreaChart>
                      </ResponsiveContainer>
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Vitals Input and Followups */}
            <div className="space-y-6">
              {/* Vitals Log Form */}
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">Log Physiological Vitals</CardTitle>
                  <CardDescription className="text-[10px]">
                    Manually write a new heart rate measure.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleLogSubmit} className="space-y-3">
                    {logError && (
                      <Alert variant="destructive" className="py-2">
                        <AlertDescription className="text-[10px]">{logError}</AlertDescription>
                      </Alert>
                    )}
                    <div className="flex space-x-2">
                      <input
                        type="number"
                        placeholder="e.g. 78 (BPM)"
                        value={heartRateValue}
                        onChange={(e) => setHeartRateValue(e.target.value)}
                        className="flex-1 rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-xs px-3 py-1.5 focus:border-emerald-500 focus:outline-none"
                      />
                      <Button type="submit" variant="success" size="sm" disabled={logVitalsMutation.isPending}>
                        {logVitalsMutation.isPending ? "Logging..." : "Log Heart Rate"}
                      </Button>
                    </div>
                  </form>
                </CardContent>
              </Card>

              {/* Follow-up scheduler */}
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">Post-Discharge Schedule</CardTitle>
                  <CardDescription className="text-[10px]">
                    Upcoming clinic follow-ups for this patient.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex items-start space-x-3 p-2 bg-slate-50 dark:bg-slate-950/40 rounded border border-slate-100 dark:border-slate-800/40 text-xs">
                    <Calendar className="mt-0.5 h-4 w-4 text-emerald-500 shrink-0" />
                    <div>
                      <p className="font-bold">Cardiology Review Clinic</p>
                      <p className="text-[10px] text-slate-500">Scheduled: 3 days from now</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

          </div>
        </TabsContent>

        {/* Workspace Content 2: Explainability & SHAP */}
        <TabsContent value="risk" className="mt-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* Risk evolution timeline */}
            <div className="lg:col-span-2 space-y-6">
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">Risk Evolution Curve</CardTitle>
                  <CardDescription className="text-[10px]">
                    Historical prediction SNN trajectory mapped to clinical events.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    {riskHistory.length === 0 ? (
                      <div className="h-full flex items-center justify-center text-xs text-slate-500">
                        No prediction logs available. Log vitals to generate trajectory.
                      </div>
                    ) : (
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={riskHistory}>
                          <defs>
                            <linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#f43f5e" stopOpacity={0.2} />
                              <stop offset="95%" stopColor="#f43f5e" stopOpacity={0} />
                            </linearGradient>
                          </defs>
                          <XAxis
                            dataKey="timestamp"
                            tickFormatter={(t) => new Date(t).toLocaleDateString([], { month: "short", day: "numeric" })}
                            tick={{ fontSize: 10 }}
                            stroke="#475569"
                          />
                          <YAxis tick={{ fontSize: 10 }} stroke="#475569" domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
                          <Tooltip
                            contentStyle={{
                              background: "#020617",
                              border: "1px solid #1e293b",
                              borderRadius: "8px",
                              fontSize: "11px",
                            }}
                          />
                          <ReferenceLine y={0.8} stroke="#f43f5e" strokeDasharray="3 3" label={{ value: "Critical Alert Threshold", fill: "#f43f5e", fontSize: 9, position: "top" }} />
                          <Area type="monotone" dataKey="risk_score" stroke="#f43f5e" strokeWidth={2} fillOpacity={1} fill="url(#colorRisk)" name="Readmission Risk" />
                        </AreaChart>
                      </ResponsiveContainer>
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* SHAP Chart */}
            <div className="space-y-6">
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">SHAP Feature Attributions</CardTitle>
                  <CardDescription className="text-[10px]">
                    Indicates which physiological parameters pushed risk up (+) or down (-).
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={shapChartData} layout="vertical">
                        <XAxis type="number" tick={{ fontSize: 9 }} stroke="#475569" />
                        <YAxis dataKey="name" type="category" tick={{ fontSize: 9 }} width={90} stroke="#475569" />
                        <Tooltip
                          contentStyle={{
                            background: "#020617",
                            border: "1px solid #1e293b",
                            borderRadius: "8px",
                            fontSize: "10px",
                          }}
                        />
                        <ReferenceLine x={0} stroke="#475569" />
                        <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                          {shapChartData.map((entry: any, index: number) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="text-[10px] text-slate-500 mt-2">
                    <span className="font-semibold text-rose-500">Red:</span> Risk drivers. &nbsp;
                    <span className="font-semibold text-emerald-500">Green:</span> Stabilizing factors.
                  </div>
                </CardContent>
              </Card>
            </div>

          </div>
        </TabsContent>

        {/* Workspace Content 3: Decision Support & Simulation */}
        <TabsContent value="decision" className="mt-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* Recommendations workflow */}
            <div className="lg:col-span-2 space-y-6">
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold">Prioritized Recommendations Feed</CardTitle>
                  <CardDescription className="text-[10px]">
                    Explainable suggestions generated dynamically. Click actions to audit review.
                  </CardDescription>
                </CardHeader>
                <CardContent className="p-0">
                  {recommendations.length === 0 ? (
                    <div className="p-8 text-center text-xs text-slate-500">
                      No active recommendations pending review.
                    </div>
                  ) : (
                    <Table>
                      <TableHeader>
                        <TableRow className="border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/20">
                          <TableHead className="text-xs">Priority</TableHead>
                          <TableHead className="text-xs">Rationale</TableHead>
                          <TableHead className="text-xs">Actions</TableHead>
                          <TableHead className="text-xs">Review</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {recommendations.map((rec: any) => (
                          <TableRow key={rec.id} className="border-slate-100 dark:border-slate-800 text-xs">
                            <TableCell>
                              <Badge variant={rec.priority.toLowerCase() as any}>
                                {rec.priority}
                              </Badge>
                            </TableCell>
                            <TableCell className="max-w-xs truncate" title={rec.clinical_rationale}>
                              {rec.clinical_rationale}
                            </TableCell>
                            <TableCell>
                              <div className="space-y-1">
                                {rec.suggested_actions.map((act: any) => (
                                  <div key={act.action_id} className="flex items-center space-x-1.5">
                                    <span className="h-1.5 w-1.5 rounded-full bg-slate-400" />
                                    <span className="text-[10px]">{act.description}</span>
                                  </div>
                                ))}
                              </div>
                            </TableCell>
                            <TableCell>
                              <Button
                                size="sm"
                                variant="outline"
                                className="h-8 text-[10px] py-1 px-2.5"
                                onClick={() => {
                                  setSelectedRecommendation(rec);
                                  setReviewStatus(rec.status === "pending" ? "approved" : rec.status as any);
                                }}
                              >
                                Review
                              </Button>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Simulation Sandbox */}
            <div className="space-y-6">
              <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
                <CardHeader>
                  <CardTitle className="text-sm font-bold flex items-center">
                    <Sliders className="h-4 w-4 text-emerald-500 mr-2" />
                    Intervention Simulator
                  </CardTitle>
                  <CardDescription className="text-[10px]">
                    Simulate how adjusting physiology affects predicted readmission score.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  
                  {/* Heart rate simulator slider */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] font-semibold text-slate-500">
                      <span>Simulate Heart Rate Shift</span>
                      <span className="text-slate-800 dark:text-slate-200">{simHeartRate > 0 ? `+${simHeartRate}` : simHeartRate} BPM</span>
                    </div>
                    <input
                      type="range"
                      min="-30"
                      max="30"
                      step="1"
                      value={simHeartRate}
                      onChange={(e) => setSimHeartRate(parseInt(e.target.value))}
                      className="w-full h-1.5 bg-slate-100 rounded-lg appearance-none cursor-pointer accent-emerald-500 dark:bg-slate-800"
                    />
                  </div>

                  {/* SpO2 simulator slider */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] font-semibold text-slate-500">
                      <span>Simulate Oxygen Saturation Shift</span>
                      <span className="text-slate-800 dark:text-slate-200">+{simSpO2}%</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="10"
                      step="1"
                      value={simSpO2}
                      onChange={(e) => setSimSpO2(parseInt(e.target.value))}
                      className="w-full h-1.5 bg-slate-100 rounded-lg appearance-none cursor-pointer accent-emerald-500 dark:bg-slate-800"
                    />
                  </div>

                  {/* Adherence simulator */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] font-semibold text-slate-500">
                      <span>Medication Adherence Compliance</span>
                      <span className="text-slate-800 dark:text-slate-200">{simAdherence === 1 ? "HIGH COMPLIANCE" : "LOW"}</span>
                    </div>
                    <select
                      value={simAdherence}
                      onChange={(e) => setSimAdherence(parseInt(e.target.value))}
                      className="w-full rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-xs px-2.5 py-1.5 focus:border-emerald-500 focus:outline-none"
                    >
                      <option value={1}>High Compliance</option>
                      <option value={0}>Non-Adherent</option>
                    </select>
                  </div>

                  <Button
                    onClick={handleSimulate}
                    variant="success"
                    className="w-full text-[11px]"
                    disabled={simulating}
                  >
                    {simulating ? "Simulating trajectory..." : "Run Sandbox Simulation"}
                  </Button>

                  {/* Simulation outcome metrics display */}
                  {simulationResponse && (
                    <motion.div
                      initial={{ opacity: 0, scale: 0.95 }}
                      animate={{ opacity: 1, scale: 1 }}
                      className="p-3 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg space-y-2 text-[10px]"
                    >
                      <h4 className="font-bold text-slate-800 dark:text-slate-200 flex items-center">
                        <Sparkles className="h-3.5 w-3.5 text-emerald-500 mr-1.5 animate-spin" />
                        Outcome Projections
                      </h4>
                      <div className="grid grid-cols-2 gap-2 text-slate-500 font-semibold">
                        <div>Baseline SNN:</div>
                        <div className="text-right text-slate-800 dark:text-slate-200">
                          {(simulationResponse.baseline_risk * 100).toFixed(0)}%
                        </div>
                        <div>Simulated SNN:</div>
                        <div className="text-right text-emerald-500 font-extrabold">
                          {(simulationResponse.simulated_risk * 100).toFixed(0)}%
                        </div>
                        <div className="border-t border-slate-200 dark:border-slate-800 pt-1">Risk Reduction:</div>
                        <div className="border-t border-slate-200 dark:border-slate-800 pt-1 text-right text-emerald-500 font-extrabold">
                          {(simulationResponse.risk_reduction * 100).toFixed(0)}%
                        </div>
                      </div>
                    </motion.div>
                  )}
                </CardContent>
              </Card>
            </div>

          </div>
        </TabsContent>

        {/* Workspace Content 4: Interactive Chronological Timeline */}
        <TabsContent value="timeline" className="mt-4">
          <Card className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <CardHeader className="pb-3 border-b border-slate-100 dark:border-slate-800">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
                <div>
                  <CardTitle className="text-sm font-bold">Chronological Clinical Events</CardTitle>
                  <CardDescription className="text-[10px]">
                    Zoom, search, and filter unified post-discharge milestones.
                  </CardDescription>
                </div>
                
                {/* Timeline filter panel */}
                <div className="flex flex-wrap items-center gap-2">
                  {/* Category Filter */}
                  <select
                    value={timelineCategory}
                    onChange={(e) => setTimelineCategory(e.target.value)}
                    className="rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-[10px] px-2 py-1 focus:outline-none"
                  >
                    <option value="ALL">All Categories</option>
                    <option value="VITALS">Vitals</option>
                    <option value="LABORATORY">Labs</option>
                    <option value="MEDICATION">Medication</option>
                    <option value="APPOINTMENT">Appointments</option>
                    <option value="NOTIFICATION">Notifications</option>
                  </select>

                  {/* Severity Filter */}
                  <select
                    value={timelineSeverity}
                    onChange={(e) => setTimelineSeverity(e.target.value)}
                    className="rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-[10px] px-2 py-1 focus:outline-none"
                  >
                    <option value="ALL">All Severities</option>
                    <option value="LOW">Low</option>
                    <option value="MEDIUM">Medium</option>
                    <option value="HIGH">High</option>
                    <option value="CRITICAL">Critical</option>
                  </select>

                  {/* Search Bar */}
                  <div className="relative">
                    <Search className="absolute left-2 top-2 h-3.5 w-3.5 text-slate-400" />
                    <input
                      type="text"
                      placeholder="Filter timeline..."
                      value={timelineSearch}
                      onChange={(e) => setTimelineSearch(e.target.value)}
                      className="rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-[10px] pl-7 pr-2.5 py-1 focus:outline-none w-32"
                    />
                  </div>

                  {/* Zoom controls */}
                  <div className="flex items-center space-x-1 border border-slate-200 dark:border-slate-800 rounded-lg p-0.5">
                    <button
                      onClick={() => setZoomFactor(Math.max(50, zoomFactor - 25))}
                      className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded"
                      title="Zoom Out"
                    >
                      <ZoomOut className="h-3.5 w-3.5 text-slate-400" />
                    </button>
                    <span className="text-[9px] font-mono w-8 text-center text-slate-400">{zoomFactor}%</span>
                    <button
                      onClick={() => setZoomFactor(Math.min(200, zoomFactor + 25))}
                      className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded"
                      title="Zoom In"
                    >
                      <ZoomIn className="h-3.5 w-3.5 text-slate-400" />
                    </button>
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent className="pt-6">
              {filteredEvents.length === 0 ? (
                <div className="text-center py-8 text-xs text-slate-500">
                  No chronological events match the active filters.
                </div>
              ) : (
                <div className="relative border-l border-slate-200 dark:border-slate-800 ml-4 space-y-6">
                  {filteredEvents.map((ev: any, idx: number) => {
                    const sev = ev.severity.toLowerCase();
                    return (
                      <motion.div
                        key={ev.id}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: idx * 0.05 }}
                        className="relative pl-6"
                        style={{ paddingBottom: `${(zoomFactor / 100) * 12}px` }} // Zoom scaling layout
                      >
                        {/* Timeline Node Icon marker */}
                        <span className={`absolute -left-2.5 top-1 flex h-5 w-5 items-center justify-center rounded-full border bg-white dark:bg-slate-950 ${
                          sev === "critical"
                            ? "border-rose-500 text-rose-500"
                            : sev === "high"
                            ? "border-orange-500 text-orange-500"
                            : sev === "medium"
                            ? "border-amber-500 text-amber-500"
                            : "border-emerald-500 text-emerald-500"
                        }`}>
                          <Clock className="h-3 w-3" />
                        </span>

                        {/* Event Details Card */}
                        <div className="p-3 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg max-w-2xl text-xs space-y-1">
                          <div className="flex items-center justify-between">
                            <span className="font-bold text-slate-700 dark:text-slate-300">
                              {ev.event_type.replace(/_/g, " ").toUpperCase()}
                            </span>
                            <span className="text-[10px] text-slate-400 font-mono">
                              {new Date(ev.recorded_at).toLocaleString()}
                            </span>
                          </div>
                          <p className="text-slate-600 dark:text-slate-400 leading-normal">{ev.description}</p>
                          <div className="flex items-center justify-between pt-1 border-t border-slate-200 dark:border-slate-800/80 mt-2 text-[9px] text-slate-500">
                            <span>Severity: <strong className="uppercase">{ev.severity}</strong></span>
                            <span>ID: <code className="font-mono text-[8px]">{ev.id.slice(0,8)}</code></span>
                          </div>
                        </div>
                      </motion.div>
                    );
                  })}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Clinician Recommendation Review Overlay Dialog */}
      <Dialog open={!!selectedRecommendation} onOpenChange={() => setSelectedRecommendation(null)}>
        <DialogContent onClose={() => setSelectedRecommendation(null)}>
          <DialogHeader>
            <DialogTitle>Clinician Recommendation Review</DialogTitle>
            <DialogDescription className="text-xs">
              Confirm or adjust SNN model-driven clinical suggestions. Your review action triggers clinical audits.
            </DialogDescription>
          </DialogHeader>

          {selectedRecommendation && (
            <div className="space-y-4 text-xs">
              <div className="bg-slate-50 dark:bg-slate-900 p-3 rounded-lg border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="font-semibold">Suggested Actions:</div>
                <ul className="list-disc list-inside space-y-1 text-slate-400">
                  {selectedRecommendation.suggested_actions.map((act: any) => (
                    <li key={act.action_id}>{act.description}</li>
                  ))}
                </ul>
              </div>

              <div className="space-y-2">
                <label className="font-bold">Review Status</label>
                <div className="flex space-x-2">
                  <Button
                    type="button"
                    size="sm"
                    variant={reviewStatus === "approved" ? "success" : "outline"}
                    onClick={() => setReviewStatus("approved")}
                    className="h-8"
                  >
                    <CheckCircle className="h-4.5 w-4.5 mr-1" />
                    Approve
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant={reviewStatus === "rejected" ? "destructive" : "outline"}
                    onClick={() => setReviewStatus("rejected")}
                    className="h-8"
                  >
                    <XCircle className="h-4.5 w-4.5 mr-1" />
                    Reject
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant={reviewStatus === "implemented" ? "secondary" : "outline"}
                    onClick={() => setReviewStatus("implemented")}
                    className="h-8"
                  >
                    Mark Implemented
                  </Button>
                </div>
              </div>

              <div className="space-y-2">
                <label className="font-bold">Clinical Audit Notes</label>
                <textarea
                  placeholder="Record rationales or modified instructions for this care pathway..."
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  className="w-full rounded-lg border border-slate-200 bg-slate-50 dark:bg-slate-950 dark:border-slate-800 text-xs px-3 py-2 focus:border-emerald-500 focus:outline-none h-20"
                />
              </div>
            </div>
          )}

          <DialogFooter>
            <Button size="sm" variant="outline" onClick={() => setSelectedRecommendation(null)}>
              Cancel
            </Button>
            <Button
              size="sm"
              variant="success"
              onClick={handleReviewSubmit}
              disabled={reviewRecommendationMutation.isPending}
            >
              {reviewRecommendationMutation.isPending ? "Submitting review..." : "Save Audit Log"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
