import { apiClient } from "./api-client";
import { NotificationDispatchSchema } from "../types";

export const notificationsService = {
  async dispatchNotification(
    patientId: string,
    data: NotificationDispatchSchema
  ): Promise<Record<string, any>> {
    return apiClient.post<Record<string, any>>(
      `/notifications/dispatch/${patientId}`,
      data
    );
  },

  async getNotificationHistory(patientId: string): Promise<Record<string, any>[]> {
    return apiClient.get<Record<string, any>[]>(
      `/notifications/history/${patientId}`
    );
  },
};
