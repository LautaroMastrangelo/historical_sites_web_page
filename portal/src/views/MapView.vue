<template>
  <main class="map-view">
    <div class="container">
      <div class="map-header">
        <h1>Mapa Interactivo</h1>
      </div>
      
      <div v-if="hasFilters" class="filters-applied">
        <p class="filters-title">Filtros activos:</p>
        <div class="filter-tags">
          <span v-if="filters.search" class="filter-tag">
            🔍 {{ filters.search }}
          </span>
          <span v-if="filters.city" class="filter-tag">
            📍 {{ filters.city }}
          </span>
          <span v-if="filters.province" class="filter-tag">
            🗺️ {{ filters.province }}
          </span>
          <span v-if="filters.tags.length > 0" class="filter-tag">
            🏷️ {{ filters.tags.join(', ') }}
          </span>
          <button @click="clearFilters" class="btn-clear-filters">
            ✕ Limpiar
          </button>
        </div>
      </div>

      <div class="map-container">
        <l-map
          ref="map"
          v-model:zoom="zoom"
          :center="center"
          @update:zoom="zoomUpdated"
          @update:center="centerUpdated"
          id="map"
        >
          <l-tile-layer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            layer-type="base"
            name="OpenStreetMap"
          ></l-tile-layer>

          <l-control position="topright">
            <div class="map-controls-buttons">
              <button @click="goBack" class="btn-back-map">
                ← Volver
              </button>
              <button 
                v-if="showUpdateRadiusButton" 
                @click="updateSearchRadius"
                class="btn-update-radius"
              >
                🔄 Actualizar Radio
              </button>
            </div>
          </l-control>

          <l-circle 
            :lat-lng="radiusCenter" 
            :radius="radius" 
            color="#667eea"
            :fillColor="'#667eea'"
            :fillOpacity="0.1"
          />

          <div v-for="marker in filteredMarkers" :key="marker.id">
            <l-marker
              v-if="marker.lat !== undefined && marker.lon !== undefined"
              :lat-lng="[parseFloat(marker.lat), parseFloat(marker.lon)]"
            >
              <l-popup>
                <div class="popup-content">
                  <div class="popup-icon">{{ marker.icono || '🏛️' }}</div>
                  <h3>{{ marker.nombre || marker.name }}</h3>
                  <p class="popup-location">📍 {{ marker.ubicacion }}</p>
                  <p class="popup-description">{{ marker.brief_description }}</p>
                  <div class="popup-footer">
                    <span class="popup-rating">⭐ {{ marker.rating || 0 }}</span>
                    <router-link 
                      :to="{ name: 'site-detail', params: { id: marker.id } }"
                      class="popup-link"
                    >
                      Ver detalles →
                    </router-link>
                  </div>
                </div>
              </l-popup>
            </l-marker>
          </div>
        </l-map>
      </div>

      <div class="results-info">
        <div v-if="loading" class="loading-text">
          Cargando sitios...
        </div>
        <div v-else-if="filteredMarkers.length > 0" class="results-count">
          <span class="count-badge">{{ filteredMarkers.length }}</span>
          {{ filteredMarkers.length === 1 ? 'sitio encontrado' : 'sitios encontrados' }} en esta área
        </div>
        <div v-else class="no-results">
          <p>😔 No se encontraron sitios en esta área</p>
          <button @click="resetView" class="btn-reset">
            Restablecer vista
          </button>
        </div>
      </div>
    </div>
  </main>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useSites } from '../composables/useSites';
import "leaflet/dist/leaflet.css";
import { LMap, LTileLayer, LPopup, LControl, LCircle, LMarker } from "@vue-leaflet/vue-leaflet";


export default {
  components: {
    LMap,
    LTileLayer,
    LPopup,
    LControl,
    LCircle,
    LMarker,
  },
  setup() {
    const route = useRoute();
    const router = useRouter();
    const { allSites, loading, fetchSites } = useSites();

    const zoom = ref(16);
    const center = ref([-34.9225692, -57.9531812]);
    const radius = ref(0);
    const radiusCenter = ref([-34.9225692, -57.9531812]);

    const filters = ref({
      search: '',
      city: '',
      province: '',
      tags: []
    });

    function loadFiltersFromURL() {
      const q = route.query;
      
      if (q.q) filters.value.search = q.q;
      if (q.city) filters.value.city = q.city;
      if (q.province) filters.value.province = q.province;
      if (q.tags) filters.value.tags = q.tags.split(',');
    }

    const hasFilters = computed(() => {
      return filters.value.search || 
             filters.value.city || 
             filters.value.province || 
             filters.value.tags.length > 0;
    });

    const filteredMarkers = computed(() => {
      let results = allSites.value;

      results = results.filter(site => {
        if (!site.lat || !site.lon) return false;
        const distance = calculateDistance(
          radiusCenter.value[0],
          radiusCenter.value[1],
          parseFloat(site.lat),
          parseFloat(site.lon)
        );
        return distance <= radius.value;
      });


      if (filters.value.search) {
        const query = filters.value.search.toLowerCase();
        results = results.filter(site => 
          site.nombre?.toLowerCase().includes(query) ||
          site.name?.toLowerCase().includes(query) ||
          site.brief_description?.toLowerCase().includes(query)
        );
      }

      if (filters.value.city) {
        const city = filters.value.city.toLowerCase();
        results = results.filter(site => 
          site.city?.toLowerCase().includes(city)
        );
      }

      if (filters.value.province) {
        results = results.filter(site => 
          site.province === filters.value.province
        );
      }

      if (filters.value.tags.length > 0) {
        results = results.filter(site => {
          if (!site.category) return false;
          
          if (typeof site.category === 'string') {
            return filters.value.tags.some(tag => 
              site.category.toLowerCase().includes(tag.toLowerCase())
            );
          }
          
          return filters.value.tags.includes(site.category);
        });
      }

      return results;
    });

    const showUpdateRadiusButton = computed(() => {
      return centerHasChanged() || radius.value !== calculateNewRadius();
    });

    function zoomUpdated(newZoom) {
      zoom.value = newZoom;
    }

    function centerUpdated(newCenter) {
      if (Array.isArray(newCenter)) {
        center.value = newCenter;
      } else if (newCenter && newCenter.lat !== undefined && newCenter.lng !== undefined) {
        center.value = [newCenter.lat, newCenter.lng];
      }
    }

    function updateSearchRadius() {
      radius.value = calculateNewRadius();
      radiusCenter.value = Array.isArray(center.value) 
        ? [...center.value] 
        : [center.value.lat, center.value.lng];
    }

    function calculateNewRadius() {
      const minRadius = 50;
      const maxRadius = 5000000;
      const referenceZoom = 16;
      const referenceRadius = 500;
      const scale = Math.pow(2, referenceZoom - zoom.value);
      return Math.round(Math.max(minRadius, Math.min(maxRadius, referenceRadius * scale)));
    }

    function centerHasChanged() {
      return radiusCenter.value[0] !== center.value[0] || 
             radiusCenter.value[1] !== center.value[1];
    }

    function calculateDistance(lat1, lon1, lat2, lon2) {
      const R = 6371000; 
      const dLat = (lat2 - lat1) * Math.PI / 180;
      const dLon = (lon2 - lon1) * Math.PI / 180;
      const a = 
        Math.sin(dLat/2) * Math.sin(dLat/2) +
        Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
        Math.sin(dLon/2) * Math.sin(dLon/2);
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
      return R * c; 
    }

    function goBack() {
      router.back();
    }

    function clearFilters() {
      filters.value = {
        search: '',
        city: '',
        province: '',
        tags: []
      };
      router.push({ name: 'map' });
    }

    function resetView() {
      zoom.value = 16;
      center.value = [-34.9225692, -57.9531812];
      radiusCenter.value = [-34.9225692, -57.9531812];
      updateSearchRadius();
      clearFilters();
    }

    function centerMapOnMarkers() {
      if (filteredMarkers.value.length > 0) {
        const firstMarker = filteredMarkers.value[0];
        if (firstMarker.lat && firstMarker.lon) {
          center.value = [parseFloat(firstMarker.lat), parseFloat(firstMarker.lon)];
          radiusCenter.value = [...center.value];
        }
      }
    }

    onMounted(async () => {
      await fetchSites();
      loadFiltersFromURL();

      updateSearchRadius();

      if (hasFilters.value) {
        centerMapOnMarkers();
      }
    });

    watch(() => route.query, () => {
      loadFiltersFromURL();
    });

    return {
      zoom,
      center,
      radius,
      radiusCenter,
      filteredMarkers,
      loading,
      filters,
      hasFilters,
      showUpdateRadiusButton,
      zoomUpdated,
      centerUpdated,
      updateSearchRadius,
      goBack,
      clearFilters,
      resetView
    };
  }
};
</script>

<style scoped>
.map-view {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 2rem 0;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

/* Header */
.map-header {
  margin-bottom: 2rem;
}

h1 {
  margin: 0;
  font-size: 32px;
  font-weight: 600;
  color: #333;
}

/* Filtros aplicados */
.filters-applied {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.filters-title {
  margin: 0 0 0.75rem 0;
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.filter-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
}

.filter-tag {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-clear-filters {
  padding: 8px 16px;
  background: #f44336;
  color: white;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-clear-filters:hover {
  background: #d32f2f;
  transform: scale(1.05);
}


.map-container {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

#map {
  height: 85vh;
  width: 100%;
}


.map-controls-buttons {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.btn-back-map {
  background: white;
  border: 2px solid #333;
  color: #333;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-back-map:hover {
  background: #333;
  color: white;
  transform: translateX(-4px);
}

.btn-update-radius {
  background: white;
  border: 2px solid #667eea;
  color: #667eea;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-update-radius:hover {
  background: #667eea;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* Resultados */
.results-info {
  margin-top: 1.5rem;
}

.loading-text {
  text-align: center;
  padding: 1.5rem;
  background: white;
  border-radius: 12px;
  color: #666;
  font-size: 15px;
}

.results-count {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  background: white;
  border-radius: 12px;
  color: #333;
  font-size: 15px;
  font-weight: 500;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.count-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 16px;
}

.no-results {
  text-align: center;
  padding: 3rem 2rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.no-results p {
  font-size: 18px;
  color: #666;
  margin: 0 0 1rem 0;
}

.btn-reset {
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  font-size: 15px;
  transition: transform 0.2s;
}

.btn-reset:hover {
  transform: translateY(-2px);
}

/* Popup styles */
.popup-content {
  min-width: 250px;
  padding: 0.5rem;
}

.popup-icon {
  font-size: 48px;
  text-align: center;
  margin-bottom: 0.5rem;
}

.popup-content h3 {
  margin: 0 0 0.75rem 0;
  font-size: 17px;
  font-weight: 600;
  color: #333;
  line-height: 1.3;
}

.popup-location {
  margin: 0.5rem 0;
  font-size: 13px;
  color: #666;
}

.popup-description {
  margin: 0.75rem 0;
  font-size: 13px;
  color: #555;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.popup-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 1rem;
  padding-top: 0.75rem;
  border-top: 1px solid #f0f0f0;
}

.popup-rating {
  font-size: 14px;
  color: #ffa500;
  font-weight: 600;
}

.popup-link {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 8px 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  transition: transform 0.2s;
}

.popup-link:hover {
  transform: translateY(-2px);
}

@media (max-width: 768px) {
  .map-view {
    padding: 1rem 0;
  }

  h1 {
    font-size: 24px;
  }

  #map {
    height: 450px !important;
  }

  .filter-tags {
    gap: 0.5rem;
  }

  .filter-tag,
  .btn-clear-filters {
    font-size: 12px;
    padding: 6px 12px;
  }

  .btn-back-map,
  .btn-update-radius {
    font-size: 12px;
    padding: 8px 12px;
  }
}

@media (max-width: 480px) {
  h1 {
    font-size: 20px;
  }


  .popup-content {
    min-width: 200px;
  }
}
</style>
