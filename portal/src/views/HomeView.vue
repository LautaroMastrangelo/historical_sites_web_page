<template>
  <main class="container">
    <SearchView />

    <div v-if="isLogged && favoritesList.length > 0" ref="section0">
      <SiteSection
        title="Mis favoritos"
        :sites="favoritesList"
        filterType="favorites"
        :loading="loadingSection0"
        :favorites="favoritesSet"
        @toggle-favorite="handleToggleFavorite"
      />
    </div>

    <div ref="section1">
      <SiteSection
        title="Más visitados"
        :sites="masVisitados"
        filterType="visited"
        :loading="loadingSection1"
        :favorites="favoritesSet"
        @toggle-favorite="handleToggleFavorite"
      />
    </div>

    <div ref="section2">
      <SiteSection
        title="Mejor puntuados"
        :sites="mejorPuntuados"
        filterType="rated"
        :loading="loadingSection2"
        :favorites="favoritesSet"
        @toggle-favorite="handleToggleFavorite"
      />
    </div>

    <div ref="section3">
      <SiteSection
        title="Recientemente agregados"
        :sites="recienteAgregados"
        filterType="recent"
        :loading="loadingSection3"
        :favorites="favoritesSet"
        @toggle-favorite="handleToggleFavorite"
      />
    </div>
  </main>
</template>

<script setup>
import { onMounted } from 'vue';
import SearchView from './SearchView.vue';
import SiteSection from '../components/SiteSection.vue';
import { useAuthState } from '@/composables/useAuthState';
import { useHomeSections } from '@/composables/useHomeSections';
import { useFavorites } from '@/composables/useFavorites';

const { isLogged } = useAuthState();

const {
  section0,
  section1,
  section2,
  section3,

  loadingSection0,
  loadingSection1,
  loadingSection2,
  loadingSection3,

  favoritos,
  masVisitados,
  mejorPuntuados,
  recienteAgregados,
} = useHomeSections();


const {
  favoritesList,
  favoritesSet,
  loadFavorites,
  toggleFavorite
} = useFavorites();

function handleToggleFavorite(siteId) {
  toggleFavorite(siteId);
}

onMounted(async () => {
  if (isLogged.value) {
    await loadFavorites();
  }  
});
</script>