// Guided tours (projects/ecosystem/<tour>/, built by _examples/tours/build.py). A tour is a diagram and
// a list of steps; each step names the parts of the diagram it lights up (data-parts) and the links that
// carry something (data-links). With JavaScript one step is shown at a time, with Previous, Next, a button
// per step and Play, which moves on by itself while the tour is on screen. Without JavaScript every step is
// listed. Under prefers-reduced-motion nothing moves by itself and the links do not flow.
(() => {
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll("[data-tour]").forEach((tour) => {
    const steps = Array.from(tour.querySelectorAll(".tour-step"));
    const stage = tour.querySelector(".tour-stage");
    const controls = tour.querySelector(".tour-controls");
    if (!steps.length || !stage || !controls) {
      return;
    }
    const parts = Array.from(stage.querySelectorAll("[data-part]"));
    const links = Array.from(stage.querySelectorAll("[data-link]"));
    const dots = controls.querySelector(".tour-dots");
    const prev = controls.querySelector("[data-prev]");
    const next = controls.querySelector("[data-next]");
    const play = controls.querySelector("[data-play-tour]");
    const status = controls.querySelector(".tour-status");
    const seconds = Number(tour.dataset.seconds || 9);
    let current = 0;
    let timer = null;
    let onScreen = false;

    const buttons = steps.map((step, i) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "tour-dot";
      button.textContent = String(i + 1);
      const title = step.querySelector("h3");
      button.setAttribute("aria-label", `Step ${i + 1}: ${title ? title.textContent.replace(/^\d+\.\s*/, "") : ""}`);
      button.addEventListener("click", () => {
        stop();
        show(i, true);
      });
      dots.append(button);
      return button;
    });

    function show(index, focus) {
      current = (index + steps.length) % steps.length;
      const step = steps[current];
      const on = new Set((step.dataset.parts || "").split(/\s+/).filter(Boolean));
      const flowing = new Set((step.dataset.links || "").split(/\s+/).filter(Boolean));
      steps.forEach((s, i) => {
        s.hidden = i !== current;
      });
      buttons.forEach((b, i) => {
        if (i === current) {
          b.setAttribute("aria-current", "step");
        } else {
          b.removeAttribute("aria-current");
        }
      });
      parts.forEach((p) => p.classList.toggle("is-on", on.has(p.dataset.part)));
      links.forEach((l) => l.classList.toggle("is-on", flowing.has(l.dataset.link)));
      stage.classList.add("has-step");
      status.textContent = `Step ${current + 1} of ${steps.length}`;
      if (focus) {
        const title = step.querySelector("h3");
        if (title) {
          title.tabIndex = -1;
          title.focus({ preventScroll: true });
        }
      }
    }

    function tick() {
      if (onScreen) {
        show(current + 1, false);
      }
    }

    function start() {
      timer = window.setInterval(tick, seconds * 1000);
      play.setAttribute("aria-pressed", "true");
      play.textContent = "Pause the tour";
    }

    function stop() {
      if (timer) {
        window.clearInterval(timer);
        timer = null;
      }
      play.setAttribute("aria-pressed", "false");
      play.textContent = "Play the tour";
    }

    prev.addEventListener("click", () => {
      stop();
      show(current - 1, true);
    });
    next.addEventListener("click", () => {
      stop();
      show(current + 1, true);
    });
    play.addEventListener("click", () => {
      if (timer) {
        stop();
      } else {
        start();
      }
    });
    tour.addEventListener("keydown", (event) => {
      if (event.target.closest("pre, a, input, textarea")) {
        return;
      }
      if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
        stop();
        show(current + (event.key === "ArrowRight" ? 1 : -1), true);
      }
    });

    if (still) {
      play.hidden = true;
    } else if ("IntersectionObserver" in window) {
      new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          onScreen = entry.isIntersecting;
          stage.classList.toggle("is-playing", onScreen);
        });
      }, { threshold: 0.25 }).observe(stage);
    }

    controls.hidden = false;
    tour.classList.add("is-stepped");
    show(0, false);
  });
})();
