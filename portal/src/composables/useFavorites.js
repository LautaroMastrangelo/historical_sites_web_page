import { ref } from 'vue';
import { useApiRoutes } from '@/composables/useApiRoutes';
import { isLoggedIn, getToken } from '@/services/auth';
import api from '@/api/axios';

const favoritesList = ref([]);
const favoritesSet = ref(new Set());
const loading = ref(false);
const error = ref(null);

export function useFavorites() {
  const { loadRoutes, getRoute, getRoutePattern } = useApiRoutes();

  async function loadFavorites({ page = 1, per_page = 100 } = {}) {
    if (!isLoggedIn()) {
      favoritesList.value = [];
      favoritesSet.value = new Set();
      return [];
    }

    try {
      loading.value = true;

      await loadRoutes();
      const url = getRoute('favorites', 'list');

      const response = await api.get(url);
      const data = response.data;
      const raw = data.favorites || [];
      favoritesList.value = raw.map(site => {
        let imgs = site.images || [];
        imgs = imgs.map(it => (typeof it === 'string'
          ? { url: it, title: null }
          : it || { url: null, title: null }
        ));

        const cover = site?.cover?.url ?? null;

        return {
          ...site,
          images: imgs,
          imagenes: imgs,
          cover_image_url: cover,
          icon: cover || '🏛️',
        };
      });
      favoritesSet.value = new Set(raw.map(fav => fav.id));

      return raw;

    } catch (e) {
      console.error('loadFavorites error:', e);
      favoritesList.value = [];
      favoritesSet.value = new Set();
      error.value = e.message;
      return [];
    } finally {
      loading.value = false;
    }
  }

  async function addFavorite(siteId) {
    await loadRoutes();
    const url = getRoutePattern('favorites', 'add', { site_id: siteId });

    await api.put(url);

    favoritesSet.value.add(siteId);
    await loadFavorites();
  }

  async function removeFavorite(siteId) {
    await loadRoutes();
    const url = getRoutePattern('favorites', 'remove', { site_id: siteId });

    await api.delete(url);

    favoritesSet.value.delete(siteId);
    await loadFavorites();
  }
  function is_favorite(siteId) {
    return favoritesSet.value.has(siteId);
  }


  return {
    favoritesList,
    favoritesSet,
    loading,
    error,
    loadFavorites,
    addFavorite,
    removeFavorite,
    is_favorite
  };
}