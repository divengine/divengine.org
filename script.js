const revealElements = document.querySelectorAll("[data-reveal]");

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(
    (entries, observerInstance) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observerInstance.unobserve(entry.target);
        }
      });
    },
    {
      threshold: 0.2,
    }
  );

  revealElements.forEach((el, index) => {
    if (!el.style.getPropertyValue("--delay")) {
      // A short ripple among neighbours: the delay used to grow with the element's place on the page, so
      // the sections near the end (Studio, Mentor) appeared seconds after they were scrolled into view.
      el.style.setProperty("--delay", `${(index % 4) * 0.08}s`);
    }
    observer.observe(el);
  });
} else {
  revealElements.forEach((el) => el.classList.add("is-visible"));
}

const slideshow = document.querySelector(".hero-slideshow");

if (slideshow) {
  const slides = Array.from(slideshow.querySelectorAll(".slide"));
  const dots = Array.from(slideshow.querySelectorAll(".slide-dot"));
  const prevButton = slideshow.querySelector("[data-slide='prev']");
  const nextButton = slideshow.querySelector("[data-slide='next']");
  let current = 0;
  let timerId = null;

  const setActiveSlide = (index) => {
    slides[current].classList.remove("is-active");
    slides[current].setAttribute("aria-hidden", "true");
    if (dots[current]) {
      dots[current].classList.remove("is-active");
    }

    current = (index + slides.length) % slides.length;

    slides[current].classList.add("is-active");
    slides[current].setAttribute("aria-hidden", "false");
    if (dots[current]) {
      dots[current].classList.add("is-active");
    }
  };

  // It moves on by itself only when nothing asks it to wait: the Pause button, the mouse or the keyboard
  // focus on it, a hidden tab, or a system that asks for reduced motion.
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const pauseButton = slideshow.querySelector("[data-slide='pause']");
  let paused = reducedMotion.matches;
  let held = false;

  const stopTimer = () => {
    clearInterval(timerId);
    timerId = null;
  };

  const startTimer = () => {
    stopTimer();
    if (paused || held || document.hidden) {
      return;
    }
    timerId = setInterval(() => {
      setActiveSlide(current + 1);
    }, 7000);
  };

  const showPaused = () => {
    if (pauseButton) {
      pauseButton.textContent = paused ? "Play" : "Pause";
      pauseButton.setAttribute("aria-pressed", String(paused));
    }
  };

  pauseButton?.addEventListener("click", () => {
    paused = !paused;
    showPaused();
    startTimer();
  });

  ["mouseenter", "focusin"].forEach((name) =>
    slideshow.addEventListener(name, () => {
      held = true;
      stopTimer();
    })
  );
  slideshow.addEventListener("mouseleave", () => {
    held = slideshow.contains(document.activeElement);
    startTimer();
  });
  slideshow.addEventListener("focusout", (event) => {
    if (!slideshow.contains(event.relatedTarget)) {
      held = slideshow.matches(":hover");
      startTimer();
    }
  });

  showPaused();

  prevButton?.addEventListener("click", () => {
    setActiveSlide(current - 1);
    startTimer();
  });

  nextButton?.addEventListener("click", () => {
    setActiveSlide(current + 1);
    startTimer();
  });

  dots.forEach((dot, index) => {
    dot.addEventListener("click", () => {
      setActiveSlide(index);
      startTimer();
    });
  });

  document.addEventListener("visibilitychange", startTimer);

  startTimer();
}

const modal = document.querySelector("[data-modal]");
const exampleButtons = Array.from(document.querySelectorAll(".project-example-trigger"));

if (modal && exampleButtons.length) {
  const modalTitle = modal.querySelector("[data-modal-title]");
  const modalExample = modal.querySelector("[data-modal-example]");
  const closeButton = modal.querySelector(".modal-close");
  let lastFocusedElement = null;

  const openModal = (button) => {
    const exampleId = button.getAttribute("data-example");
    const template = document.querySelector(`#example-${exampleId}`);
    const projectTitle =
      button.closest(".project-card")?.querySelector("h3")?.textContent?.trim() || "Project";

    if (!template || !modalTitle || !modalExample) {
      return;
    }

    modalTitle.textContent = `${projectTitle} example`;
    modalExample.innerHTML = template.innerHTML;

    if (window.hljs) {
      modalExample.querySelectorAll("pre code").forEach((block) => {
        window.hljs.highlightElement(block);
      });
    }

    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");
    lastFocusedElement = button;
    button.setAttribute("aria-expanded", "true");
    closeButton?.focus();
  };

  const closeModal = () => {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    if (lastFocusedElement) {
      lastFocusedElement.setAttribute("aria-expanded", "false");
      lastFocusedElement.focus();
    }
  };

  exampleButtons.forEach((button) => {
    button.setAttribute("aria-expanded", "false");
    button.addEventListener("click", () => openModal(button));
  });

  modal.addEventListener("click", (event) => {
    if (event.target.closest("[data-modal-close]")) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && modal.classList.contains("is-open")) {
      closeModal();
    }
  });
}

// Screencasts play only while they are on screen, and never by themselves when the system asks for
// reduced motion (their controls stay available).
const screencasts = Array.from(document.querySelectorAll("video[data-autoplay]"));

if (screencasts.length) {
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (still || !("IntersectionObserver" in window)) {
    screencasts.forEach((video) => video.setAttribute("controls", ""));
  } else {
    const watcher = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.play().catch(() => entry.target.setAttribute("controls", ""));
          } else {
            entry.target.pause();
          }
        });
      },
      { threshold: 0.35 }
    );
    screencasts.forEach((video) => watcher.observe(video));
  }
}

// Concept animations (the Model, Template, Code flow) run only while they are on screen, and not at all
// when the system asks for reduced motion: then the final state is shown.
const animations = Array.from(document.querySelectorAll("[data-play]"));

if (animations.length && "IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const player = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => entry.target.classList.toggle("is-playing", entry.isIntersecting));
    },
    { threshold: 0.3 }
  );
  animations.forEach((el) => player.observe(el));
}
