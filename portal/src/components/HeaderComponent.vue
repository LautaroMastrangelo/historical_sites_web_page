<template>
  <header class="header">
    <div class="header-content">
      <div class="top-bar">
        <span class="hero-text">Hero</span>
        <div class="user-section">
          <RouterLink v-if="!user" to="/login" class="login-btn">
            Iniciar sesión
          </RouterLink>
          <div v-else class="user-menu">
            <div class="avatar-wrapper" @click="toggleMenu">
              <img
                :src="user.picture || '/default-avatar.png'"
                class="avatar"
                @error="setDefaultAvatar"
              />
              <span class="caret" :class="{ open: menuOpen }">▼</span>
            </div>
            <transition name="fade">
              <div v-if="menuOpen" class="dropdown">
                <RouterLink to="/profile" class="dropdown-item">Mi perfil</RouterLink>
                <RouterLink to="/my-reviews" class="dropdown-item">Mis reseñas</RouterLink>
                <button class="dropdown-item logout" @click="handleLogout">
                  Cerrar sesión
                </button>
              </div>
            </transition>
          </div>
        </div>
      </div>
      <h1>Ecos Ancestrales</h1>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { RouterLink, useRouter } from "vue-router";
import "../assets/header.css";

import { getUser, listenAuthChanges, logout } from "@/services/auth";

const router = useRouter();
const user = ref(null);
const menuOpen = ref(false);

function loadUser() {
  user.value = getUser();
}

onMounted(() => {
  loadUser();
  listenAuthChanges(loadUser);
});

function toggleMenu() {
  menuOpen.value = !menuOpen.value;
}

function handleLogout() {
  logout();
  menuOpen.value = false;
  router.push("/login");
}

function setDefaultAvatar(e) {
  e.target.src = "/default-avatar.png";
}
</script>
