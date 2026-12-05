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

// Anything that moves by itself can be paused: screencasts, the concept animations, and the floating
// screenshots of the home page. Screencasts and concept animations play only while they are on screen.
// Under prefers-reduced-motion nothing plays by itself: screencasts keep their native controls, and the
// concept animations show their final state.
const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const canWatch = "IntersectionObserver" in window;

const toggleButton = (label, onToggle) => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "motion-toggle";
  button.setAttribute("aria-pressed", "false");
  button.textContent = "Pause";
  button.setAttribute("aria-label", `Pause ${label}`);
  button.addEventListener("click", () => {
    const paused = button.getAttribute("aria-pressed") !== "true";
    button.setAttribute("aria-pressed", String(paused));
    button.textContent = paused ? "Play" : "Pause";
    button.setAttribute("aria-label", `${paused ? "Play" : "Pause"} ${label}`);
    onToggle(paused);
  });
  return button;
};

const screencasts = Array.from(document.querySelectorAll("video[data-autoplay]"));

if (screencasts.length && !still && canWatch) {
  const watcher = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        const video = entry.target;
        if (entry.isIntersecting && video.dataset.userPaused !== "true") {
          video.play().catch(() => video.setAttribute("controls", ""));
        } else {
          video.pause();
        }
      });
    },
    { threshold: 0.35 }
  );
  screencasts.forEach((video) => {
    video.removeAttribute("controls");
    const label = (video.getAttribute("aria-label") || "the screencast").split(":")[0];
    video.parentElement.prepend(
      toggleButton(`screencast: ${label}`, (paused) => {
        video.dataset.userPaused = String(paused);
        if (paused) {
          video.pause();
        } else {
          video.play().catch(() => video.setAttribute("controls", ""));
        }
      })
    );
    watcher.observe(video);
  });
}

const animations = Array.from(document.querySelectorAll("[data-play]"));

if (animations.length && !still && canWatch) {
  const player = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => entry.target.classList.toggle("is-playing", entry.isIntersecting));
    },
    { threshold: 0.3 }
  );
  animations.forEach((el) => {
    const wrap = document.createElement("div");
    wrap.className = "pl-flow-wrap";
    el.replaceWith(wrap);
    wrap.append(toggleButton("the animation", (paused) => el.classList.toggle("is-paused", paused)), el);
    player.observe(el);
  });
}

const motionToggle = document.querySelector("[data-motion-toggle]");

if (motionToggle) {
  const visual = motionToggle.closest(".hero-visual");
  if (still) {
    motionToggle.hidden = true;
  }
  motionToggle.addEventListener("click", () => {
    const paused = motionToggle.getAttribute("aria-pressed") !== "true";
    motionToggle.setAttribute("aria-pressed", String(paused));
    motionToggle.textContent = paused ? "Play animation" : "Pause animation";
    visual.classList.toggle("is-paused", paused);
  });
}

// Tabs (role=tablist): a click or the arrow keys choose a panel. Without JavaScript every panel is shown.
document.querySelectorAll("[role='tablist']").forEach((list) => {
  const tabs = Array.from(list.querySelectorAll("[role='tab']"));
  const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls")));
  const choose = (index, focus) => {
    tabs.forEach((tab, i) => {
      const on = i === index;
      tab.setAttribute("aria-selected", String(on));
      tab.tabIndex = on ? 0 : -1;
      panels[i].hidden = !on;
    });
    if (focus) {
      tabs[index].focus();
    }
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => choose(i, false));
    tab.addEventListener("keydown", (event) => {
      const moves = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
      if (event.key in moves) {
        event.preventDefault();
        choose((i + moves[event.key] + tabs.length) % tabs.length, true);
      } else if (event.key === "Home" || event.key === "End") {
        event.preventDefault();
        choose(event.key === "Home" ? 0 : tabs.length - 1, true);
      }
    });
  });
  choose(Math.max(0, tabs.findIndex((tab) => tab.getAttribute("aria-selected") === "true")), false);
});

// Steppers: Previous and Next move through the states; the note under them says what changed.
document.querySelectorAll("[data-stepper]").forEach((stepper) => {
  const steps = Array.from(stepper.querySelectorAll("[data-step]"));
  const tabs = Array.from(stepper.querySelectorAll("[role='tab']"));
  const prev = stepper.querySelector("[data-step-prev]");
  const next = stepper.querySelector("[data-step-next]");
  const current = () => tabs.findIndex((tab) => tab.getAttribute("aria-selected") === "true");
  const move = (index) => tabs[Math.max(0, Math.min(steps.length - 1, index))].click();
  prev?.addEventListener("click", () => move(current() - 1));
  next?.addEventListener("click", () => move(current() + 1));
  const update = () => {
    const i = current();
    if (prev) prev.disabled = i <= 0;
    if (next) next.disabled = i >= steps.length - 1;
  };
  tabs.forEach((tab) => tab.addEventListener("click", () => setTimeout(update)));
  update();
});

// Trace players: Previous and Next move through the recorded events. The step of the event is
// lit in its lane, the steps already run are marked, and the context after the event is shown.
// Without JavaScript the events are a plain list.
document.querySelectorAll("[data-player]").forEach((player) => {
  const events = Array.from(player.querySelectorAll(".pl-events li"));
  const cards = new Map(Array.from(player.querySelectorAll(".pl-lane li")).map((li) => [li.dataset.node, li]));
  const lanes = new Map(Array.from(player.querySelectorAll(".pl-lane")).map((lane) => [lane.dataset.block, lane]));
  const count = player.querySelector("[data-player-count]");
  const context = player.querySelector("[data-player-context]");
  const prev = player.querySelector("[data-player-prev]");
  const next = player.querySelector("[data-player-next]");
  const list = player.querySelector(".pl-events");
  let index = 0;

  const show = (i) => {
    index = Math.max(0, Math.min(events.length - 1, i));
    cards.forEach((card) => card.classList.remove("is-current", "is-done"));
    lanes.forEach((lane) => lane.classList.remove("is-active"));
    // The steps that started in this run, before this event, are marked as done.
    let runStart = index;
    while (runStart > 0 && events[runStart].dataset.type !== "run.start") runStart -= 1;
    events.slice(runStart, index).forEach((li) => {
      if (li.dataset.type === "step.start") cards.get(li.dataset.node)?.classList.add("is-done");
    });
    const li = events[index];
    const node = li.dataset.node;
    if (node) {
      lanes.get(node.split(".")[0])?.classList.add("is-active");
      cards.get(node)?.classList.add("is-current");
    }
    events.forEach((item, k) => item.classList.toggle("is-current", k === index));
    list.scrollTop = li.offsetTop - list.clientHeight / 2 + li.offsetHeight / 2;
    context.textContent = li.dataset.context;
    count.textContent = `Event ${index + 1} of ${events.length}`;
    prev.disabled = index === 0;
    next.disabled = index === events.length - 1;
  };

  prev.addEventListener("click", () => show(index - 1));
  next.addEventListener("click", () => show(index + 1));
  events.forEach((li, k) => li.addEventListener("click", () => show(k)));
  show(0);
});
