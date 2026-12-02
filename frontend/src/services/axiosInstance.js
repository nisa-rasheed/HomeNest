
import axios from "axios";
import { customerAuth, adminAuth } from "./authStorage";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Create separate Axios clients for Customer and Admin
const createAuthenticatedClient = (auth) => {
  const client = axios.create({
    baseURL: API_BASE_URL,
  });

  // Separate client for token refresh
  const refreshClient = axios.create({
    baseURL: API_BASE_URL,
  });

  // Attach the correct user's access token
  client.interceptors.request.use(
    (config) => {
      if (!config.skipAuth) {
        const token = auth.getAccessToken();

        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
      }

      return config;
    },
    (error) => Promise.reject(error)
  );

  // Automatically refresh expired access token
  client.interceptors.response.use(
    (response) => response,

    async (error) => {
      const originalRequest = error.config;
      const status = error.response?.status;
      const errorCode = error.response?.data?.code;

      const isTokenExpired =
        (status === 401 || status === 400) &&
        errorCode === "token_not_valid";

      if (
        isTokenExpired &&
        originalRequest &&
        !originalRequest._retry &&
        !originalRequest.skipAuth
      ) {
        originalRequest._retry = true;

        const refreshToken = auth.getRefreshToken();

        if (!refreshToken) {
          auth.clear();
          return Promise.reject(error);
        }

        try {
          const response = await refreshClient.post(
            "/token/refresh/",
            { refresh: refreshToken }
          );

          const newAccessToken = response.data.access;
          const newRefreshToken =
            response.data.refresh || refreshToken;

          auth.setTokens(newAccessToken, newRefreshToken);

          originalRequest.headers =
            originalRequest.headers || {};

          originalRequest.headers.Authorization =
            `Bearer ${newAccessToken}`;

          return client(originalRequest);
        } catch (refreshError) {
          auth.clear();
          return Promise.reject(refreshError);
        }
      }

      return Promise.reject(error);
    }
  );

  return client;
};

// Customer Axios instance (default)
const axiosInstance = createAuthenticatedClient(customerAuth);

// Admin Axios instance (separate)
export const adminAxiosInstance =
  createAuthenticatedClient(adminAuth);

export default axiosInstance;
