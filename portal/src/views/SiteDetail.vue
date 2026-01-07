<template>
  <main class="container">
    <div class="listado-header">
      <button @click="goBack" class="btn-back">← Volver</button>
    </div>

    <div v-if="loading" class="loading">
      <p>Cargando...</p>
    </div>

    <div v-else-if="site" class="site-detail">
      <div class="site-hero">
        <div class="site-info">
          <section class="info-section description-block">
            <div class="block-header">
              <div class="title-row">
                <h1>{{ site.name }}</h1>

                <button class="favorite-btn" @click="onFavoriteClick" :aria-pressed="isFav" :title="isFav ? 'Quitar favorito' : 'Marcar favorito'">
                  <span class="heart red" :class="{ filled: isFav }" aria-hidden="true"></span>
                </button>
              </div>
              <div class="meta-info">
                <p class="location">📍 {{ site.city }}, {{ site.province }}</p>
                
                <div class="rating">
                  ⭐ {{ displayRating.toFixed(1) }} / 5.0
                  <span v-if="approvedCount > 0" class="reviews-count">
                    ({{ approvedCount }} {{ approvedCount === 1 ? 'reseña' : 'reseñas' }})
                  </span>
                  <span v-else class="no-reviews">
                    (Sin reseñas)
                  </span>
                </div>
                
                <span class="chip">{{ site.state_of_conservation }}</span>
              </div>
            </div>
            <div class="block-body">
              <div class="site-icon">
                <img
                  v-if="headerImageSrc"
                  :src="headerImageSrc"
                  :alt="`Portada de ${site.name}`"
                  class="site-image site-image-header"
                />
                <div v-else>🏛️</div>
              </div>
            </div>
          </section>
        </div>
      </div>

      <div class="site-carrucel">
        <section class="info-section">
          
          <h2>Imágenes</h2>
        </section>
        <Carousel :autoplay="3000" :wrapAround="true">
          <Slide v-for="(image, index) in site.images" :key="index">
            <div class="carousel__item">
              <img :src="image.url || image" :alt="image.title || `Imagen ${index+1}`" class="site-image" />
              <div class="carousel-caption" v-if="image.title">{{ image.title }}</div>
            </div>
          </Slide>
        </Carousel>
      </div>

      <section class="info-section description-block">
        <div class="block-header"><h2>Descripción</h2></div>
        <div class="block-body">
          <p class="brief" v-html="site.brief_description || 'Sin descripción disponible'"></p>

          <div v-if="site.full_description && site.full_description.trim() !== ''" class="full-wrapper">
            <transition name="fade">
              <p v-show="expanded" class="full" v-html="site.full_description"></p>
            </transition>
            <button class="toggle-btn" @click="expanded = !expanded" :aria-expanded="expanded">
              {{ expanded ? 'Ver menos' : 'Ver más' }}
            </button>
          </div>
        </div>
      </section>

      <section class="map-section">
        <div class="block-header"><h2>Tags</h2></div>
        <div class="block-body"> 
          <div v-if="site.tags && site.tags.length" class="tags-row" aria-label="Etiquetas">
            <router-link
              v-for="(t, idx) in site.tags"
              :key="idx"
              :to="{ name: 'list', query: { tags: (t.name || t), returnTo: $route.fullPath } }"
              class="chip tag-link"
            >
              {{ t.name || t }}
            </router-link>
          </div>
        </div>
      </section>

      <section class="map-section">
        <div class="map-header"><h2>Mapa</h2></div>
        <div class="map-body">
          <l-map v-if="mapReady" :zoom="mapZoom" :center="mapCenter" class="map-container">
            <l-tile-layer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            <l-marker v-if="hasCoords" :lat-lng="markerPosition">
              <l-popup>
                <strong>{{ site.name }}</strong><br />
                {{ site.brief_description || '' }}
              </l-popup>
            </l-marker>
          </l-map>

          <div v-else class="loading">Cargando mapa...</div>
        </div>
      </section>

      <section class="map-section">
        <div class="block-header"><h2>Reseñas</h2></div>
        <div class="block-body">
          <ReviewList v-if="site.id" :siteId="site.id" />
        </div>
      </section>

      <div class="site-content">
        <section class="info-section">
          <h2>Información adicional</h2>
          <ul class="info-list">
            <li><strong>Visitas:</strong> {{ site.visits }}</li>
            <li><strong>Fecha de agregado:</strong> {{ formatDate(site.inserted_at) }}</li>
          </ul>
        </section>
      </div>
    </div>

    <div v-else class="error">
      <p>No se encontró el sitio</p>
    </div>
  </main>
</template>

<script setup>
import { ref, onMounted, computed, watch, nextTick } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useSites } from '../composables/useSites';
import { getUser } from '../services/auth';
import "../assets/siteDetail.css";
import { Carousel, Slide } from 'vue3-carousel';
import 'vue3-carousel/dist/carousel.css';
import "leaflet/dist/leaflet.css";
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet";
import L from "leaflet";
import ReviewList from '../components/ReviewList.vue';
import { useReviews } from '@/composables/useReviews';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: new URL('leaflet/dist/images/marker-icon-2x.png', import.meta.url).href,
  iconUrl: new URL('leaflet/dist/images/marker-icon.png', import.meta.url).href,
  shadowUrl: new URL('leaflet/dist/images/marker-shadow.png', import.meta.url).href,
});

const expanded = ref(false);
const route = useRoute(); 
const router = useRouter();

const { fetchSiteById, registerVisit, favorites, toggleFavorite } = useSites();

const { 
  loadReviewsForSite, 
  getReviewCount, 
  getDisplayRating 
} = useReviews();

const site = ref(null);
const loading = ref(true);

const isFav = computed(() => {
  if (!site.value) return false;
  return favorites.value.some(id => String(id) === String(site.value.id));
});

const approvedCount = computed(() => {
  return site.value ? getReviewCount(site.value.id) : 0;
});

const displayRating = computed(() => {
  return site.value ? getDisplayRating(site.value.id) : 0;
});

const DEFAULT_CENTER = [-34.9225692, -57.9531812];
const mapCenter = ref(DEFAULT_CENTER);
const mapZoom = ref(13);
const markerPosition = ref(null);
const mapReady = ref(false);

const hasCoords = computed(() => !!(markerPosition.value && Array.isArray(markerPosition.value) && markerPosition.value.length === 2));

function isValidImageUrl(url) {
  return typeof url === "string" && url.trim() !== "" && (url.startsWith("http") || url.startsWith("/") || url.startsWith("data:"));
}

const headerImageSrc = computed(() => {
  if (!site.value) return null;
  const url = site.value.cover_image_url || site.value.icon || null;
  return isValidImageUrl(url) ? url.trim() : null;
});

function updateMapState() {
  if (site.value && site.value.lat != null && site.value.lon != null) {
    const lat = Number(site.value.lat);
    const lon = Number(site.value.lon);
    if (!Number.isNaN(lat) && !Number.isNaN(lon)) {
      markerPosition.value = [lat, lon];
      mapCenter.value = [lat, lon];
      mapZoom.value = 13;
    }
  } else {
    markerPosition.value = null;
    mapCenter.value = DEFAULT_CENTER;
  }
}

async function loadSiteData(siteId) {
  loading.value = true;
  site.value = null;

  if (!siteId) {
    loading.value = false;
    return;
  }

  try {
    const resp = await fetchSiteById(siteId);
    if (resp) {
      site.value = resp;
      updateMapState();
      
      await registerVisit(siteId);

      try {
        if (typeof loadReviewsForSite === 'function') {
          await loadReviewsForSite(siteId);
        }
      } catch (e) {
        console.warn('⚠️ [SiteDetail] loadReviewsForSite error', e);
      }
    }
  } catch (err) {
    console.error('❌ [SiteDetail] fetchSiteById error:', err);
    site.value = null;
  } finally {
    loading.value = false;
    await nextTick();
    mapReady.value = true;
  }
}

onMounted(() => {
  loadSiteData(route.params.id);
});

watch(() => route.params.id, (newId, oldId) => {
  if (newId && newId !== oldId) {
    loadSiteData(newId);
  }
});

watch(() => getUser(), async (newUser, oldUser) => {
  if (newUser && !oldUser) { 
    await loadSiteData(route.params.id);
  }
});

function goBack() {
  const returnTo = route.query.returnTo;
  if (returnTo) {
    router.push(returnTo);        
    return;
  }
  router.push({ name: 'home' });  
}

function formatDate(dateString) {
  if (!dateString) return 'N/A';
  const date = new Date(dateString);
  return date.toLocaleDateString('es-AR', { year: 'numeric', month: 'long', day: 'numeric' });
}

async function onFavoriteClick() {
  if (!getUser()) {
    router.push({ name: 'login', query: { redirect: route.fullPath } });
    return;
  }
  if (!site.value) return;
  await toggleFavorite(site.value.id);
}
</script>
