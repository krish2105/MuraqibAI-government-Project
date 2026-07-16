"use client";

import { useEffect } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

/**
 * GSAP ScrollTrigger enhancements for the landing page:
 *  - a scrubbed top progress rail tied to full-page scroll
 *  - subtle parallax on elements marked [data-parallax]
 * All gated behind prefers-reduced-motion.
 */
export function ScrollStory() {
  useEffect(() => {
    if (typeof window === "undefined") return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    gsap.registerPlugin(ScrollTrigger);
    const ctx = gsap.context(() => {
      // Progress rail
      gsap.to("[data-scroll-rail]", {
        scaleX: 1,
        ease: "none",
        scrollTrigger: { trigger: document.body, start: "top top", end: "bottom bottom", scrub: 0.3 },
      });

      // Parallax drift
      gsap.utils.toArray<HTMLElement>("[data-parallax]").forEach((el) => {
        const depth = Number(el.dataset.parallax) || 0.15;
        gsap.fromTo(
          el,
          { y: 0 },
          {
            y: () => -window.innerHeight * depth,
            ease: "none",
            scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: true },
          }
        );
      });
    });

    return () => ctx.revert();
  }, []);

  return (
    <div className="pointer-events-none fixed inset-x-0 top-0 z-[60] h-0.5">
      <div
        data-scroll-rail
        className="h-full origin-left scale-x-0 bg-gradient-to-r from-teal to-sky-400"
      />
    </div>
  );
}
