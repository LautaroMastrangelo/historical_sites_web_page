<template>
  <div class="review-detail-container">
    <!-- Header con navegación -->
    <header class="detail-header">
      <button @click="goBack" class="btn-back">
        <i class="fas fa-arrow-left"></i>
        <span>Volver</span>
      </button>
      
      <div class="breadcrumb" v-if="currentReview">
        <span class="breadcrumb-item">{{ currentReview.site_name }}</span>
        <i class="fas fa-chevron-right"></i>
        <span class="breadcrumb-item active">Reseña #{{ currentReviewId }}</span>
      </div>
    </header>

    <!-- Loading state -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Cargando detalles de la reseña...</p>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="error-state">
      <div class="error-icon">
        <i class="fas fa-exclamation-triangle"></i>
      </div>
      <h3>Error al cargar la reseña</h3>
      <p>{{ error }}</p>
      <button @click="retry" class="btn btn-primary">
        <i class="fas fa-redo"></i>
        Reintentar
      </button>
    </div>

    <!-- Review content -->
    <main v-else-if="currentReview" class="review-content">
      <!-- Review header -->
      <div class="review-header">
        <div class="site-info">
          <h1>{{ currentReview.site_name }}</h1>
          <router-link :to="`/sites/${currentReview.site_id}`" class="site-link">
            <i class="fas fa-external-link-alt"></i>
            Ver sitio completo
          </router-link>
        </div>
        
        <div class="review-actions" v-if="canDelete">
          <span class="owner-badge">
            <i class="fas fa-crown"></i>
            Tu reseña
          </span>
          <button 
            @click="confirmDelete" 
            class="btn btn-danger"
            :disabled="deleting"
            :class="{ loading: deleting }"
          >
            <i class="fas fa-trash" v-if="!deleting"></i>
            <div class="spinner-sm" v-else></div>
            {{ deleting ? 'Eliminando...' : 'Eliminar' }}
          </button>
        </div>
      </div>

      <!-- Review card -->
      <article class="review-card">
        <!-- User section -->
        <section class="user-section">
          <div class="user-avatar">
            <i class="fas fa-user"></i>
          </div>
          <div class="user-info">
            <h3 class="user-name">{{ currentReview.user_email }}</h3>
            <time class="review-date" :datetime="currentReview.created_at">
              {{ formatDate(currentReview.created_at) }}
            </time>
          </div>
        </section>

        <!-- Rating section -->
        <section class="rating-section">
          <div class="rating-display">
            <div class="stars-container">
              <div class="stars" role="img" :aria-label="`Calificación: ${currentReview.rating} de 5 estrellas`">
                <span 
                  v-for="i in 5" 
                  :key="i" 
                  class="star"
                  :class="getStarClass(currentReview.rating, i)"
                >
                  ★
                </span>
              </div>
              <span class="rating-number">{{ currentReview.rating }}/5</span>
            </div>
            <div class="rating-label">{{ getRatingText(currentReview.rating) }}</div>
          </div>
        </section>

        <!-- Content section -->
        <section class="content-section">
          <h4 class="section-title">
            <i class="fas fa-comment"></i>
            Comentario
          </h4>
          <div class="content-wrapper">
            <blockquote class="review-text">
              {{ currentReview.content }}
            </blockquote>
          </div>
        </section>

        <!-- Metadata section -->
        <section class="metadata-section">
          <div class="metadata-grid">
            <div class="metadata-item">
              <div class="metadata-label">
                <i class="fas fa-map-marker-alt"></i>
                Sitio
              </div>
              <router-link :to="`/sites/${currentReview.site_id}`" class="metadata-value link">
                {{ currentReview.site_name }}
              </router-link>
            </div>
            <div class="metadata-item">
              <div class="metadata-label">
                <i class="fas fa-calendar"></i>
                Fecha
              </div>
              <div class="metadata-value">{{ formatShortDate(currentReview.created_at) }}</div>
            </div>
            <div class="metadata-item">
              <div class="metadata-label">
                <i class="fas fa-hashtag"></i>
                ID de reseña
              </div>
              <div class="metadata-value">#{{ currentReviewId }}</div>
            </div>
          </div>
        </section>
      </article>
    </main>

    <!-- Not found state -->
    <div v-else class="not-found-state">
      <div class="not-found-icon">
        <i class="fas fa-search"></i>
      </div>
      <h3>Reseña no encontrada</h3>
      <p>La reseña que buscas no existe o ha sido eliminada.</p>
      <button @click="goBack" class="btn btn-primary">
        <i class="fas fa-arrow-left"></i>
        Regresar
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useReviews } from '@/composables/useReviews';
import { getUser } from '@/services/auth';
import Swal from 'sweetalert2';

const props = defineProps({
  siteId: { type: [Number, String] },
  reviewId: { type: [Number, String] }
});

const route = useRoute();
const router = useRouter();

const currentSiteId = computed(() => props.siteId || route.params.siteId);
const currentReviewId = computed(() => props.reviewId || route.params.reviewId);

const { 
  currentReview, 
  loading, 
  error, 
  loadReviewById, 
  deleteReview, 
  isOwnReview 
} = useReviews();

const deleting = ref(false);

const canDelete = computed(() => {
  const user = getUser();
  return user && currentReview.value && isOwnReview(currentReview.value, user.id);
});

onMounted(() => {
  loadReview();
});

async function loadReview() {
  try {
    await loadReviewById(currentSiteId.value, currentReviewId.value);
  } catch (e) {
    console.error('Error loading review:', e);
  }
}

function retry() {
  loadReview();
}

function goBack() {
  if (window.history.length > 1) {
    router.back();
  } else {
    router.push(`/sites/${currentSiteId.value}`);
  }
}

async function confirmDelete() {
  const result = await Swal.fire({
    title: '¿Eliminar reseña?',
    text: 'Esta acción no se puede deshacer. La reseña se eliminará permanentemente.',
    icon: 'warning',
    showCancelButton: true,
    confirmButtonColor: '#dc3545',
    cancelButtonColor: '#6c757d',
    confirmButtonText: 'Sí, eliminar',
    cancelButtonText: 'Cancelar',
    reverseButtons: true
  });

  if (result.isConfirmed) {
    await performDelete();
  }
}

async function performDelete() {
  deleting.value = true;
  
  try {
    await deleteReview(currentSiteId.value, currentReviewId.value);
    
    await Swal.fire({
      title: '¡Eliminada!',
      text: 'Tu reseña ha sido eliminada exitosamente.',
      icon: 'success',
      timer: 2000,
      showConfirmButton: false
    });

    setTimeout(() => {
      router.push(`/sites/${currentSiteId.value}`);
    }, 1000);

  } catch (err) {
    console.error('Error deleting review:', err);
    
    Swal.fire({
      title: 'Error',
      text: err.message || 'No se pudo eliminar la reseña. Inténtalo de nuevo.',
      icon: 'error',
      confirmButtonText: 'Entendido'
    });
  } finally {
    deleting.value = false;
  }
}

function formatDate(dateString) {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('es-ES', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

function formatShortDate(dateString) {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('es-ES', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  });
}

function getRatingText(rating) {
  if (rating >= 4.5) return 'Excelente';
  if (rating >= 3.5) return 'Muy bueno';
  if (rating >= 2.5) return 'Bueno';
  if (rating >= 1.5) return 'Regular';
  return 'Malo';
}

function getStarClass(rating, position) {
  if (rating >= position) return 'filled';
  if (rating >= position - 0.5) return 'half';
  return 'empty';
}
</script>

<style scoped>
.review-detail-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e5e7eb;
}

.btn-back {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 10px 16px;
  color: #475569;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.2s;
  cursor: pointer;
}

.btn-back:hover {
  background: #e2e8f0;
  color: #334155;
  transform: translateX(-2px);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #64748b;
  font-size: 14px;
}

.breadcrumb-item.active {
  color: #1e293b;
  font-weight: 600;
}

.loading-state, .error-state, .not-found-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top: 3px solid #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

.spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-icon, .not-found-icon {
  font-size: 48px;
  color: #ef4444;
  margin-bottom: 16px;
}

.not-found-icon {
  color: #6b7280;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
}

.site-info h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 700;
}

.site-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: rgba(255,255,255,0.9);
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s;
}

.site-link:hover {
  color: white;
}

.review-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.owner-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(255,255,255,0.2);
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.review-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
  border: 1px solid #f1f5f9;
  overflow: hidden;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  border-bottom: 1px solid #f1f5f9;
}

.user-avatar {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
}

.user-name {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
}

.review-date {
  color: #64748b;
  font-size: 14px;
}

.rating-section {
  padding: 24px;
  border-bottom: 1px solid #f1f5f9;
  background: #fafbfc;
}

.rating-display {
  text-align: center;
}

.stars-container {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 8px;
}

.stars {
  display: flex;
  gap: 4px;
}

.star {
  font-size: 28px;
  color: #e2e8f0;
  transition: all 0.2s;
}

.star.filled {
  color: #fbbf24;
  text-shadow: 0 0 8px rgba(251, 191, 36, 0.3);
}

.star.half {
  background: linear-gradient(90deg, #fbbf24 50%, #e2e8f0 50%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.rating-number {
  font-size: 20px;
  font-weight: 700;
  color: #1e293b;
}

.rating-label {
  font-size: 16px;
  font-weight: 600;
  color: #667eea;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.content-section {
  padding: 24px;
  border-bottom: 1px solid #f1f5f9;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #374151;
}

.review-text {
  margin: 0;
  padding: 20px;
  background: #f8fafc;
  border-left: 4px solid #667eea;
  border-radius: 0 8px 8px 0;
  font-style: italic;
  line-height: 1.6;
  color: #1e293b;
  position: relative;
}

.review-text::before {
  content: '"';
  position: absolute;
  top: -10px;
  left: 8px;
  font-size: 60px;
  color: #667eea;
  opacity: 0.3;
  font-family: serif;
}

.metadata-section {
  padding: 24px;
}

.metadata-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.metadata-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.metadata-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.metadata-value {
  font-size: 14px;
  color: #1e293b;
  font-weight: 500;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 14px;
  justify-content: center;
  min-width: 120px;
}

.btn-primary {
  background: #3b82f6;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #2563eb;
  transform: translateY(-1px);
}

.btn-danger {
  background: #ef4444;
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background: #dc2626;
  transform: translateY(-1px);
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.btn.loading {
  pointer-events: none;
}

.link {
  color: #3b82f6;
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s;
}

.link:hover {
  color: #2563eb;
  text-decoration: underline;
}

@media (max-width: 768px) {
  .review-detail-container {
    padding: 16px;
  }

  .detail-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .review-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  .review-actions {
    align-self: stretch;
    justify-content: center;
  }

  .metadata-grid {
    grid-template-columns: 1fr;
  }

  .stars-container {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
