import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import { useSites } from './useSites';
import { useFavorites } from '@/composables/useFavorites';
import { useReviews } from './useReviews';

const { getAverageRating } = useReviews();
const { is_favorite } = useFavorites();

export function useHomeSections() {
    const { allSites, fetchSites } = useSites();

    const section0 = ref(null);
    const section1 = ref(null);
    const section2 = ref(null);
    const section3 = ref(null);

    const loadingSection0 = ref(false);
    const loadingSection1 = ref(false);
    const loadingSection2 = ref(false);
    const loadingSection3 = ref(false);

    const section0Loaded = ref(false);
    const section1Loaded = ref(false);
    const section2Loaded = ref(false);
    const section3Loaded = ref(false);

    let observer = null;

    async function loadSection(sectionNumber) {
        if (sectionNumber === 0 && !section0Loaded.value) {
            loadingSection0.value = true;
            await fetchSites();
            section0Loaded.value = true;
            loadingSection0.value = false;
        } else if (sectionNumber === 1 && !section1Loaded.value) {
            loadingSection1.value = true;
            await fetchSites();
            section1Loaded.value = true;
            loadingSection1.value = false;
        } else if (sectionNumber === 2 && !section2Loaded.value) {
            loadingSection2.value = true;
            await fetchSites();
            section2Loaded.value = true;
            loadingSection2.value = false;
        } else if (sectionNumber === 3 && !section3Loaded.value) {
            loadingSection3.value = true;
            await fetchSites();
            section3Loaded.value = true;
            loadingSection3.value = false;
        }
    }

    function createObserver() {
        if (observer) return;
        observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        if (entry.target === section0.value) {
                            loadSection(0);
                            observer.unobserve(entry.target);
                        } else if (entry.target === section1.value) {
                            loadSection(1);
                            observer.unobserve(entry.target);
                        } else if (entry.target === section2.value) {
                            loadSection(2);
                            observer.unobserve(entry.target);
                        } else if (entry.target === section3.value) {
                            loadSection(3);
                            observer.unobserve(entry.target);
                        }
                    }
                });
            },
            { rootMargin: '200px', threshold: 0.1 }
        );
    }

    function observeSections() {
        if (!observer) createObserver();

        if (section0.value) observer.observe(section0.value);
        if (section1.value) observer.observe(section1.value);
        if (section2.value) observer.observe(section2.value);
        if (section3.value) observer.observe(section3.value);
    }

    onMounted(() => {
        createObserver();
        observeSections();
    });

    onBeforeUnmount(() => {
        if (observer) observer.disconnect();
        observer = null;
    });


    const favoritos = computed(() => {
        if (!section0Loaded.value) return [];
        return [...allSites.value].filter(site => is_favorite(site.id)).slice(0, 8);
    });

    const masVisitados = computed(() => {
        if (!section1Loaded.value) return [];
        return [...allSites.value]
            .sort((a, b) => (b.visits || 0) - (a.visits || 0))
            .slice(0, 8);
    });

    const mejorPuntuados = computed(() => {
        if (!section2Loaded.value) return [];

        return [...allSites.value]
            .map(site => {
                let average =  0;

                const fromReviews = getAverageRating(site.id);
                if (fromReviews > 0) {
                    average = fromReviews;
                }

                return { ...site, _avg: average };
            })
            .sort((a, b) => b._avg - a._avg)
            .slice(0, 8);
    });
    

    const recienteAgregados = computed(() => {
        if (!section3Loaded.value) return [];

        const hoy = new Date();
        const unMesAtras = new Date(hoy.getTime() - 30 * 24 * 60 * 60 * 1000);

        return [...allSites.value]
            .filter(site => {
                const fechaSite = new Date(site.inserted_at || 0);
                return fechaSite >= unMesAtras && fechaSite <= hoy;
            })
            .sort((a, b) => new Date(a.inserted_at) - new Date(b.inserted_at))
            .slice(0, 8);
    });

    return {
        section0,
        section1,
        section2,
        section3,

        loadingSection0,
        loadingSection1,
        loadingSection2,
        loadingSection3,

        section0Loaded,
        section1Loaded,
        section2Loaded,
        section3Loaded,

        favoritos,
        masVisitados,
        mejorPuntuados,
        recienteAgregados,

        loadSection
    };
}
