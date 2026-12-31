/* Portal estático: progresso local, quizzes e navegação acessível. */
(function () {
  "use strict";

  function progressTools(catalog) {
    const topicIds = new Set(catalog.topics.map((topic) => topic.id));
    const lessonIds = new Set(catalog.lessons);
    const legacyIds = Object.fromEntries(catalog.topics.map((topic) => [topic.chaveAntiga, topic.id]));
    const empty = () => ({ completedTopics: {}, completedLessons: {}, checklists: {} });
    const object = (value) => value !== null && typeof value === "object" && !Array.isArray(value);

    function clean(candidate, legacy = false) {
      if (!object(candidate)) throw new Error("Arquivo de progresso inválido.");
      const result = empty();
      const topics = legacy ? candidate : candidate.completedTopics;
      if (!object(topics)) throw new Error("A lista de tópicos é inválida.");
      Object.entries(topics).forEach(([key, value]) => {
        const id = legacy ? legacyIds[key] : key;
        if (topicIds.has(id) && typeof value === "boolean") result.completedTopics[id] = value;
      });
      if (!legacy) {
        if (candidate.completedLessons !== undefined && !object(candidate.completedLessons)) throw new Error("A lista de aulas é inválida.");
        Object.entries(candidate.completedLessons || {}).forEach(([id, value]) => {
          if (lessonIds.has(id) && typeof value === "boolean") result.completedLessons[id] = value;
        });
        if (candidate.checklists !== undefined && !object(candidate.checklists)) throw new Error("A lista de exercícios é inválida.");
        Object.entries(candidate.checklists || {}).slice(0, 10000).forEach(([id, value]) => {
          if (/^[a-z0-9-]+:[a-z0-9-]+$/i.test(id) && id.length < 200 && typeof value === "boolean") result.checklists[id] = value;
        });
      }
      return result;
    }

    function fromExport(payload) {
      if (!object(payload) || payload.course !== "Airflow Academy") throw new Error("Este arquivo não é do Airflow Academy.");
      if (payload.schemaVersion === 1) return clean(payload.completedTopics, true);
      if (payload.schemaVersion === 2) return clean(payload);
      throw new Error("Versão de progresso não suportada. Use uma exportação do portal v27 ou desta edição.");
    }

    function summary(state) {
      const topics = [...topicIds].filter((id) => state.completedTopics[id] === true).length;
      const lessons = [...lessonIds].filter((id) => state.completedLessons[id] === true).length;
      return { topics, lessons, percentage: topicIds.size ? Math.round(topics / topicIds.size * 100) : 0 };
    }

    return { empty, clean, fromExport, summary };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { progressTools };
    return;
  }

  const catalog = JSON.parse(document.getElementById("course-data").textContent);
  const tools = progressTools(catalog);
  const storageKey = "airflow-academy-progress-v3";
  const legacyKey = "airflow-academy-v2-checks";
  let state = tools.empty();
  let noticeTimer;

  function notify(message) {
    const status = document.getElementById("appStatus");
    status.textContent = message;
    status.hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => { status.hidden = true; }, 9000);
  }

  function enableCodeCopy() {
    const selector = "pre, .codebox, .code-block";
    document.querySelectorAll(".content pre, .content .codebox, .content .code-block").forEach((block, index) => {
      if (block.parentElement.closest(selector) || block.closest(".code-sample")) return;
      const wrapper = document.createElement("div");
      wrapper.className = "code-sample";
      const toolbar = document.createElement("div");
      toolbar.className = "code-tools";
      const button = document.createElement("button");
      button.type = "button";
      button.className = "code-copy";
      button.innerHTML = '<svg class="copy-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></svg><svg class="copy-check" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12 4 4L19 6"/></svg>';
      function copyState(copied) {
        button.dataset.state = copied ? "copied" : "idle";
        button.title = copied ? "Copiado!" : "Copiar código";
        button.setAttribute("aria-label", copied ? `Código do bloco ${index + 1} copiado` : `Copiar código do bloco ${index + 1}`);
      }
      copyState(false);
      block.before(wrapper);
      toolbar.append(button);
      wrapper.append(toolbar, block);
      let timer;
      let copying = false;

      function legacyCopy(text) {
        const field = document.createElement("textarea");
        field.value = text;
        field.setAttribute("readonly", "");
        field.setAttribute("aria-label", "Código para copiar");
        field.style.cssText = "position:fixed;left:0;top:0;width:1px;height:1px;opacity:0;font-size:16px";
        const selection = window.getSelection();
        const previous = selection?.rangeCount ? selection.getRangeAt(0).cloneRange() : null;
        document.body.append(field);
        field.select();
        let copied = false;
        try { copied = document.execCommand("copy"); }
        catch (_) { /* Seleção manual oferecida abaixo. */ }
        finally {
          field.remove();
          button.focus({ preventScroll: true });
          if (previous && selection) { selection.removeAllRanges(); selection.addRange(previous); }
        }
        return copied;
      }

      button.addEventListener("click", async () => {
        if (copying) return;
        // Lê somente o código, preservando seu texto literal e suas quebras.
        const text = (block.querySelector("code") || block).textContent;
        copying = true;
        button.setAttribute("aria-busy", "true");
        let copied = false;
        try {
          if (window.isSecureContext && navigator.clipboard?.writeText) {
            await navigator.clipboard.writeText(text);
            copied = true;
          }
        } catch (_) { /* HTTP, arquivo local e permissões variam entre navegadores. */ }
        if (!copied) copied = legacyCopy(text);
        copying = false;
        button.removeAttribute("aria-busy");
        clearTimeout(timer);
        if (copied) {
          copyState(true);
          notify("Código copiado.");
          timer = setTimeout(() => { copyState(false); }, 2500);
        } else {
          copyState(false);
          const selection = window.getSelection();
          const range = document.createRange();
          range.selectNodeContents(block.querySelector("code") || block);
          selection?.removeAllRanges();
          selection?.addRange(range);
          notify("Não foi possível copiar automaticamente. O código foi selecionado: use o comando Copiar do seu dispositivo.");
        }
      });
    });
  }

  function load() {
    state = tools.empty();
    try {
      const saved = localStorage.getItem(storageKey);
      if (saved) {
        try { state = tools.fromExport(JSON.parse(saved)); return; }
        catch (_) { notify("O progresso salvo é inválido. Importe um backup para recuperá-lo."); }
      }
      const legacy = localStorage.getItem(legacyKey);
      if (legacy) {
        state = tools.clean(JSON.parse(legacy), true);
        save();
      }
    } catch (_) {
      notify("O navegador não permitiu carregar o progresso. Você pode usar exportação e importação.");
    }
  }

  function exported() {
    return { course: "Airflow Academy", schemaVersion: 2, exportedAt: new Date().toISOString(), ...state };
  }

  function save() {
    try { localStorage.setItem(storageKey, JSON.stringify(exported())); }
    catch (_) { notify("Não foi possível salvar neste navegador. Exporte um backup antes de sair."); }
  }

  // Identidade do checklist acompanha a aula, inclusive na edição em arquivo único.
  function checklistKey(input, index) {
    const owner = input.closest("[data-page-id]")?.dataset.pageId || catalog.pageId;
    const text = input.id || input.closest("label")?.textContent || input.parentElement.textContent || String(index);
    let hash = 2166136261;
    for (const char of text.trim()) hash = Math.imul(hash ^ char.charCodeAt(0), 16777619) >>> 0;
    return `${owner}:${hash.toString(16)}-${index}`;
  }

  const checklistIndices = {};
  document.querySelectorAll('.content input[type="checkbox"]:not([data-topic]):not([data-lesson])').forEach((input) => {
    const owner = input.closest("[data-page-id]")?.dataset.pageId || catalog.pageId;
    const index = checklistIndices[owner] || 0;
    checklistIndices[owner] = index + 1;
    input.dataset.checklist = checklistKey(input, index);
  });

  function update() {
    const summary = tools.summary(state);
    document.querySelectorAll("[data-progress-text], #progressText").forEach((node) => { node.textContent = `${summary.percentage}%`; });
    document.querySelectorAll("[data-progress-bar], #progressBar").forEach((node) => { node.style.width = `${summary.percentage}%`; });
    document.querySelectorAll("[data-lessons-count]").forEach((node) => { node.textContent = `${summary.lessons} / ${catalog.lessons.length}`; });
    document.querySelectorAll("input[data-topic]").forEach((input) => { input.checked = state.completedTopics[input.dataset.topic] === true; });
    document.querySelectorAll("input[data-lesson]").forEach((input) => { input.checked = state.completedLessons[input.dataset.lesson] === true; });
    document.querySelectorAll("input[data-checklist]").forEach((input) => { input.checked = state.checklists[input.dataset.checklist] === true; });
    const container = document.getElementById("progressModules");
    if (container) {
      container.replaceChildren();
      catalog.modules.forEach((item) => {
        const topics = catalog.topics.filter((topic) => topic.module === item.id);
        const done = topics.filter((topic) => state.completedTopics[topic.id] === true).length;
        const panel = document.createElement("article");
        panel.className = "panel";
        const title = document.createElement("h2");
        title.textContent = `${String(item.id).padStart(2, "0")} · ${item.title}`;
        const text = document.createElement("p");
        text.textContent = `${done} de ${topics.length} tópicos marcados`;
        const link = document.createElement("a");
        link.textContent = "Ir ao módulo →";
        link.href = catalog.book ? `#pagina-mod${item.id}` : item.url;
        panel.append(title, text, link);
        container.append(panel);
      });
    }
  }

  function exportProgress() {
    const blob = new Blob([JSON.stringify(exported(), null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "airflow-academy-progresso.json";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  document.addEventListener("change", (event) => {
    const input = event.target;
    if (input.matches("input[data-topic]")) state.completedTopics[input.dataset.topic] = input.checked;
    else if (input.matches("input[data-lesson]")) state.completedLessons[input.dataset.lesson] = input.checked;
    else if (input.matches("input[data-checklist]")) state.checklists[input.dataset.checklist] = input.checked;
    else return;
    save();
    update();
  });

  document.addEventListener("click", (event) => {
    const quiz = event.target.closest("[data-quiz-name]");
    if (quiz) {
      const selected = [...document.querySelectorAll('input[type="radio"]')].find((input) => input.name === quiz.dataset.quizName && input.checked);
      const result = document.getElementById(quiz.dataset.feedback);
      if (!result) return;
      result.setAttribute("role", "status");
      result.setAttribute("aria-live", "polite");
      result.textContent = !selected ? "Selecione uma alternativa antes de verificar." : selected.value === quiz.dataset.answer ? "Correto! Você compreendeu o conceito." : "Ainda não. Revise a explicação e tente novamente.";
      result.style.color = selected?.value === quiz.dataset.answer ? "var(--quiz-success, #116b4f)" : "var(--quiz-review, #9b4610)";
    }
    const action = event.target.closest("[data-action]")?.dataset.action;
    if (action === "print") window.print();
    if (action === "export") exportProgress();
    if (action === "import") document.getElementById("progressFile")?.click();
    if (action === "reset" && window.confirm("Apagar todas as marcações deste navegador? Exporte um backup antes, se desejar.")) {
      state = tools.empty();
      save();
      // Evita que um backup legado seja migrado novamente após uma limpeza.
      try { localStorage.removeItem(legacyKey); } catch (_) { /* Sem armazenamento. */ }
      update();
      notify("Progresso limpo.");
    }
  });

  document.getElementById("progressFile")?.addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    try {
      if (file.size > 1024 * 1024) throw new Error("O arquivo excede o limite de 1 MB.");
      const imported = tools.fromExport(JSON.parse(await file.text()));
      state = imported;
      save();
      update();
      notify("Progresso importado com sucesso.");
    } catch (error) {
      notify(`Não foi possível importar. ${error.message}`);
    } finally { event.target.value = ""; }
  });

  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");
  const menu = document.getElementById("menuBtn");
  const mobile = window.matchMedia("(max-width: 920px)");
  function setMenu(open, restoreFocus = false) {
    sidebar.classList.toggle("open", open);
    overlay.classList.toggle("visible", open);
    menu.setAttribute("aria-expanded", String(open));
    menu.setAttribute("aria-label", open ? "Fechar navegação" : "Abrir navegação");
    sidebar.inert = mobile.matches && !open;
    if (open) sidebar.querySelector("a")?.focus();
    else if (restoreFocus) menu.focus();
  }
  menu.addEventListener("click", () => setMenu(!sidebar.classList.contains("open"), true));
  overlay.addEventListener("click", () => setMenu(false, true));
  sidebar.addEventListener("click", (event) => { if (event.target.closest("a")) setMenu(false); });
  mobile.addEventListener("change", () => setMenu(false));
  document.addEventListener("keydown", (event) => {
    if (!mobile.matches || !sidebar.classList.contains("open")) return;
    if (event.key === "Escape") { setMenu(false, true); return; }
    if (event.key === "Tab") {
      const items = [...sidebar.querySelectorAll("a, summary, button")].filter((node) => node.getClientRects().length);
      if (event.shiftKey && document.activeElement === items[0]) { event.preventDefault(); items.at(-1)?.focus(); }
      else if (!event.shiftKey && document.activeElement === items.at(-1)) { event.preventDefault(); items[0]?.focus(); }
    }
  });

  function oldAnchor() {
    if (catalog.book || catalog.pageId !== "inicio") return;
    let fragment;
    try { fragment = decodeURIComponent(location.hash.slice(1)); }
    catch (_) { return; }
    const target = catalog.anchors[fragment];
    if (target && target !== "index.html") location.replace(`${target}#${encodeURIComponent(fragment)}`);
  }
  window.addEventListener("hashchange", oldAnchor);
  window.addEventListener("storage", (event) => { if (event.key === storageKey || event.key === legacyKey) { load(); update(); } });
  enableCodeCopy();
  load();
  update();
  setMenu(false);
  oldAnchor();
})();
