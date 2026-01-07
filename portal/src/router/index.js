import { createRouter, createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import Listado from "../components/Listado.vue";
import MapView from "../views/MapView.vue";
import SiteDetail from "../views/SiteDetail.vue";
import LoginView from "../views/LoginView.vue";
import ProfileView from "../views/ProfileView.vue";
import MyReviewsView from "../views/MyReviewsView.vue";
import NotFoundView from "../views/NotFoundView.vue";
import ReviewDetail from "../components/ReviewDetail.vue";
import Maintenance from "../views/Maintenance.vue";

import { isLoggedIn } from "@/services/auth";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: "/", name: "home", component: HomeView },

    { path: "/list", name: "list", component: Listado },

    { path: "/map", name: "map", component: MapView },
  { path: "/sites/:id", name: "site-detail", component: SiteDetail },

    { path: "/sites/:siteId/reviews/:reviewId", name: "review-detail", component: ReviewDetail, props: true },

    { path: "/login", name: "login", component: LoginView },
  { path: "/maintenance", name: "maintenance", component: Maintenance },

    { path: "/profile", name: "profile", component: ProfileView, meta: { requiresAuth: true } },
    { path: "/my-reviews", name: "my-reviews", component: MyReviewsView, meta: { requiresAuth: true } },
    { path: "/:pathMatch(.*)*", name: "not-found", component: NotFoundView }
  ],
});

router.beforeEach((to, from, next) => {
  const logged = isLoggedIn();

  if (to.path === "/login" && logged)
    return next("/");

  if (to.meta.requiresAuth && !logged)
    return next({
      path: "/login",
      query: {
        message: "auth-required",
        redirect: to.fullPath,
      },
    });

  next();
});

export default router;
