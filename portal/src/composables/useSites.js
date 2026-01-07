import { ref } from 'vue';
import api from '@/api/axios';

const allSites = ref([]);
const loading = ref(false);
const error = ref(null);
let loadPromise = null;

const FAV_KEY = 'portal_favorites';
const favorites = ref(JSON.parse(localStorage.getItem(FAV_KEY) || '[]'));

function persistFavorites() {
  localStorage.setItem(FAV_KEY, JSON.stringify(favorites.value));
}

function isFavoriteSite(siteId) {
  if (!siteId) return false;
  return favorites.value.some(id => String(id) === String(siteId));
}

async function toggleFavorite(siteId) {
  if (!siteId) return { isFavorite: false };
  const idx = favorites.value.findIndex(id => String(id) === String(siteId));
  let newState;
  if (idx === -1) {
    favorites.value.push(siteId);
    newState = true;
  } else {
    favorites.value.splice(idx, 1);
    newState = false;
  }
  persistFavorites();

  try {
    await api({
      method: newState ? 'post' : 'delete',
      url: `/sites/${siteId}/favorite`,
    });
  } catch (e) {
    console.warn('toggleFavorite sync failed', e);
  }

  return { isFavorite: newState };
}

export function useSites() {

  async function fetchSites() {
    if (allSites.value.length > 0) {
      return allSites.value;
    }

    if (loadPromise) {
      return loadPromise;
    }
    loading.value = true;
    error.value = null;

    try {
      loadPromise = listSites();
      allSites.value = await loadPromise;
      return allSites.value;
    } catch (e) {
      error.value = e.message;
      return [];
    } finally {
      loading.value = false;
      loadPromise = null;
    }
  }

  async function fetchSiteById(id) {
    try {
      if (allSites.value && allSites.value.length > 0) {
        const cached = allSites.value.find(s => String(s.id) === String(id));
        if (cached) {
          return cached;
        }
      }

      const { useApiRoutes } = await import('./useApiRoutes.js');
      const { loadRoutes, getRoutePattern } = useApiRoutes();
      await loadRoutes();
      const url = getRoutePattern('sites', 'detail', { id });

      const response = await api.get(url);
      const data = response.data;
      const siteObj = data.site || data;

      const imgsRaw = siteObj.images || siteObj.total_images_urls || siteObj.imagenes || [];
      const imgs = (imgsRaw || []).map(it => {
        if (!it) return { url: null, title: null };
        if (typeof it === 'string') return { url: it, title: null };
        return { url: it.url || null, title: it.title || null, id: it.id ?? null };
      });

      const cover = siteObj?.cover?.url ?? siteObj?.cover_image_url ?? null;

      return {
        ...siteObj,
        images: imgs,
        imagenes: imgs,
        cover_image_url: cover,
        icon: cover || '🏛️',
      };
    } catch (e) {
      throw e;
    }
  }

  async function registerVisit(siteId) {
    try {
      const { useApiRoutes } = await import('./useApiRoutes.js');
      const { loadRoutes, getRoutePattern } = useApiRoutes();

      await loadRoutes();
      const url = getRoutePattern('sites', 'visit', { id: siteId });

      const res = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      });

      if (!res.ok) {
        throw new Error(`Error registrando visita: ${res.status}`);
      }

      const site = allSites.value.find(s => s.id == siteId);
      if (site) {
        site.visits = (site.visits || 0) + 1;
      }

      return true;

    } catch (e) {
      console.error('Error al registrar visita:', e);
      return false;
    }
  }

  return {
    allSites,
    loading,
    error,
    fetchSites,
    fetchSiteById,
    registerVisit,       
    favorites,
    isFavorite: isFavoriteSite,
    toggleFavorite,
  };
}

async function listSites() {
  
  const { useApiRoutes } = await import('./useApiRoutes.js');
  const { loadRoutes, getRoute } = useApiRoutes();

  try {
    await loadRoutes();
    const url = getRoute('sites', 'list');
    
    const response = await api.get(url);
    const data = response.data;
    const rawSites = Array.isArray(data) ? data : data.sites || data.items || data.data || [];

    const sites = rawSites.map(site => {
      let imgs = site.total_images_urls || site.imagenes || site.images || [];
      imgs = imgs.map(it => (typeof it === 'string' ? { url: it, title: null } : it || { url: null, title: null }));

      const cover = site?.cover?.url ?? site?.cover_image_url ?? null;

      return {
        id: site.id,
        name: site.name,
        city: site.city,
        province: site.province,
        rating: site.rating || 0,
        icon: cover || '🏛️',
        cover_image_url: cover,
        brief_description: site.brief_description,
        full_description: site.full_description,
        lat: site.lat,
        lon: site.lon,
        category: site.category,
        state_of_conservation: site.state_of_conservation,
        year_of_inauguration: site.year_of_inauguration,
        imagenes: imgs,
        images: imgs,
        total_images: site.total_images || imgs.length,
        tags: site.tags || [],
        visits: site.visits || 0,
        inserted_at: site.inserted_at,
      };
    });
    
    return sites;
    
  } catch (error) {
    console.error('❌ Error in listSites:', error);
    throw error;
  }
}