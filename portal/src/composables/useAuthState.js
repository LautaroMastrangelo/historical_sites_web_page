import { ref } from 'vue';
import { getUser, isLoggedIn as checkLogin, listenAuthChanges } from '@/services/auth';


export function useAuthState() {
    const user = ref(getUser());
    const isLogged = ref(checkLogin());



    listenAuthChanges(() => {
        user.value = getUser();
        isLogged.value = checkLogin();
    });


    return {
        user,
        isLogged
    };
}