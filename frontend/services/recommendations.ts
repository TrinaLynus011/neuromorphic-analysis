import { apiClient } from "./api-client";
import {
  RecommendationResponse,
  RecommendationReviewRequest,
  RecommendationSimulationRequest,
  RecommendationSimulationResponse,
  RecommendationHistoryResponse,
} from "../types";

export const recommendationsService = {
  async generateRecommendation(patientId: string): Promise<RecommendationResponse> {
    return apiClient.post<RecommendationResponse>(
      `/recommendations/generate?patient_id=${patientId}`
    );
  },

  async getPatientRecommendations(patientId: string): Promise<RecommendationResponse[]> {
    return apiClient.get<RecommendationResponse[]>(
      `/recommendations/patient/${patientId}`
    );
  },

  async getPatientRecommendationsHistory(patientId: string): Promise<RecommendationResponse[]> {
    return apiClient.get<RecommendationResponse[]>(
      `/recommendations/history/${patientId}`
    );
  },

  async reviewRecommendation(
    data: RecommendationReviewRequest
  ): Promise<RecommendationResponse> {
    return apiClient.post<RecommendationResponse>("/recommendations/review", data);
  },

  async simulateRecommendationOutcome(
    data: RecommendationSimulationRequest
  ): Promise<RecommendationSimulationResponse> {
    return apiClient.post<RecommendationSimulationResponse>(
      "/recommendations/simulate",
      data
    );
  },

  async getPatientOutcomes(patientId: string): Promise<RecommendationHistoryResponse[]> {
    return apiClient.get<RecommendationHistoryResponse[]>(
      `/recommendations/outcomes/${patientId}`
    );
  },

  async getRecommendationVersions(id: string): Promise<Record<string, string>> {
    return apiClient.get<Record<string, string>>(`/recommendations/version/${id}`);
  },
};
