import axios from "axios";
import router from "@/router";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  withCredentials: true,
});

api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('access_token');
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  error => Promise.reject(error)
);

function isMaintenanceResponse(res) {
  if (!res) return false;

  const data = res.data || {};
  const status = res.status;

  if (status !== 503) return false;

  const isPortalMaintenance = (
    data.error === "maintenance" &&
    data.error_code === "MAINTENANCE" &&
    data.maintenance === true
  );

  return isPortalMaintenance;
}

let hasRedirected = false;

api.interceptors.response.use(
  response => {
    console.log("✅ Response OK:", response.config.url);
    return response;
  },

  error => {
    console.log("❌ Response Error:", error.response?.status, error.config?.url);
    
    const res = error.response;

    if (isMaintenanceResponse(res)) {
      console.log("🔧 MAINTENANCE DETECTED:", res.data);
      
      if (hasRedirected) {
        console.log("Already redirected, skipping");
        return Promise.reject(error);
      }
      
      if (router.currentRoute.value.name === "maintenance") {
        console.log("Already on maintenance page");
        return Promise.reject(error);
      }

      console.log("Redirecting to maintenance page...");
      hasRedirected = true;

      try {
        sessionStorage.setItem(
          "maintenancePayload",
          JSON.stringify(res?.data || {})
        );
        console.log("Payload stored in sessionStorage");
      } catch (e) {
        console.error("Failed to store maintenance payload:", e);
      }

      router.push({ name: "maintenance" }).catch(err => {
        console.error("Router push failed:", err);
        window.location.href = "/maintenance";
      });
      
      return new Promise(() => {});
    }

    if (res?.status === 401) {
      console.warn("🔒 Unauthorized - Token inválido o expirado");
    }

    return Promise.reject(error);
  }
);

export default api;