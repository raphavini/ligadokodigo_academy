/* Narrações pré-geradas. O navegador somente reproduz o MP3 da aula atual. */
(function () {
  "use strict";
  function blockAt(blocks, time) {
    let left = 0, right = blocks.length - 1, answer = 0;
    while (left <= right) {
      const middle = (left + right) >> 1;
      if (blocks[middle].start <= time) { answer = middle; left = middle + 1; }
      else right = middle - 1;
    }
    return answer;
  }
  function savedPosition(raw, spec) {
    try {
      const value = JSON.parse(raw);
      if (!value || value.lesson !== spec.lesson || value.revision !== spec.revision) return null;
      if (typeof value.time !== "number" || !Number.isFinite(value.time) || value.time < 0 || value.time > spec.duration) return null;
      const rate = [0.75, 1, 1.25, 1.5, 2].includes(value.rate) ? value.rate : 1;
      return { time: value.time >= spec.duration - 1 ? 0 : value.time, rate };
    } catch (_) { return null; }
  }
  function validSpec(spec) {
    return ["aula01", "aula02", "aula03", "aula04", "aula05", "aula06", "aula07", "aula08"].includes(spec?.lesson) && Number.isFinite(spec.duration) && spec.duration > 0 &&
      typeof spec.revision === "string" && Array.isArray(spec.blocks) && spec.blocks.length > 0 &&
      spec.blocks.every((block, i, blocks) => new RegExp("^" + spec.lesson + "-voz-\\d+$").test(block.id) && typeof block.text === "string" &&
        Number.isFinite(block.start) && Number.isFinite(block.end) && block.start >= 0 && block.end > block.start &&
        block.end <= spec.duration + .01 && (i === 0 || block.start >= blocks[i - 1].end - .01));
  }
  function formatTime(seconds) {
    const value = Number.isFinite(seconds) ? Math.max(0, Math.floor(seconds)) : 0;
    return Math.floor(value / 60) + ":" + String(value % 60).padStart(2, "0");
  }
  const api = { blockAt, savedPosition, validSpec, formatTime };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof document === "undefined") return;
  const root = document.querySelector(".lesson-narration");
  const data = document.querySelector("script[data-narration]");
  if (!root || !data || root.dataset.narrationReady) return;
  let spec;
  try { spec = JSON.parse(data.textContent); } catch (_) { return; }
  if (!validSpec(spec) || root.id !== spec.lesson + "-narracao") return;
  root.dataset.narrationReady = "true";
  const audio = root.querySelector("audio");
  const controls = root.querySelector(".narration-controls");
  const status = root.querySelector("#" + spec.lesson + "-narrationStatus");
  const rate = root.querySelector("#" + spec.lesson + "-narrationRate");
  const follow = root.querySelector("#" + spec.lesson + "-narrationFollow");
  const section = root.querySelector("#" + spec.lesson + "-narrationSection");
  const transcript = root.querySelector("#" + spec.lesson + "-narrationCurrentText");
  const resume = root.querySelector('[data-narration-action="continue"]');
  const storageKey = "liga-academy:narracao:" + spec.lesson;
  let raw = null, storageUnavailable = false;
  try { raw = localStorage.getItem(storageKey); } catch (_) { storageUnavailable = true; }
  const saved = savedPosition(raw, spec);
  let pendingTime = saved?.time || 0, active = -1, highlighted = null, lastWrite = 0;
  let engaged = false, dockFrame = null;
  const dock = document.createElement("div");
  dock.className = "narration-dock";
  dock.hidden = true;
  dock.setAttribute("role", "region");
  dock.setAttribute("aria-label", "Controles flutuantes da narração");
  dock.innerHTML = '<div class="narration-dock-info"><strong></strong><span class="narration-dock-time"></span></div><button type="button" class="narration-dock-toggle">Pausar</button><button type="button" class="narration-dock-open">Player completo</button>';
  dock.querySelector("strong").textContent = "Narração · Aula " + spec.lesson.replace("aula", "");
  const dockToggle = dock.querySelector(".narration-dock-toggle");
  const dockOpen = dock.querySelector(".narration-dock-open");
  dockToggle.setAttribute("aria-controls", audio.id);
  dockOpen.setAttribute("aria-controls", root.id);
  document.body.append(dock);

  function updateDock() {
    const bounds = audio.getBoundingClientRect();
    const visibleHeight = Math.max(0, Math.min(bounds.bottom, window.innerHeight) - Math.max(bounds.top, 90));
    const mainVisible = bounds.height > 0 && visibleHeight >= Math.min(bounds.height / 2, 24);
    const menuOpen = document.getElementById("sidebar")?.classList.contains("open");
    const show = engaged && !audio.ended && !audio.error && !mainVisible && !menuOpen;
    const restoreFocus = !show && !dock.hidden && dock.contains(document.activeElement) && !menuOpen;
    dock.hidden = !show;
    document.body.classList.toggle("narration-docked", show);
    dockToggle.textContent = audio.paused ? "Reproduzir" : "Pausar";
    dockToggle.setAttribute("aria-label", audio.paused ? "Retomar narração" : "Pausar narração");
    dock.querySelector(".narration-dock-time").textContent = formatTime(pendingTime ?? audio.currentTime) + " / " + formatTime(spec.duration);
    if (restoreFocus) resume.focus({ preventScroll: true });
  }
  function scheduleDock() {
    if (dockFrame !== null) return;
    dockFrame = window.requestAnimationFrame(() => { dockFrame = null; updateDock(); });
  }
  dockToggle.addEventListener("click", () => {
    if (audio.paused) seek(pendingTime ?? audio.currentTime, true);
    else audio.pause();
  });
  dockOpen.addEventListener("click", () => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    root.scrollIntoView({ block: "start", behavior: reduced ? "auto" : "smooth" });
    resume.focus({ preventScroll: true });
    scheduleDock();
  });
  window.addEventListener("scroll", scheduleDock, { passive: true });
  window.addEventListener("resize", scheduleDock);
  const sidebar = document.getElementById("sidebar");
  if (sidebar) new MutationObserver(scheduleDock).observe(sidebar, { attributes: true, attributeFilter: ["class"] });
  scheduleDock();
  if (saved) { audio.playbackRate = saved.rate; rate.value = String(saved.rate); }
  if (pendingTime) {
    resume.textContent = "Continuar de onde parei";
    status.textContent = "Posição salva neste navegador. Escolha continuar ou recomeçar.";
  } else if (raw) status.textContent = "A posição salva não corresponde a esta versão. A narração começará do início.";
  if (storageUnavailable) status.textContent = "A reprodução está disponível, mas este navegador não permite salvar a posição.";
  const sections = new Map();
  spec.blocks.forEach((block) => { if (!sections.has(block.section)) sections.set(block.section, block.start); });
  sections.forEach((time, title) => {
    const option = document.createElement("option");
    option.value = String(time); option.textContent = title; section.append(option);
  });
  controls.hidden = false;
  function save(force = false) {
    if (pendingTime !== null || (!force && Date.now() - lastWrite < 1500)) return;
    try {
      localStorage.setItem(storageKey, JSON.stringify({ lesson: spec.lesson, revision: spec.revision,
        time: Math.min(spec.duration, Math.max(0, audio.currentTime || 0)), rate: audio.playbackRate }));
      lastWrite = Date.now();
    } catch (_) {
      if (!storageUnavailable) status.textContent = "A leitura continua, mas não foi possível salvar sua posição neste navegador.";
      storageUnavailable = true;
    }
  }
  function update(force = false) {
    const index = blockAt(spec.blocks, audio.currentTime || 0);
    if (!force && index === active) return;
    active = index;
    const block = spec.blocks[index];
    highlighted?.classList.remove("narration-active");
    highlighted = document.querySelector('[data-narration-block="' + block.id + '"]');
    if (highlighted && !audio.paused) highlighted.classList.add("narration-active");
    transcript.textContent = block.text;
    transcript.parentElement.hidden = false;
    section.value = String(sections.get(block.section));
    if (follow.checked && highlighted && !audio.paused) {
      highlighted.querySelectorAll("details").forEach((node) => { node.open = true; });
      const bounds = highlighted.getBoundingClientRect();
      if (bounds.top < 90 || bounds.top > window.innerHeight - 120) {
        const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        highlighted.scrollIntoView({ block: "center", behavior: reduced ? "auto" : "smooth" });
      }
    }
  }
  function applyPending() {
    if (pendingTime === null || audio.readyState < 1) return;
    const target = pendingTime;
    pendingTime = null;
    audio.currentTime = Math.min(target, Number.isFinite(audio.duration) ? audio.duration : spec.duration);
    update(true);
  }
  function seek(time, play = false) {
    pendingTime = Math.max(0, Math.min(spec.duration, time));
    applyPending();
    if (play) {
      // A chamada ocorre no gesto do aluno, inclusive nos navegadores móveis.
      audio.play().catch((error) => {
        if (error.name !== "AbortError") status.textContent = "Não foi possível iniciar. Use o controle de reprodução ou tente novamente.";
      });
    } else if (audio.readyState === 0) audio.load();
  }
  controls.addEventListener("click", (event) => {
    const button = event.target.closest("[data-narration-action]");
    if (!button) return;
    const position = pendingTime === null ? audio.currentTime : pendingTime;
    const index = blockAt(spec.blocks, position);
    switch (button.dataset.narrationAction) {
      case "continue": seek(position, true); break;
      case "restart": seek(0, true); break;
      case "previous": seek(spec.blocks[Math.max(0, index - 1)].start); break;
      case "next": seek(spec.blocks[Math.min(spec.blocks.length - 1, index + 1)].start); break;
      case "stop": engaged = false; audio.pause(); seek(0); save(true); updateDock(); break;
    }
  });
  rate.addEventListener("change", () => { audio.playbackRate = Number(rate.value); save(true); });
  section.addEventListener("change", () => seek(Number(section.value)));
  follow.addEventListener("change", () => update(true));
  audio.addEventListener("loadedmetadata", applyPending);
  audio.addEventListener("play", () => {
    engaged = true;
    applyPending();
    document.querySelectorAll("audio").forEach((other) => { if (other !== audio) other.pause(); });
    status.textContent = "Narração em reprodução. Acompanhe o trecho destacado ou o texto neste painel.";
    resume.textContent = "Continuar leitura";
    update(true);
    updateDock();
  });
  document.querySelectorAll("audio.lesson-podcast-player").forEach((podcast) => podcast.addEventListener("play", () => { engaged = false; audio.pause(); updateDock(); }));
  audio.addEventListener("pause", () => {
    highlighted?.classList.remove("narration-active");
    if (!audio.ended && !audio.error) status.textContent = "Leitura pausada. Você pode continuar de onde parou.";
    save(true);
    updateDock();
  });
  audio.addEventListener("timeupdate", () => { update(); save(); updateDock(); });
  audio.addEventListener("seeked", () => { update(true); save(true); updateDock(); });
  audio.addEventListener("ended", () => { engaged = false; status.textContent = "Narração concluída. Você pode recomeçar ou continuar o estudo na página."; save(true); updateDock(); });
  audio.addEventListener("error", () => { engaged = false; status.textContent = "Não foi possível carregar a narração. Tente novamente ou use o link para baixar o áudio."; updateDock(); });
  window.addEventListener("pagehide", () => { save(true); audio.pause(); });
})();
