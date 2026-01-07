import { useApiRoutes } from "@/composables/useApiRoutes";

export function getUser() {
  const raw = localStorage.getItem("user");
  try {
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function isLoggedIn() {
  return !!localStorage.getItem("access_token");
}
export function getToken() {
  return localStorage.getItem("access_token");
}
export function emitAuthChange() {
  window.__authBus?.dispatchEvent(new Event("auth-changed"));
}

export function listenAuthChanges(handler) {
  window.__authBus?.addEventListener("auth-changed", handler);
}

export async function loginWithGoogle(credential) {
  try {
    const { loadRoutes, getRoute } = useApiRoutes();

    await loadRoutes();

    const url = getRoute("auth", "authenticate");

    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ credential }),
      credentials: "include",
    });

    const data = await res.json();
    return { ok: res.ok, data };

  } catch (e) {
    console.error("Error en loginWithGoogle:", e);
    return { ok: false, data: { message: "No se pudo conectar al servidor" } };
  }
}

export function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("user");
  emitAuthChange();
}
