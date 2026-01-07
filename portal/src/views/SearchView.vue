<template>
  <main class="search-view">
    <div class="search-header">
      <div class="container">
        <form class="search-bar-main" @submit.prevent="goToList">
          <input 
            type="text" 
            v-model="searchQuery"
            placeholder="Buscar por nombre o descripción..."
          />
          <button type="submit" class="btn-search">
            🔍
          </button>
        </form>

        <button @click="toggleFilters" class="btn-toggle-filters">
          {{ showFilters ? 'Ocultar filtros' : 'Mostrar filtros' }}
          <span v-if="activeFiltersCount > 0">({{ activeFiltersCount }})</span>
        </button>

        <div class="filters-horizontal" :class="{ 'show': showFilters }">
          <div class="filters-row">
            <!-- Ciudad -->
            <div class="filter-item">
              <label>Ciudad</label>
              <input 
                type="text" 
                v-model="filters.city"
                placeholder="Ej: Buenos Aires"
              />
            </div>

            <!-- Provincia -->
            <div class="filter-item">
              <label>Provincia</label>
              <select v-model="filters.province">
                <option value="">Todas</option>
                <option v-for="prov in provinces" :key="prov" :value="prov">
                  {{ prov }}
                </option>
              </select>
            </div>

            <div class="filter-item filter-tags">
              <label>Tags</label>
              <div class="tags-dropdown">
                <button @click="toggleTagsDropdown" class="tags-toggle">
                  {{ selectedTagsText }}
                  <span class="arrow">▼</span>
                </button>
                
                <div v-if="showTagsDropdown" class="tags-menu">
                  <label 
                    v-for="tag in availableTags" 
                    :key="tag" 
                    class="tag-option"
                  >
                    <input 
                      type="checkbox" 
                      :value="tag"
                      v-model="filters.tags"
                    />
                    <span>{{ tag }}</span>
                  </label>
                </div>
              </div>
            </div>

            <div class="filter-item">
              <label>Ordenar por</label>
              <select v-model="sortBy" >
                <option value="date">Fecha</option>
                <option value="name">Nombre</option>
                <option value="rating">Rating</option>
              </select>
            </div>

            <div class="filter-item filter-small">
              <label>Orden</label>
              <button 
                @click="toggleSortDirection" 
                class="btn-sort-direction"
                :title="sortDesc ? 'Descendente' : 'Ascendente'"
              >
                {{ sortDesc ? '↓' : '↑' }}
              </button>
            </div>


            <div class="filter-item filter-checkbox">
              <label>
                <input 
                  type="checkbox" 
                  v-model="filters.favoritesOnly"
                />
                <span>Solo favoritos</span>
              </label>
            </div>

            <div class="filter-item filter-checkbox">
              <label>
                <input 
                  type="checkbox" 
                  v-model="useMapLocation"
                  @change="goToMap"
                />
                <span>Buscar por mapa</span>
              </label>
            </div>

            <div class="filter-item">
              <button @click="resetFilters" class="btn-clear">
                Limpiar
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useSites } from '@/composables/useSites';
import { useApiRoutes } from '@/composables/useApiRoutes';
import '../assets/searchView.css';

const route = useRoute();
const router = useRouter();
const { allSites, fetchSites } = useSites();
const { loadRoutes, getRoute } = useApiRoutes();

const searchQuery = ref('');
const filters = ref({
  city: '',
  province: '',
  tags: [],
  favoritesOnly: false
});
const sortBy = ref('date');
const sortDesc = ref(true);
const showFilters = ref(window.innerWidth >= 768);
const showTagsDropdown = ref(false);
const useMapLocation = ref(false);

const currentPage = ref(1);
const itemsPerPage = 12;


const uniqueTags = ref([]);
const loadingTags = ref(false);

const provinces = computed(() => {
  const provs = new Set(
    allSites.value
      .map(s => s.province)
  );
  return Array.from(provs).sort();
});


const availableTags = computed(() => {
  return uniqueTags.value;
});


async function fetchTags() {
  loadingTags.value = true;
  try {
    await loadRoutes();
    
    const tagsUrl = getRoute('tags', 'list');
    
    const response = await fetch(tagsUrl,
      { method: 'GET' ,
        headers: { 'Content-Type': 'application/json' },
      }
    );
    
    if (!response.ok) {
      throw new Error(`Error ${response.status}: ${response.statusText}`);
    }
    
    const data = await response.json();
    
    uniqueTags.value = data.tags.map(tag => tag.name).sort();
    
  } catch (error) {
    console.error('❌ Error al cargar tags desde API:', error);
  } finally {
    loadingTags.value = false;
  }
}

const selectedTagsText = computed(() => {
  if (filters.value.tags.length === 0) return 'Todas';
  if (filters.value.tags.length === 1) return filters.value.tags[0];
  return `${filters.value.tags.length} seleccionadas`;
});

const activeFiltersCount = computed(() => {
  let count = 0;
  if (searchQuery.value) count++;
  if (filters.value.city) count++;
  if (filters.value.province) count++;
  if (filters.value.tags.length > 0) count++;
  if (filters.value.favoritesOnly) count++;
  return count;
});



function goToList() {
  const query = {};

  if (searchQuery.value) query.q = searchQuery.value;
  if (filters.value.city) query.city = filters.value.city;
  if (filters.value.province) query.province = filters.value.province;
  if (filters.value.tags.length > 0) query.tags = filters.value.tags.join(',');
  if (filters.value.favoritesOnly) query.fav = '1';
  if (sortBy.value !== 'date') query.sort = sortBy.value;
  if (!sortDesc.value) query.order = 'asc';


  router.push({
    name: "list",
    query: {
      ...query,
      returnTo: route.fullPath  
    }
  });
}

function toggleFilters() {
  showFilters.value = !showFilters.value;
}

function toggleTagsDropdown() {
  showTagsDropdown.value = !showTagsDropdown.value;
}

function toggleSortDirection() {
  sortDesc.value = !sortDesc.value;
}



function resetFilters() {
  searchQuery.value = '';
  filters.value = {
    city: '',
    province: '',
    tags: [],
    favoritesOnly: false
  };
  sortBy.value = 'date';
  sortDesc.value = true;
  useMapLocation.value = false;
  currentPage.value = 1;
  showTagsDropdown.value = false;
}


function goToMap() {
  if (useMapLocation.value) {
    const query = {};
    if (searchQuery.value) query.q = searchQuery.value;
    if (filters.value.city) query.city = filters.value.city;
    if (filters.value.province) query.province = filters.value.province;
    if (filters.value.tags.length > 0) query.tags = filters.value.tags.join(','); 
    router.push({ name: 'map', query });
  }
}

function loadFromURL() {
  const q = route.query;
  
  if (q.q) searchQuery.value = q.q;
  if (q.city) filters.value.city = q.city;
  if (q.province) filters.value.province = q.province;
  if (q.tags) filters.value.tags = q.tags.split(',');
  if (q.fav) filters.value.favoritesOnly = q.fav === '1';
  if (q.sort) sortBy.value = q.sort;
  if (q.order) sortDesc.value = q.order !== 'asc';
  if (q.page) currentPage.value = parseInt(q.page);
}

onMounted(async () => {
  await Promise.all([
    fetchSites(),
    fetchTags()
  ]);
  loadFromURL();
});
</script>