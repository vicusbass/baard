export const calm = window.matchMedia('(prefers-reduced-motion: reduce)');

/** The same strong ease-out as his name in the hero. */
export const easeOut = 'cubic-bezier(0.16, 1, 0.3, 1)';

/**
 * Marks everything still below the screen with `data-waiting`, then calls `enter` once as each scrolls in.
 * `index` counts the ones that arrive together. `enter` removes the mark when it starts the animation.
 * Without this script, or with reduced motion, nothing is ever hidden.
 */
export function onEntrance(
  elements: Iterable<HTMLElement>,
  enter: (element: HTMLElement, index: number) => void,
) {
  if (calm.matches) return;
  const observer = new IntersectionObserver(
    (entries) => {
      entries
        .filter((entry) => entry.isIntersecting)
        .forEach(({ target }, index) => {
          observer.unobserve(target);
          enter(target as HTMLElement, index);
        });
    },
    { rootMargin: '0px 0px -12%' },
  );
  for (const element of elements) {
    if (element.getBoundingClientRect().top < window.innerHeight) continue;
    element.dataset.waiting = '';
    observer.observe(element);
  }
}
