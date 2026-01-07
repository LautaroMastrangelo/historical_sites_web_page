<template>
  <section class="section">
    <div class="section-header">
      <h2 class="section-title">{{ title }}</h2>

      <router-link 
        v-if="!loading && sites.length > 0" 
        :to="{ name: 'list', query: { filter: filterType } }"
        class="view-all"
      >
        Ver todos ›
      </router-link>
    </div>

    <div v-if="loading" class="loading-skeleton">
      <div class="skeleton-card" v-for="n in 4" :key="n"></div>
    </div>

    <div v-else-if="sites.length > 0" class="cards-grid">
      <div 
        v-for="site in sites" 
        :key="site.id"
        class="card-wrapper"
      >
        <router-link 
          :to="{ name: 'site-detail', params: { id: site.id } }"
          class="card"
        >
          <div class="card-image">
            <img
              v-if="isValidImageUrl(site.icon)"
              :src="site.icon"
              :alt="`Imagen de ${site.name}`"
              class="card-img"
            />
            <div v-else class="card-img fallback" aria-hidden="true">🏛️</div>
          </div>

          <div class="card-content">
            <div class="card-name">{{ site.name }}</div>
            <div class="card-location">{{ site.city }}, {{ site.province }}</div>

            <div class="card-rating">
              ⭐ {{ ratings[site.id] ?? 0 }}
            </div>
          </div>
        </router-link>

        <button 
          @click.stop="toggleFavorite(site.id)"
          class="favorite-btn"
          :class="{ 'is-favorite': isFavorite(site.id) }"
          :title="isFavorite(site.id) ? 'Quitar de favoritos' : 'Agregar a favoritos'"
        >
          <span v-if="isFavorite(site.id)">❤️</span>
          <span v-else>🤍</span>
        </button>
      </div>
    </div>

    <div v-else class="empty-section">
      <p>No hay contenidos</p>
    </div>

    <Teleport to="body">
      <div v-if="showLoginAlert" class="modal-overlay" @click="closeAlert">
        <div class="modal-alert" @click.stop>
          <div class="alert-icon">⚠️</div>
          <h3 class="alert-title">Inicia sesión</h3>
          <p class="alert-message">Debes iniciar sesión para agregar sitios a favoritos</p>
          <div class="alert-actions">
            <button @click="closeAlert" class="btn-cancel">Cancelar</button>
            <button @click="goToLogin" class="btn-confirm">Ir a Login</button>
          </div>
        </div>
      </div>
    </Teleport>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue';
import { useApiRoutes } from '../composables/useApiRoutes';
import '../assets/cards.css';
import '../assets/siteSection.css';

import { useRouter } from 'vue-router';
import { isLoggedIn } from '@/services/auth';
import { useFavorites } from '@/composables/useFavorites';
import { useReviews } from '@/composables/useReviews';

const props = defineProps({
  title: String,
  sites: Array,
  filterType: String,
  loading: Boolean
});

const { addFavorite, removeFavorite, favoritesSet, loadFavorites } = useFavorites();

const { loadReviewsForSite, getDisplayRating } = useReviews();
const ratings = ref({}); 
const router = useRouter();
const showLoginAlert = ref(false);

loadFavorites();

watch(
  () => props.sites,
  async (newSites) => {
    if (!Array.isArray(newSites)) return;

    for (const site of newSites) {
      try {
        await loadReviewsForSite(site.id);
        ratings.value[site.id] = getDisplayRating(site.id);
      } catch (e) {
        ratings.value[site.id] = 0;
      }
    }
  },
  { immediate: true }
);

function isFavorite(siteId) {
  return favoritesSet.value.has(siteId);
}

async function toggleFavorite(siteId) {
  if (!isLoggedIn()) {
    showLoginAlert.value = true;
    return;
  }

  const isFav = isFavorite(siteId);

  try {
    if (isFav) {
      await removeFavorite(siteId);
      favoritesSet.value.delete(siteId);
    } else {
      await addFavorite(siteId);
      favoritesSet.value.add(siteId);
    }
  } catch (error) {
    console.error('Error al actualizar favoritos:', error);
  }
}

function closeAlert() {
  showLoginAlert.value = false;
}

function goToLogin() {
  showLoginAlert.value = false;
  router.push({ name: 'login' });
}

function isValidImageUrl(url) {
  return typeof url === 'string' && url.trim() !== '' && (
    url.startsWith('http') || 
    url.startsWith('/') || 
    url.startsWith('data:')
  );
}
</script>
