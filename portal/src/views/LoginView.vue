<template>
  <div class="flex flex-col items-center justify-center min-h-screen page-wrapper">
    <div
      v-if="authRequired"
      class="alert"
    >
      Debés iniciar sesión para continuar.
    </div>
    <div class="login-card">
      <h2 class="card-title">Iniciar sesión con Google</h2>
      <p class="card-sub">Accede con tu cuenta Google para continuar</p>
      <div class="gsi-wrapper">
        <div id="g_id_signin" class="gsi-container"></div>
      </div>
      <div class="home-link-wrapper">
        <BackHomeButton />
      </div>
    </div>
  </div>
</template>

<script setup>
import "../assets/login.css";
import { onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import BackHomeButton from "@/components/BackHomeButton.vue";

import { loginWithGoogle, emitAuthChange } from "@/services/auth";

const route = useRoute();
const router = useRouter();

const authRequired = route.query.message === "auth-required";
const redirectTo = route.query.redirect || "/";

onMounted(() => {
  window.handleCredentialResponse = async (response) => {
    const { ok, data } = await loginWithGoogle(response.credential);

    if (ok) {
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("user", JSON.stringify(data.user));

      emitAuthChange();
      router.push(redirectTo);
    } else {
      alert(data.message || "Error al iniciar sesión con Google");
    }
  };

  const script = document.createElement("script");
  script.src = "https://accounts.google.com/gsi/client";
  script.async = true;
  script.defer = true;
  script.onload = () => {
    google.accounts.id.initialize({
      client_id:
        "658643363520-u9ecsctba4inp8blb5qai4mafo4ikk3r.apps.googleusercontent.com",
      callback: window.handleCredentialResponse,
    });

    google.accounts.id.renderButton(
      document.getElementById("g_id_signin"),
      { theme: "outline", size: "large" }
    );
  };

  document.head.appendChild(script);
});
</script>