<template>
  <div class="profile-page">
    <div class="profile-card">
      <img
        :src="user?.picture || '/default-avatar.png'"
        class="profile-avatar"
        @error="setDefaultAvatar"
      />
      <h2 class="profile-name">{{ user?.name }}</h2>
      <p class="profile-email">{{ user?.email }}</p>
    </div>
    <div class="page-container">
      <BackHomeButton />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getUser } from "@/services/auth";
import "@/assets/profile.css";
import BackHomeButton from "@/components/BackHomeButton.vue";

const router = useRouter();
const user = ref(null);

onMounted(() => {
  const u = getUser();

  if (!u) {
    router.push("/login");
    return;
  }

  user.value = u;
});

function setDefaultAvatar(e) {
  e.target.src = "/default-avatar.png";
}
</script>