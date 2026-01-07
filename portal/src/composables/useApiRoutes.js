import { ref, readonly } from 'vue';

const apiRoutes = ref({});
const loading = ref(false);
const error = ref(null);
const isLoaded = ref(false);


export function useApiRoutes() {
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

  async function loadRoutes() {
    if (isLoaded.value) {
      return readonly(apiRoutes.value);
    }

    if (loading.value) {
      return new Promise((resolve) => {
        const interval = setInterval(() => {
          if (isLoaded.value) {
            clearInterval(interval);
            resolve(readonly(apiRoutes.value));
          }
        }, 50);
      });
    }

    loading.value = true;
    error.value = null;

    try {
      const response = await fetch(`${baseUrl}/api/routes.json`);
      
      if (!response.ok) {
        throw new Error(`Error ${response.status}: ${response.statusText}`);
      }

      const routes = await response.json();
      apiRoutes.value = routes;
      isLoaded.value = true;
      
      return readonly(apiRoutes.value);
    } catch (e) {
      error.value = e.message;
      console.error('Error cargando rutas de API:', e);
      throw e;
    } finally {
      loading.value = false;
    }
  }

  function getRoute(category, action) {
    const route = apiRoutes.value[category]?.[action];
    if (!route) {
      throw new Error(`Ruta no encontrada: ${category}.${action}`);
    }
    return `${baseUrl}${route}`;
  }

  function getRoutePattern(category, action, params = {}) {
    let url = getRoute(category, action);
    
    Object.entries(params).forEach(([key, value]) => {
      url = url.replace(`{${key}}`, encodeURIComponent(value));
    });

    return url;
  }

  return {
    routes: readonly(apiRoutes),
    loading: readonly(loading),
    error: readonly(error),
    isLoaded: readonly(isLoaded),
    
    loadRoutes,
    getRoute,
    getRoutePattern: getRoutePattern
  };
}