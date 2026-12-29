
export const env = Object.freeze({
  appName:
    import.meta.env.VITE_APP_NAME ||
    "CareerTrack AI",

  apiBaseUrl: (
    import.meta.env.VITE_API_BASE_URL ||
    "http://127.0.0.1:8000/api"
  ).replace(/\/+$/, ""),

  isDevelopment: import.meta.env.DEV,

  isProduction: import.meta.env.PROD,
});
