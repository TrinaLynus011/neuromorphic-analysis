// TypeScript interfaces for NeuCareFlow frontend matching backend DTO schemas

// --- Auth Types ---
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserRegister {
  email: string;
  password?: string;
  name: string;
}

export interface UserProfile {
  id: string;
  email: string;
  name: string;
  is_active: boolean;
  roles: Array<{
    id: string;
    name: string;
    permissions: Array<{
      id: string;
      name: string;
    }>;
  }>;
}

// --- Clinical Types ---
export interface PatientResponse {
  id: string;
  patient_id: string; // clinical code e.g. PT-90412
  name: string;
  age: number;
  gender: string;
  date_of_birth: string;
  primary_physician_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface PatientCreate {
  patient_id: string;
  name: string;
  age: number;
  gender: string;
  date_of_birth: string;
  primary_physician_id?: string;
  encrypted_ssn?: string;
}

export interface AdmissionResponse {
  id: string;
  patient_id: string;
  hospital_id: string;
  department_id: string;
  care_team_id: string | null;
  admit_date: string;
  reason: string;
  status: string;
}

export interface DischargeResponse {
  id: string;
  admission_id: string;
  discharge_date: string;
  diagnosis_at_discharge: string;
  status: string;
}

// --- Vitals & Labs ---
export interface HeartRateSchema {
  value: number;
  recorded_at: string;
}

export interface LabResultSchema {
  lab_test_id: string;
  value_numerical: number;
  recorded_at: string;
}

export interface MedicationOrderSchema {
  drug_id: string;
  dosage: string;
  frequency: string;
}

export interface AppointmentSchema {
  physician_id: string;
  appointment_date: string;
  reason: string;
}

export interface AlertEventSchema {
  event_type: string;
  severity: string;
  description: string;
}

export interface NotificationDispatchSchema {
  message: string;
  channel: string; // dashboard, email, sms
}

// --- Timeline Types ---
export interface TimelineEventResponse {
  id: string;
  patient_id: string;
  event_type_id: string;
  severity_id: string;
  source_id: string;
  payload: Record<string, any>;
  created_at: string;
  updated_at: string;
}

// --- Intelligence (Inference & Training) Types ---
export interface PredictRequest {
  patient_id: string;
  model_id?: string;
}

export interface BatchPredictRequest {
  patient_ids: string[];
  model_id?: string;
}

export interface TrainRequest {
  experiment_name: string;
  architecture_type: string; // logistic_regression, random_forest, xgboost, gradient_boosting
  hyperparameters?: Record<string, any>;
  version?: string;
}

export interface PredictionHistoryItem {
  prediction_id: string;
  risk_score: number;
  classification: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  generated_at: string;
  feature_snapshot: Record<string, any>;
}

export interface RiskTrendResponse {
  patient_id: string;
  current_risk: number;
  previous_risk: number | null;
  slope_coefficient: number;
  classification: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  transition_alerts: string[];
  features_contribution: Record<string, number>;
}

export interface RiskTimelineResponse {
  patient_id: string;
  events: Array<{
    id: string;
    event_type: string;
    description: string;
    recorded_at: string;
    severity: string;
  }>;
  risk_history: Array<{
    timestamp: string;
    risk_score: number;
    classification: string;
  }>;
}

export interface RegisteredModel {
  id: string;
  name: string;
  version: string;
  architecture_type: string;
  parameters: Record<string, any>;
  is_active: boolean;
  created_at: string | null;
}

// --- Decision Support / Recommendation Types ---
export interface RecommendationAction {
  action_id: string;
  description: string;
  category: string;
  priority: string;
  is_completed: boolean;
  completed_at?: string | null;
}

export interface RecommendationResponse {
  id: string;
  patient_id: string;
  prediction_id: string;
  rule_id: string;
  priority: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  status: "pending" | "approved" | "rejected" | "implemented" | "modified";
  clinical_rationale: string;
  suggested_actions: RecommendationAction[];
  clinician_id?: string | null;
  reviewed_at?: string | null;
  created_at: string;
}

export interface RecommendationReviewRequest {
  recommendation_id: string;
  status: "approved" | "rejected" | "implemented" | "modified";
  clinical_notes: string;
  modified_actions?: Array<{
    action_id: string;
    description: string;
    category: string;
    priority: string;
    is_completed: boolean;
  }>;
}

export interface RecommendationSimulationRequest {
  patient_id: string;
  simulated_improvements: Record<string, number>; // e.g. {"heart_rate": -5.0, "oxygen_saturation": 2.0}
}

export interface RecommendationSimulationResponse {
  patient_id: string;
  baseline_risk: number;
  simulated_risk: number;
  risk_reduction: number;
  recommendations_count: number;
  outcomes: Record<string, any>;
}

export interface RecommendationHistoryResponse {
  recommendation_id: string;
  patient_id: string;
  recommendation_version: string;
  prediction_version: string;
  explanation_version: string;
  rule_version: string;
  review_status: string;
  clinical_notes: string | null;
  completed_actions_count: number;
  total_actions_count: number;
  recorded_at: string;
}

// --- Research Types ---
export interface DatasetGenerateRequest {
  num_patients: number;
  disease_prevalence: number;
  vital_anomaly_rate: number;
  version_str: string;
}

export interface ExperimentRunRequest {
  experiment_name: string;
  description: string;
  num_patients: number;
  random_seed: number;
}

export interface BenchmarkRequest {
  experiment_id: string;
  test_size: number;
  random_seed: number;
}

export interface BenchmarkResponse {
  id: string;
  experiment_id: string;
  architecture_type: string;
  metrics: {
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc: number;
    pr_auc: number;
    [key: string]: number;
  };
  efficiency: {
    training_time_seconds: number;
    inference_latency_ms: number;
    memory_footprint_mb: number;
  };
}

export interface ExperimentResponse {
  id: string;
  name: string;
  description: string;
  created_at: string;
}

export interface ReproducibilityResponse {
  run_id: string;
  experiment_id: string;
  dataset_version_id: string;
  model_version_id: string;
  hyperparameters: Record<string, any>;
  random_seed: number;
  metrics: Record<string, any>;
  registered_at: string;
}
