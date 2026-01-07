<template>
  <div class="page-container">
    <h1>Mis reseñas</h1>
    <p v-if="user" class="user-alias">
      Reseñas de <strong>{{ user.name }}</strong>
    </p>
    <div v-if="reviewsList.length === 0" class="empty-state">
      <p>Aún no escribiste reseñas.</p>
    </div>
    <div v-else class="reviews-list">
      <div
        class="review-item"
        v-for="review in paginatedReviews"
        :key="review.id"
      >
        <h3 class="review-site">{{ review.site.name }}</h3>
        <div class="review-meta">
          <span class="rating">
            <span class="rating-dots">
              <span
                v-for="n in 5"
                :key="n"
                class="dot"
                :class="{ active: n <= review.rating }"
              ></span>
            </span>
            {{ review.rating }}/5
          </span>
          <span class="date">{{ formatDate(review.created_at) }}</span>
          <span class="status">{{ review.status }}</span>
        </div>
        <p class="review-body">{{ review.content }}</p>
      </div>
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
    </div>
    <BackHomeButton />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getUser } from "@/services/auth";
import BackHomeButton from "@/components/BackHomeButton.vue";
import { usePagination } from "@/composables/usePagination";
import "@/assets/profile.css";
import "@/assets/pagination.css";
import { useReviews } from "@/composables/useReviews";

const { reviewsList, fetchUserReviews, loading } = useReviews();

const user = ref(getUser());

onMounted(() => {
  fetchUserReviews(user.value.id);
});

function formatDate(dateString) {
  const d = new Date(dateString);
  return d.toLocaleString("es-AR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });
}

const {
  page,
  totalPages,
  paginatedItems: paginatedReviews,
  paginationList,
  nextPage,
  prevPage,
  goToPage
} = usePagination(reviewsList, 25);
</script>