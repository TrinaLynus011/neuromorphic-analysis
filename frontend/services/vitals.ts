import { apiClient } from "./api-client";
import { HeartRateSchema } from "../types";

export const vitalsService = {
  async logHeartRate(
    patientId: string,
    data: HeartRateSchema
  ): Promise<HeartRateSchema> {
    return apiClient.post<HeartRateSchema>(`/vitals/heart-rate/${patientId}`, data);
  },

  async getHeartRateHistory(
    patientId: string,
    hours = 24
  ): Promise<HeartRateSchema[]> {
    return apiClient.get<HeartRateSchema[]>(
      `/vitals/heart-rate/${patientId}?hours=${hours}`
    );
  },
};
