import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from "axios";
import { env } from "../config/env";
import { generateUUID } from "../utils";
import { ApiResponse } from "../types/api";
import { tokenStorage } from "../auth/tokenStorage";

export const apiClient: AxiosInstance = axios.create({
  baseURL: env.apiUrl,
  timeout: env.defaultTimeoutMs,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

// Request Interceptor (Attach Correlation ID, Request ID & Auth Token)
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const requestId = generateUUID();
    const correlationId = generateUUID();

    config.headers.set("x-request-id", requestId);
    config.headers.set("x-correlation-id", correlationId);

    const token = tokenStorage.getToken();
    if (token) {
      config.headers.set("Authorization", `Bearer ${token}`);
    }

    return config;
  },
  (error: AxiosError) => Promise.reject(error)
);

// Response Interceptor (Handle error envelopes gracefully)
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiResponse<null>>) => {
    if (error.response?.data?.errors) {
      const errMsgs = error.response.data.errors.join(", ");
      return Promise.reject(new Error(errMsgs));
    }
    return Promise.reject(error);
  }
);
