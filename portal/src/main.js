import 'leaflet/dist/leaflet.css';

import { Icon } from 'leaflet';

import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';


Icon.Default.mergeOptions({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
});

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import api from './api/axios'
const app = createApp(App);

app.config.globalProperties.$api = api;
app.provide("api", api);

const authEvent = new EventTarget();
app.config.globalProperties.$authEvent = authEvent;

window.__authBus = authEvent;

app.use(router);

app.mount('#app');
