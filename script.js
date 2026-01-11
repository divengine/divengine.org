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
      el.style.setProperty("--delay", `${index * 0.08}s`);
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

  const startTimer = () => {
    if (timerId) {
      clearInterval(timerId);
    }
    timerId = setInterval(() => {
      setActiveSlide(current + 1);
    }, 6500);
  };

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

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      clearInterval(timerId);
    } else {
      startTimer();
    }
  });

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
