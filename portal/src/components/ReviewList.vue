<template>
  <div class="reviews-component">
    <div class="reviews-header">
      <p v-if="total > 0">{{ total }} reseñas</p>
      <button class="toggle-btn" @click="handleWriteClick">
        {{ showForm ? 'Cancelar' : 'Escribir reseña' }}
      </button>
    </div>

    <!-- Notificación local -->
    <div v-if="notification.visible" :class="['notification', notification.type]" role="status" aria-live="polite">
      <div class="notification-body">{{ notification.message }}</div>
      <button class="notification-close" @click="hideNotification">×</button>
    </div>

    <!-- FORMULARIO -->
    <div v-if="showForm" class="form-box">
      <h3>Nueva reseña</h3>

      <label>Calificación</label>
      <div class="rating-select">
        <span
          v-for="n in 5"
          :key="n"
          class="star"
          :class="{ active: newRating >= n }"
          @click="newRating = n"
        >★</span>
      </div>

      <label>Comentario</label>
      <textarea
        v-model="newComment"
        placeholder="Cuenta tu experiencia..."
        minlength="10"
      ></textarea>

      <div class="form-actions">
        <button @click="submitReview" :disabled="!canSubmit">Publicar reseña</button>
        <button @click="resetForm" class="secondary">Limpiar</button>
      </div>
    </div>

    <!-- LISTA DE RESEÑAS -->
    <div class="reviews-list">
      <div v-for="review in paginatedReviews" :key="review.id" class="review-card">
        <router-link :to="getReviewLink(siteId, review.id)" class="review-link">
          <div class="stars">
            <span v-for="n in 5" :key="n">
              {{ n <= review.rating ? "★" : "☆" }}
            </span>
            <span class="score">({{ review.rating }}/5)</span>
          </div>

          <p class="author">{{ review.user_email }}</p>
          <p class="date">{{ formatDate(review.created_at) }}</p>
          <p class="comment">{{ review.content }}</p>
          <p class="id">ID: {{ review.id }}</p>
        </router-link>
      </div>
    </div>
  </div>
  <Teleport to="body">
  <div v-if="showLoginAlert" class="modal-overlay" @click="closeAlert">
    <div class="modal-alert" @click.stop>
      <div class="alert-icon">⚠️</div>
      <h3 class="alert-title">Inicia sesión</h3>
      <p class="alert-message">Debes iniciar sesión para publicar una reseña</p>
      <div class="alert-actions">
        <button @click="closeAlert" class="btn-cancel">Cancelar</button>
        <button @click="goToLogin" class="btn-confirm">Ir a Login</button>
      </div>
    </div>
  </div>
  </Teleport>
  <div class="pagination">
        <button @click="prevPage" :disabled="page === 1">Anterior</button>
        <div class="pages">
          <span
            v-for="item in paginationList"
            :key="item.key"
            class="page-number"
            :class="{ active: item.number === page, dots: item.dots }"
            @click="!item.dots && goToPage(item.number)"
          >
            {{ item.label }}
          </span>
        </div>
        <button @click="nextPage" :disabled="page === totalPages">Siguiente</button>
    </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { useReviews } from "@/composables/useReviews";
import { useApiRoutes } from "@/composables/useApiRoutes";
import { useRouter, useRoute } from 'vue-router';
import { isLoggedIn, getUser } from '@/services/auth';
import { usePagination } from "@/composables/usePagination";
import '@/assets/reviews.css';
import '@/assets/pagination.css';

const props = defineProps({
  siteId: {
    type: [Number, String],
    required: true
  }
});

const router = useRouter();
const route = useRoute();
const { getRoutePattern } = useApiRoutes();

const {
  loadReviewsForSite,
  getReviewsForSite,  
  getTotalForSite,     
  createReview,
} = useReviews();

const reviewsList = computed(() => getReviewsForSite(props.siteId));
const total = computed(() => getTotalForSite(props.siteId));

const {
  page,
  totalPages,
  paginatedItems: paginatedReviews,
  paginationList,
  nextPage,
  prevPage,
  goToPage
} = usePagination(reviewsList, 25);

function getReviewLink(siteId, reviewId) {
  return `/sites/${siteId}/reviews/${reviewId}`;
}

const showForm = ref(false);
const newRating = ref(0);
const newComment = ref("");

const showLoginAlert = ref(false);

const notification = ref({ visible: false, message: '', type: 'success' });
let notifyTimer = null;

function showNotification(message, type = 'success', timeout = 4500) {
  if (notifyTimer) { clearTimeout(notifyTimer); notifyTimer = null; }
  notification.value.message = message;
  notification.value.type = type === 'error' ? 'error' : 'success';
  notification.value.visible = true;
  notifyTimer = setTimeout(() => {
    notification.value.visible = false;
    notifyTimer = null;
  }, timeout);
}

function hideNotification() {
  if (notifyTimer) { clearTimeout(notifyTimer); notifyTimer = null; }
  notification.value.visible = false;
}


watch(() => props.siteId, async (newSiteId) => {
  if (newSiteId) {
    await loadReviewsForSite(newSiteId);
  }
}, { immediate: true });

const canSubmit = computed(() => {
  return newRating.value > 0 && newComment.value.length >= 10;
});

async function submitReview() {
  if (!canSubmit.value) return;
  if (isLoggedIn() === false) {
    showLoginAlert.value = true;
    return;
  }
  try {
    const data = await createReview(props.siteId, {
      rating: newRating.value,
      content: newComment.value,
    });

    if (data && data.message) {
      showNotification(data.message, 'success');
    } else if (data && data.status) {
      showNotification(`Reseña: ${data.status}`, 'success');
    }

    await loadReviewsForSite(props.siteId);
    resetForm();
    showForm.value = false;
  } catch (err) {
    console.error('submitReview error:', err);
    showNotification(err.message || 'No se pudo crear la reseña.', 'error');
  }
}

function closeAlert() {
  showLoginAlert.value = false;
}

function goToLogin() {
  showLoginAlert.value = false;
  const current = route.fullPath || '/';
  const hasQuery = current.includes('?');
  const redirectWithOpen = `${current}${hasQuery ? '&' : '?'}openReview=1`;
  router.push({ name: 'login', query: { redirect: redirectWithOpen } });
}

onMounted(() => {
  if (route.query && route.query.openReview === '1') {
    showForm.value = true;
    const newQuery = { ...route.query };
    delete newQuery.openReview;
    router.replace({ path: route.path, query: newQuery }).catch(() => {});
  }
});

function resetForm() {
  newRating.value = 0;
  newComment.value = "";
}

const formatDate = (date) =>
  new Date(date).toLocaleDateString("es-AR", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });

function handleWriteClick() {
  const user = getUser();
  if (!user) {
    router.push({ name: 'login', query: { redirect: route.fullPath, provider: 'google' } });
    return;
  }
  showForm.value = !showForm.value;
}
</script>