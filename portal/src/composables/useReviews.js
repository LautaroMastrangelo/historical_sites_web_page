import { ref, computed } from 'vue';
import { useApiRoutes } from '@/composables/useApiRoutes';
import { isLoggedIn } from '@/services/auth';
import api from '@/api/axios';

const reviewsDisabled = ref(false);
const disabledMessage = ref('');
const reviewsBySite = ref({}); 

export function useReviews() {
  const currentReview = ref(null);
  const loading = ref(false);
  const error = ref(null);

  const { loadRoutes, getRoutePattern } = useApiRoutes();

  const reviewsList = ref([]);
  async function fetchUserReviews(userId) {
    loading.value = true;

    try {
      await loadRoutes();
      const url = getRoutePattern("reviews", "list_for_user", { user_id: userId });
      const response = await api.get(url);

      reviewsList.value = response.data.reviews || [];
    } catch (e) {
      console.error("fetchUserReviews error:", e);
      reviewsList.value = [];
    } finally {
      loading.value = false;
    }
  }


  function getReviewsForSite(siteId) {
    const siteData = reviewsBySite.value[siteId];
    return siteData ? siteData.reviews : [];
  }


  function getTotalForSite(siteId) {
    const siteData = reviewsBySite.value[siteId];
    return siteData ? siteData.total : 0;
  }

  function getReviewCount(siteId) {
    return getTotalForSite(siteId);
  }

  function getAverageRating(siteId) {
    const reviews = getReviewsForSite(siteId);
    if (reviews.length === 0) return 0;

    const sum = reviews.reduce((acc, r) => acc + (Number(r.rating) || 0), 0);
    return Math.round((sum / reviews.length) * 10) / 10;
  }

  function getDisplayRating(siteId) {
    return getAverageRating(siteId) || 0;
  }

  async function loadReviewsForSite(siteId) {

    if (reviewsBySite.value[siteId]) {
      return { 
        reviews: reviewsBySite.value[siteId].reviews, 
        total: reviewsBySite.value[siteId].total 
      };
    }

    loading.value = true;
    error.value = null;

    try {
      
      await loadRoutes();
      const url = getRoutePattern('reviews', 'list_for_site', { site_id: siteId });

      const response = await api.get(url);
      const data = response.data;


      reviewsBySite.value[siteId] = {
        reviews: data.reviews || [],
        total: data.total || 0
      };
      return { 
        reviews: reviewsBySite.value[siteId].reviews, 
        total: reviewsBySite.value[siteId].total 
      };
    } catch (e) {
      console.error('❌ [useReviews] Error cargando reseñas:', e);
      error.value = e.message || String(e);
      
      reviewsBySite.value[siteId] = { reviews: [], total: 0 };
      
      return { reviews: [], total: 0 };
    } finally {
      loading.value = false;
    }
  }

  async function createReview(siteId, reviewData) {
    if (!isLoggedIn()) {
      throw new Error('Debes estar logueado para crear una reseña');
    }

    loading.value = true;
    error.value = null;

    try {
      await loadRoutes();
      const url = getRoutePattern('reviews', 'create', { site_id: siteId });

      const response = await api.post(url, {
        rating: reviewData.rating,
        content: reviewData.content,
        status: reviewData.status || 'pending',
      });

      const data = response.data;

      reviewsDisabled.value = false;
      disabledMessage.value = '';


      delete reviewsBySite.value[siteId];
      
      return data;
    } catch (e) {
      console.error('createReview error:', e);

      let errorMsg;
      
      if (e.response?.data) {
        const errorData = e.response.data;
        const statusCode = e.response.status;

        if (statusCode >= 400 && errorData.error_code === 'REVIEWS_DISABLED' && errorData.message) {
          reviewsDisabled.value = true;
          disabledMessage.value = errorData.message;
          errorMsg = errorData.message;
        }
        else if (errorData.errors && Array.isArray(errorData.errors)) {
          errorMsg = errorData.errors.join(', ');
        }
        else if (errorData.message && statusCode >= 400) {
          errorMsg = errorData.message;
        }
        else if (errorData.error) {
          errorMsg = errorData.error;
        }
        else {
          errorMsg = 'Error al crear la reseña';
        }
      } else {
        errorMsg = e.message || String(e);
      }
      
      error.value = errorMsg;
      throw new Error(errorMsg);
    } finally {
      loading.value = false;
    }
  }

  async function getReviewDetailsById(siteId, reviewId) {
    loading.value = true;
    error.value = null;

    try {
      await loadRoutes();
      const url = getRoutePattern('reviews', 'detail', { 
        site_id: siteId, 
        review_id: reviewId 
      });

      const response = await api.get(url);
      const data = response.data;

      currentReview.value = data.review || data;
      
      return currentReview.value;
    } catch (e) {
      console.error('getReviewDetailsById error:', e);
      
      let errorMsg;
      const statusCode = e.response?.status;
      
      if (statusCode === 404) {
        errorMsg = 'La reseña que buscas no existe o fue eliminada';
      } else if (statusCode === 403) {
        errorMsg = 'No tienes permiso para ver esta reseña';
      } else if (statusCode === 401) {
        errorMsg = 'Debes iniciar sesión para ver esta reseña';
      } else if (e.response?.data?.error) {
        errorMsg = e.response.data.error;
      } else if (e.response?.data?.message) {
        errorMsg = e.response.data.message;
      } else {
        errorMsg = 'Error al cargar la reseña';
      }
      
      error.value = errorMsg;
      currentReview.value = null;
      
      throw new Error(errorMsg);
    } finally {
      loading.value = false;
    }
  }

  async function deleteReview(siteId, reviewId) {
    if (!isLoggedIn()) {
      throw new Error('Debes estar logueado para eliminar una reseña');
    }

    loading.value = true;
    error.value = null;

    try {
      await loadRoutes();
      const url = getRoutePattern('reviews', 'eliminate', { 
        site_id: siteId, 
        review_id: reviewId 
      });

      const response = await api.delete(url);
      const data = response.data;
      delete reviewsBySite.value[siteId];

      if (currentReview.value && currentReview.value.id === reviewId) {
        currentReview.value = null;
      }
      return data;
    } catch (e) {
      console.error('deleteReview error:', e);
      const errorMsg = e.response?.data?.error || e.message || String(e);
      error.value = errorMsg;
      throw new Error(errorMsg);
    } finally {
      loading.value = false;
    }
  }

  function isOwnReview(review, currentUserId) {
    return review && review.user_id === currentUserId;
  }

  function clearReviews() {
    reviewsBySite.value = {};
    currentReview.value = null;
    error.value = null;
  }

  return {
    getReviewsForSite,
    getTotalForSite,
    currentReview,
    loading,
    error,
    reviewsDisabled,
    disabledMessage,
    getReviewCount,
    getAverageRating,
    getDisplayRating,
    loadReviewsForSite,
    createReview,
    loadReviewById: getReviewDetailsById,
    deleteReview,
    isOwnReview,
    clearReviews,
    reviewsList,
    fetchUserReviews,
  };
}
