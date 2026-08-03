import { apiClient } from "./api-client";
import {
  PredictRequest,
  BatchPredictRequest,
  TrainRequest,
  RegisteredModel,
  PredictionHistoryItem,
  RiskTrendResponse,
  RiskTimelineResponse,
} from "../types";

export const intelligenceService = {
  async predictReadmission(data: PredictRequest): Promise<Record<string, any>> {
    return apiClient.post<Record<string, any>>("/clinical-intelligence/predict", data);
  },

  async predictBatch(data: BatchPredictRequest): Promise<Record<string, any>[]> {
    return apiClient.post<Record<string, any>[]>(
      "/clinical-intelligence/predict/batch",
      data
    );
  },

  async trainModel(data: TrainRequest): Promise<Record<string, any>> {
    return apiClient.post<Record<string, any>>("/clinical-intelligence/train", data);
  },

  async listModels(): Promise<RegisteredModel[]> {
    return apiClient.get<RegisteredModel[]>("/clinical-intelligence/models");
  },

  async getModelDetails(id: string): Promise<RegisteredModel> {
    return apiClient.get<RegisteredModel>(`/clinical-intelligence/models/${id}`);
  },

  async getPatientHistory(patientId: string): Promise<PredictionHistoryItem[]> {
    return apiClient.get<PredictionHistoryItem[]>(
      `/clinical-intelligence/history/${patientId}`
    );
  },

  async getPatientRiskEvolution(patientId: string): Promise<RiskTrendResponse> {
    return apiClient.get<RiskTrendResponse>(
      `/clinical-intelligence/risk/${patientId}`
    );
  },

  async getPatientTimeline(patientId: string): Promise<RiskTimelineResponse> {
    return apiClient.get<RiskTimelineResponse>(
      `/clinical-intelligence/risk/timeline/${patientId}`
    );
  },
};
