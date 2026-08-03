import { apiClient } from "./api-client";
import {
  DatasetGenerateRequest,
  ExperimentRunRequest,
  BenchmarkRequest,
  BenchmarkResponse,
  ExperimentResponse,
  ReproducibilityResponse,
} from "../types";

export const researchService = {
  async generateDataset(data: DatasetGenerateRequest): Promise<Record<string, any>> {
    return apiClient.post<Record<string, any>>("/research/generate-dataset", data);
  },

  async runExperimentPipeline(data: ExperimentRunRequest): Promise<Record<string, any>> {
    return apiClient.post<Record<string, any>>("/research/run", data);
  },

  async runBenchmark(data: BenchmarkRequest): Promise<BenchmarkResponse[]> {
    return apiClient.post<BenchmarkResponse[]>("/research/benchmark", data);
  },

  async listExperiments(limit = 100, offset = 0): Promise<ExperimentResponse[]> {
    return apiClient.get<ExperimentResponse[]>(
      `/research/experiments?limit=${limit}&offset=${offset}`
    );
  },

  async getBenchmarkResults(experimentId: string): Promise<any[]> {
    return apiClient.get<any[]>(`/research/results?experiment_id=${experimentId}`);
  },

  async getReproducibleMetrics(experimentId: string): Promise<Record<string, any>> {
    return apiClient.get<Record<string, any>>(
      `/research/metrics?experiment_id=${experimentId}`
    );
  },

  async listGeneratedFigures(): Promise<Array<{ name: string; url: string }>> {
    return apiClient.get<Array<{ name: string; url: string }>>("/research/figures");
  },

  async getPaperAssets(): Promise<Record<string, string>> {
    return apiClient.get<Record<string, string>>("/research/paper-assets");
  },

  async getReproducibilityMetadata(runId: string): Promise<ReproducibilityResponse> {
    return apiClient.get<ReproducibilityResponse>(
      `/research/reproducibility/${runId}`
    );
  },
};
