<template>
  <div class="not-found">
    <h1>404</h1>
    <p>La página que buscás no existe.</p>
    <BackHomeButton />
  </div>
</template>

<script setup>
import BackHomeButton from "@/components/BackHomeButton.vue";

</script>

<style scoped>
.not-found {
  text-align: center;
  padding: 3rem;
}
h1 {
  font-size: 4rem;
  margin-bottom: 1rem;
}
</style>