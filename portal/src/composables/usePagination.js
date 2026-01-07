import { ref, computed } from "vue";

export function usePagination(items, perPage = 5) {
  const page = ref(1);

  const totalPages = computed(() =>
    Math.ceil(items.value.length / perPage)
  );

  const paginatedItems = computed(() => {
    const start = (page.value - 1) * perPage;
    return items.value.slice(start, start + perPage);
  });

  const nextPage = () => {
    if (page.value < totalPages.value) page.value++;
  };

  const prevPage = () => {
    if (page.value > 1) page.value--;
  };

  const goToPage = (n) => {
    page.value = n;
  };

  const paginationList = computed(() => {
    const pages = [];
    const total = totalPages.value;
    const current = page.value;

    const push = (number, label = number, dots = false) => {
      pages.push({
        number,
        label,
        dots,
        key: `${label}-${number}-${dots}`,
      });
    };

    if (total <= 7) {
      for (let i = 1; i <= total; i++) push(i);
      return pages;
    }

    push(1);
    push(2);

    if (current > 4) push(null, "…", true);

    const start = Math.max(3, current - 1);
    const end = Math.min(total - 2, current + 1);

    for (let i = start; i <= end; i++) push(i);

    if (current < total - 3) push(null, "…", true);

    push(total - 1);
    push(total);

    return pages;
  });

  return {
    page,
    totalPages,
    paginatedItems,
    paginationList,
    nextPage,
    prevPage,
    goToPage,
  };
}
