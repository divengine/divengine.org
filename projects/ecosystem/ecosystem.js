// The ecosystem map (projects/ecosystem/): choosing a project lights up its relations and lists them,
// with their sources, in the panel; the filter buttons show or hide a kind of relation. The data comes
// from #eco-data, written by _examples/ecosystem/build.py with the map. ?project=<id> in the address opens
// the map with that project chosen. Without JavaScript the map is a picture and the list of relations under
// it says everything. On small screens the map is one project at a time: a card per project, with its
// relations by kind and links to the projects at their other end, kept in step with the same selection,
// filters and address.
(() => {
  const source = document.getElementById("eco-data");
  const canvas = document.querySelector(".eco-canvas");
  const panel = document.querySelector(".eco-panel-body");
  if (!source || !canvas || !panel) {
    return;
  }
  const data = JSON.parse(source.textContent);
  const nodes = Array.from(canvas.querySelectorAll(".eco-node"));
  const edges = Array.from(canvas.querySelectorAll(".eco-edge"));
  const filters = document.querySelector(".eco-filters");
  const intro = panel.innerHTML;
  const hidden = new Set();
  let pinned = null;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Small screens: one project at a time (.eco-mobile), a card per project written with the map.
  const mobile = document.querySelector(".eco-mobile");
  const cards = mobile ? Array.from(mobile.querySelectorAll(".eco-card")) : [];
  const pick = mobile ? mobile.querySelector("#eco-pick") : null;
  const onMobile = () => Boolean(mobile) && mobile.offsetParent !== null;

  const make = (tag, className, text) => {
    const el = document.createElement(tag);
    if (className) {
      el.className = className;
    }
    if (text) {
      el.textContent = text;
    }
    return el;
  };

  // After the entrance (project.css), the map is ready: dimming and highlighting take over.
  canvas.addEventListener("animationend", (event) => {
    if (event.target.classList && event.target.classList.contains("eco-edges")) {
      canvas.classList.add("is-ready");
    }
  });
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    canvas.classList.add("is-ready");
  }

  const visible = (edge) => !hidden.has(edge.dataset.kind);

  const light = (id) => {
    canvas.classList.toggle("has-focus", Boolean(id));
    const near = new Set(id ? [id] : []);
    edges.forEach((edge) => {
      const on = Boolean(id) && visible(edge) && (edge.dataset.from === id || edge.dataset.to === id);
      edge.classList.toggle("is-on", on);
      if (on) {
        near.add(edge.dataset.from);
        near.add(edge.dataset.to);
      }
    });
    nodes.forEach((node) => {
      node.classList.toggle("is-on", near.has(node.dataset.node));
      node.classList.toggle("is-current", node.dataset.node === id);
    });
  };

  const describe = (id) => {
    const node = data.nodes[id];
    const body = document.createDocumentFragment();
    body.append(make("p", "eco-panel-kind", node.kind));
    const title = make("h3", "", node.name);
    title.id = "panel-title";
    body.append(title);
    const meta = make("p", "eco-panel-meta");
    meta.append(make("span", `pl-status pl-status--${node.status}`, node.statusLabel), ` ${node.release}`);
    body.append(meta);
    body.append(make("p", "", node.note));
    const mine = data.edges.filter((e) => (e.from === id || e.to === id) && !hidden.has(e.kind));
    Object.entries(data.kinds).forEach(([kind, label]) => {
      const list = mine.filter((e) => e.kind === kind);
      if (!list.length) {
        return;
      }
      const head = make("h4", `eco-panel-head eco-panel-head--${kind}`);
      head.append(make("span", `eco-swatch eco-swatch--${kind}`), label);
      head.firstChild.setAttribute("aria-hidden", "true");
      body.append(head);
      const ul = make("ul", "eco-panel-list");
      list.forEach((e) => {
        const li = make("li", "", `${e.sentence}. `);
        const a = make("a", "", e.source);
        a.href = e.url;
        a.target = "_blank";
        a.rel = "noopener";
        li.append(a);
        ul.append(li);
      });
      body.append(ul);
    });
    if (!mine.length) {
      body.append(make("p", "eco-panel-none", hidden.size ? "No relation of the kinds shown." : "No relation drawn."));
    }
    const link = make("a", "eco-panel-link", node.url.startsWith("../") ? `Discover ${node.name}` : "Repository");
    if (node.url.startsWith("https://divengine.com")) {
      link.textContent = "divengine.com";
    }
    link.href = node.url;
    if (!node.url.startsWith("../")) {
      link.target = "_blank";
      link.rel = "noopener";
    }
    body.append(link);
    panel.replaceChildren(body);
  };

  const choose = (id) => {
    pinned = id;
    nodes.forEach((node) => node.setAttribute("aria-pressed", String(node.dataset.node === id)));
    light(id);
    if (id) {
      describe(id);
    } else {
      panel.innerHTML = intro;
    }
    // The address names the project chosen, so the map can be linked to with it chosen.
    const url = new URL(window.location.href);
    if (id) {
      url.searchParams.set("project", id);
    } else {
      url.searchParams.delete("project");
    }
    window.history.replaceState(null, "", url);
    if (mobile) {
      cards.forEach((card) => card.classList.toggle("is-current", card.dataset.node === id));
      mobile.classList.toggle("has-choice", Boolean(id));
      pick.value = id || "";
    }
  };

  // Each card says so when the filters hide all of its relations.
  const refreshCards = () => {
    cards.forEach((card) => {
      const groups = Array.from(card.querySelectorAll(".eco-card-group"));
      const none = card.querySelector(".eco-card-none");
      if (groups.length && none) {
        none.hidden = groups.some((g) => !hidden.has(g.dataset.kind));
      }
    });
  };

  nodes.forEach((node) => {
    const id = node.dataset.node;
    node.addEventListener("click", (event) => {
      event.stopPropagation();
      choose(pinned === id ? null : id);
    });
    node.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        choose(pinned === id ? null : id);
      }
    });
    node.addEventListener("mouseenter", () => {
      if (!pinned) {
        light(id);
      }
    });
    node.addEventListener("mouseleave", () => {
      if (!pinned) {
        light(null);
      }
    });
  });

  canvas.addEventListener("click", () => choose(null));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && pinned) {
      const node = canvas.querySelector(`[data-node="${pinned}"]`);
      choose(null);
      (onMobile() ? pick : node).focus();
    }
  });

  if (filters) {
    filters.hidden = false;
    filters.querySelectorAll(".eco-filter").forEach((button) => {
      button.addEventListener("click", () => {
        const kind = button.dataset.kind;
        const show = button.getAttribute("aria-pressed") !== "true";
        button.setAttribute("aria-pressed", String(show));
        if (show) {
          hidden.delete(kind);
        } else {
          hidden.add(kind);
        }
        canvas.classList.toggle(`hide-${kind}`, !show);
        if (mobile) {
          mobile.classList.toggle(`hide-${kind}`, !show);
          refreshCards();
        }
        light(pinned);
        if (pinned) {
          describe(pinned);
        }
      });
    });
  }

  // On small screens the list and the links of each card choose a project instead of jumping to its card,
  // and the chosen card comes into view with the focus on its name. The select chooses too.
  if (mobile) {
    mobile.addEventListener("click", (event) => {
      const link = event.target.closest("[data-go]");
      if (!link) {
        return;
      }
      event.preventDefault();
      const id = link.dataset.go || null;
      choose(id);
      mobile.scrollIntoView({ block: "start", behavior: still ? "auto" : "smooth" });
      const target = id ? document.getElementById(`project-${id}-title`) : pick;
      target.focus({ preventScroll: true });
    });
    pick.addEventListener("change", () => choose(pick.value || null));
    pick.parentElement.hidden = false;
    mobile.classList.add("is-stepped");
  }

  // The project pages link to the map with ?project=<id>#map: that project comes chosen. Without
  // JavaScript the cards are reached as #project-<id>, so that address chooses it too.
  const has = (id) => Boolean(id) && Object.prototype.hasOwnProperty.call(data.nodes, id);
  const asked = new URLSearchParams(window.location.search).get("project");
  const anchored = window.location.hash.startsWith("#project-") ? window.location.hash.slice(9) : null;
  if (has(asked)) {
    choose(asked);
  } else if (has(anchored)) {
    choose(anchored);
  }

  // The lines move while the map is on screen: integrations flow, work in progress pulses. They can be
  // paused, and under prefers-reduced-motion nothing moves.
  if (!still && "IntersectionObserver" in window) {
    const button = make("button", "motion-toggle eco-pause", "Pause");
    button.type = "button";
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("aria-label", "Pause the map's animation");
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      const paused = button.getAttribute("aria-pressed") !== "true";
      button.setAttribute("aria-pressed", String(paused));
      button.textContent = paused ? "Play" : "Pause";
      button.setAttribute("aria-label", `${paused ? "Play" : "Pause"} the map's animation`);
      canvas.classList.toggle("is-paused", paused);
    });
    canvas.prepend(button);
    new IntersectionObserver((entries) => {
      entries.forEach((entry) => canvas.classList.toggle("is-playing", entry.isIntersecting));
    }, { threshold: 0.2 }).observe(canvas);
  }
})();
