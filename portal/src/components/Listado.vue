<template>
  <main class="container">
    <SearchView/>

    <div class="listado-header">
      <button @click="goBack" class="btn-back">← Volver</button>
      <h1>{{ getTitulo() }}</h1>
      <p class="filter-info">
        Mostrando {{ paginatedItems.length }} de {{ filteredItems.length }} sitios
      </p>
    </div>

    <div v-if="loading" class="loading-skeleton">
      <div class="skeleton-card" v-for="n in 5" :key="n"></div>
    </div>


    <div v-else-if="paginatedItems.length > 0" class="cards-grid">
      <router-link 
        v-for="item in paginatedItems" 
        :key="item.id"
        :to="{
          name: 'site-detail',
          params: { id: item.id },
          query: { returnTo: route.fullPath }
        }"
        class="card"
      >
        <div class="card-image">
          <img 
            v-if="isValidImageUrl(item.icon)"
            :src="item.icon"
            class="card-img"
            :alt="`Portada ${item.name}`"
          />
          <div v-else class="card-img fallback" aria-hidden="true">
            {{ item.icon || '🏛️' }}
          </div>
        </div>

        <!-- FAVORITOS -->
        <button 
          @click.stop.prevent="toggleFavorite(item.id)"
          class="favorite-btn"
          :class="{ 'is-favorite': isFavorite(item.id) }"
        >
          <span v-if="isFavorite(item.id)">❤️</span>
          <span v-else>🤍</span>
        </button>

        <!-- CONTENIDO -->
        <div class="card-content">
          <div class="card-name">{{ item.name }}</div>
          <div class="card-location">{{ item.province }}, {{ item.city }}</div>

          <!-- ⭐ RATING REAL -->
          <div class="card-rating">
            ⭐ {{ getAverageRating(item.id) }}
          </div>
        </div>
      </router-link>

      <!-- MODAL LOGIN -->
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
    </div>

    <!-- LISTA VACÍA -->
    <div v-else class="empty-section">
      <p>No hay sitios para mostrar</p>
    </div>

    <!-- PAGINACIÓN -->
    <div v-if="totalPages > 1" class="pagination">
      <button @click="prevPage" :disabled="page === 1">Anterior</button>

      <div class="pages">
        <span
          v-for="item in paginationList"
          :key="item.key"
          :class="{ active: item.number === page, dots: item.dots }"
          class="page-number"
          @click="!item.dots && goToPage(item.number)"
        >
          {{ item.label }}
        </span>
      </div>

      <button @click="nextPage" :disabled="page === totalPages">Siguiente</button>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useSites } from '../composables/useSites';
import { usePagination } from '../composables/usePagination';
import { useFavorites } from '../composables/useFavorites';
import { useReviews } from '@/composables/useReviews';
import { isLoggedIn } from '@/services/auth';

import '../assets/cards.css';
import '../assets/listado.css';
import '../assets/pagination.css';
import SearchView from '@/views/SearchView.vue';

const route = useRoute();
const router = useRouter();
const filter = computed(() => route.query.filter);

const { allSites, loading, fetchSites } = useSites();
const { favoritesSet, loadFavorites, addFavorite, removeFavorite } = useFavorites();
const { getAverageRating } = useReviews();

const showLoginAlert = ref(false);

onMounted(async () => {
  await fetchSites();
  if (isLoggedIn()) await loadFavorites();
});

function isFavorite(id) {
  return favoritesSet.value.has(id);
}

async function toggleFavorite(id) {
  if (!isLoggedIn()) {
    showLoginAlert.value = true;
    return;
  }

  try {
    if (isFavorite(id)) {
      await removeFavorite(id);
      favoritesSet.value.delete(id);
    } else {
      await addFavorite(id);
      favoritesSet.value.add(id);
    }
  } catch (e) {
    console.error(e);
  }
}

function closeAlert() { showLoginAlert.value = false; }
function goToLogin() { router.push({ name: 'login' }); }

const filteredItems = computed(() => {
  let items = [...allSites.value];
  const q = route.query;

  if (filter.value === 'visited') {
  items = items.sort((a, b) => (b.visits || 0) - (a.visits || 0));
  } else if (filter.value === 'rated') {
    items = items.sort((a, b) => getAverageRating(b.id) - getAverageRating(a.id));
  } else if (filter.value === 'recent') {
    items = items.sort((a, b) => (a.id || 0) - (b.id || 0));
  } else if (filter.value === 'favorites') {
    items = items.filter(site => favoritesSet.value.has(site.id));
  }
  if (q.q) {
    const text = q.q.toLowerCase();
    items = items.filter(site =>
      site.name?.toLowerCase().includes(text) ||
      site.brief_description?.toLowerCase().includes(text) ||
      site.full_description?.toLowerCase().includes(text)
    );
  }

  if (q.city) {
    const city = q.city.toLowerCase();
    items = items.filter(site =>
      site.city?.toLowerCase().includes(city)
    );
  }

  if (q.province) {
    items = items.filter(site => site.province === q.province);
  }

 if (q.tags) {
  const tags = q.tags.split(',').map(t => t.toLowerCase());

  items = items.filter(site => {
    if (!site.tags || site.tags.length === 0) return false;

    const siteTags = site.tags.map(t =>
      (t.name || t).toLowerCase()
    );
    return tags.some(tag => siteTags.includes(tag));
  });
}

  if (q.fav === '1') {
    items = items.filter(site => favoritesSet.value.has(site.id));
  }
  if (q.sort) {
    const desc = q.order !== 'asc';

    items.sort((a, b) => {
      let comp = 0;

      switch (q.sort) {
        case 'name':
          comp = a.nombre.localeCompare(b.nombre);
          break;
        case 'rating':
          comp = (a.rating || 0) - (b.rating || 0);
          break;
        case 'date':
        default:
          comp = (a.id || 0) - (b.id || 0);
      }

      return desc ? -comp : comp;
    });
  }

  return items;
});


const {
  page, totalPages, paginatedItems,
  paginationList, nextPage, prevPage, goToPage
} = usePagination(filteredItems, 5);


function getTitulo() {
  switch (filter.value) {
    case 'favorites': return 'Mis Sitios Favoritos';
    case 'visited': return 'Sitios Más Visitados';
    case 'rated': return 'Sitios Mejor Puntuados';
    case 'recent': return 'Sitios Recientemente Agregados';
    default: return 'Todos los Sitios';
  }
}


function goBack() {

  router.push({ name: 'home' });
}


function isValidImageUrl(url) {
  return url?.startsWith('http') &&
    (url.endsWith('.png') || url.endsWith('.jpg') || url.endsWith('.jpeg') || url.endsWith('.gif'));
}
</script>
