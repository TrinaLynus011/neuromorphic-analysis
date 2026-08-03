import { apiClient } from "./api-client";
import { PatientResponse, PatientCreate } from "../types";

export const patientsService = {
  async listPatients(limit = 50, offset = 0): Promise<PatientResponse[]> {
    return apiClient.get<PatientResponse[]>(`/patients/?limit=${limit}&offset=${offset}`);
  },

  async getPatient(id: string): Promise<PatientResponse> {
    return apiClient.get<PatientResponse>(`/patients/${id}`);
  },

  async createPatient(data: PatientCreate): Promise<PatientResponse> {
    return apiClient.post<PatientResponse>("/patients/", data);
  },
};
