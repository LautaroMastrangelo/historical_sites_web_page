<template>
  <div class="maintenance-container">
    <div class="maintenance-content">
      <div class="icon-wrapper">
        <svg class="maintenance-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      
      <h1 class="main-title">Sitio en Mantenimiento</h1>
      
      <div class="message-box">
        <div v-if="htmlContent" v-html="htmlContent" class="html-message"></div>
        <p v-else class="main-message">
          {{ payload?.message || 'Estamos realizando mejoras en nuestro sistema para brindarte una mejor experiencia.' }}
        </p>
        <p v-if="payload?.info" class="info-message">{{ payload.info }}</p>
      </div>
      
      <div class="status-indicator">
        <div class="pulse"></div>
        <span>Trabajando en ello...</span>
      </div>
      
      <p class="footer-text">
        Por favor, intente nuevamente más tarde.<br>
        Gracias por su paciencia.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';

function sanitize(html = '') {
  if (!html) return '';
  let s = html.replace(/<script[\s\S]*?>[\s\S]*?<\/script>/gi, '');
  s = s.replace(/on\w+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi, '');
  return s;
}

const raw = ref(null);
try {
  const rawJson = sessionStorage.getItem('maintenancePayload');
  if (rawJson) raw.value = JSON.parse(rawJson);
} catch (e) {
  raw.value = null;
}

const payload = raw;

const htmlContent = computed(() => {
  if (!payload?.value) return '';
  const h = payload.value.html || payload.value.message_html || payload.value.html_snippet || null;
  if (h) return sanitize(h);
  return '';
});
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.maintenance-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 2rem;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}

.maintenance-content {
  background: white;
  border-radius: 24px;
  padding: 4rem 3rem;
  max-width: 600px;
  width: 100%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  text-align: center;
  animation: slideUp 0.6s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.icon-wrapper {
  margin-bottom: 2rem;
}

.maintenance-icon {
  width: 80px;
  height: 80px;
  color: #667eea;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}

.main-title {
  font-size: 2.5rem;
  color: #1a202c;
  margin-bottom: 1.5rem;
  font-weight: 700;
  letter-spacing: -0.5px;
}

.message-box {
  background: #f7fafc;
  border-radius: 16px;
  padding: 2rem;
  margin-bottom: 2rem;
  border: 1px solid #e2e8f0;
}

.main-message {
  font-size: 1.125rem;
  color: #4a5568;
  line-height: 1.7;
  margin: 0;
}

.info-message {
  font-size: 1rem;
  color: #718096;
  margin-top: 1rem;
  line-height: 1.6;
}

.html-message {
  font-size: 1.125rem;
  color: #4a5568;
  line-height: 1.7;
}

.html-message :deep(h2) {
  font-size: 1.5rem;
  color: #2d3748;
  margin-bottom: 0.75rem;
}

.html-message :deep(p) {
  margin-bottom: 0.5rem;
}

.status-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 2rem;
  font-size: 0.95rem;
  color: #667eea;
  font-weight: 500;
}

.pulse {
  width: 12px;
  height: 12px;
  background: #667eea;
  border-radius: 50%;
  position: relative;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.5;
    transform: scale(1.2);
  }
}

.pulse::before {
  content: '';
  position: absolute;
  width: 100%;
  height: 100%;
  background: inherit;
  border-radius: inherit;
  animation: ripple 2s ease-out infinite;
}

@keyframes ripple {
  0% {
    transform: scale(1);
    opacity: 1;
  }
  100% {
    transform: scale(2.5);
    opacity: 0;
  }
}

.footer-text {
  font-size: 1rem;
  color: #a0aec0;
  line-height: 1.6;
  margin: 0;
}

/* Responsive */
@media (max-width: 640px) {
  .maintenance-content {
    padding: 3rem 2rem;
  }
  
  .main-title {
    font-size: 2rem;
  }
  
  .maintenance-icon {
    width: 60px;
    height: 60px;
  }
  
  .main-message {
    font-size: 1rem;
  }
}
</style>