/* AldenirMed 360X · Modos de leitura (v1 · 05/12/2026)
 *
 * Seletor global de leitura: fonte OpenDyslexic e formatações Códice e
 * Pergaminho. A preferência fica só neste navegador (localStorage), vale
 * para todas as páginas e abas do site e não envia nada para fora.
 *
 * Carregado no <head> de cada HTML público pelo build, sem `defer`, para
 * aplicar o modo antes da primeira pintura. Não usa estilos inline nem
 * scripts inline, então funciona sob as políticas CSP do site.
 */
(function () {
  "use strict";

  var STORAGE_KEY = "antigravity:reading-modes:v1";
  var FONTS = { padrao: "Padrão do site", dyslexic: "OpenDyslexic" };
  var STYLES = { padrao: "Padrão do site", codice: "Códice", pergaminho: "Pergaminho" };
  var root = document.documentElement;
  var script = document.currentScript;

  if (root.hasAttribute("data-rm-ready")) return;
  root.setAttribute("data-rm-ready", "");

  function sanitize(value) {
    var prefs = { font: "padrao", style: "padrao" };
    if (value && typeof value === "object") {
      if (Object.prototype.hasOwnProperty.call(FONTS, value.font)) prefs.font = value.font;
      if (Object.prototype.hasOwnProperty.call(STYLES, value.style)) prefs.style = value.style;
    }
    return prefs;
  }

  function load() {
    try { return sanitize(JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}")); }
    catch (_) { return sanitize(null); }
  }

  function save(prefs) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs)); }
    catch (_) { /* Sem armazenamento: o modo vale até fechar a página. */ }
  }

  var prefs = load();

  // 1 · Folha de estilo ao lado deste script (independe da profundidade da página).
  var cssHref = "reading-modes.css";
  try { cssHref = new URL("reading-modes.css", script && script.src ? script.src : location.href).href; }
  catch (_) { /* Navegadores muito antigos: caminho relativo. */ }
  if (!document.querySelector("link[data-reading-modes-css]")) {
    var link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = cssHref;
    link.setAttribute("data-reading-modes-css", "");
    (document.head || root).appendChild(link);
  }

  // 2 · Gradientes decorativos escondem texto nos modos de leitura.
  var gradientTimer = 0;
  function markGradients() {
    gradientTimer = 0;
    if (!root.hasAttribute("data-rm-style") || !document.body) return;
    var nodes = document.body.getElementsByTagName("*");
    for (var i = 0; i < nodes.length; i += 1) {
      var el = nodes[i];
      if (el.classList.contains("rm-no-gradient") || el.closest(".rm-ui")) continue;
      var image = "";
      try { image = getComputedStyle(el).backgroundImage || ""; } catch (_) { continue; }
      if (image.indexOf("gradient(") !== -1 && image.indexOf("url(") === -1) {
        el.classList.add("rm-no-gradient");
      }
    }
  }

  function scheduleGradients() {
    if (gradientTimer) return;
    gradientTimer = window.setTimeout(markGradients, 120);
  }

  var observer = null;
  function watchDom(active) {
    if (!("MutationObserver" in window)) return;
    if (active && !observer && document.body) {
      observer = new MutationObserver(scheduleGradients);
      observer.observe(document.body, { childList: true, subtree: true });
    } else if (!active && observer) {
      observer.disconnect();
      observer = null;
    }
  }

  function apply(next) {
    prefs = sanitize(next);
    if (prefs.font === "padrao") root.removeAttribute("data-rm-font");
    else root.setAttribute("data-rm-font", prefs.font);
    if (prefs.style === "padrao") root.removeAttribute("data-rm-style");
    else root.setAttribute("data-rm-style", prefs.style);
    var styled = prefs.style !== "padrao";
    watchDom(styled);
    if (styled) scheduleGradients();
    render();
  }

  // 3 · Interface: botão flutuante "Aa" + painel acessível.
  var ui = null;

  function option(group, value, label) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "rm-ui__option";
    button.setAttribute("role", "radio");
    button.setAttribute("data-rm-group", group);
    button.setAttribute("data-rm-value", value);
    button.textContent = label;
    return button;
  }

  function group(name, legend, choices) {
    var wrap = document.createElement("div");
    wrap.className = "rm-ui__group";
    wrap.setAttribute("role", "radiogroup");
    var id = "rm-legend-" + name;
    var title = document.createElement("div");
    title.className = "rm-ui__legend";
    title.id = id;
    title.textContent = legend;
    wrap.setAttribute("aria-labelledby", id);
    var list = document.createElement("div");
    list.className = "rm-ui__options";
    Object.keys(choices).forEach(function (value) {
      list.appendChild(option(name, value, choices[value]));
    });
    wrap.appendChild(title);
    wrap.appendChild(list);
    return wrap;
  }

  function build() {
    if (ui || !document.body) return;
    ui = document.createElement("div");
    ui.className = "rm-ui";
    ui.setAttribute("data-reading-modes-ui", "");

    var toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "rm-ui__toggle";
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", "rm-ui-panel");
    toggle.setAttribute("aria-label", "Modos de leitura: OpenDyslexic, Códice e Pergaminho");
    toggle.setAttribute("title", "Modos de leitura");
    var mark = document.createElement("span");
    mark.className = "rm-ui__toggle-mark";
    mark.setAttribute("aria-hidden", "true");
    mark.textContent = "Aa";
    var label = document.createElement("span");
    label.className = "rm-ui__toggle-label";
    label.textContent = "Leitura";
    toggle.appendChild(mark);
    toggle.appendChild(label);

    var panel = document.createElement("div");
    panel.className = "rm-ui__panel";
    panel.id = "rm-ui-panel";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", "Modos de leitura");
    panel.hidden = true;

    var heading = document.createElement("p");
    heading.className = "rm-ui__title";
    heading.textContent = "📖 Modos de leitura";
    var hint = document.createElement("p");
    hint.className = "rm-ui__hint";
    hint.textContent = "Vale para todas as páginas do site neste navegador. Fonte e estilo podem ser combinados.";

    var reset = document.createElement("button");
    reset.type = "button";
    reset.className = "rm-ui__reset";
    reset.setAttribute("data-rm-reset", "");
    reset.textContent = "↺ Voltar ao padrão do site";

    var status = document.createElement("p");
    status.className = "rm-ui__status";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");

    panel.appendChild(heading);
    panel.appendChild(hint);
    panel.appendChild(group("font", "Fonte", FONTS));
    panel.appendChild(group("style", "Formatação", STYLES));
    panel.appendChild(reset);
    panel.appendChild(status);
    ui.appendChild(panel);
    ui.appendChild(toggle);
    document.body.appendChild(ui);

    function setOpen(open) {
      panel.hidden = !open;
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) {
        var current = panel.querySelector('[aria-checked="true"]');
        if (current) current.focus();
      }
    }

    toggle.addEventListener("click", function () { setOpen(panel.hidden); });

    panel.addEventListener("click", function (event) {
      var target = event.target.closest("button");
      if (!target) return;
      var next = { font: prefs.font, style: prefs.style };
      if (target.hasAttribute("data-rm-reset")) {
        next = { font: "padrao", style: "padrao" };
      } else {
        next[target.getAttribute("data-rm-group")] = target.getAttribute("data-rm-value");
      }
      apply(next);
      save(prefs);
      status.textContent = "Fonte: " + FONTS[prefs.font] + ". Formatação: " + STYLES[prefs.style] + ".";
    });

    // Setas movem a escolha dentro do grupo, como num radiogroup nativo.
    panel.addEventListener("keydown", function (event) {
      var target = event.target;
      if (!target.hasAttribute || !target.hasAttribute("data-rm-group")) return;
      var key = event.key;
      if (["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"].indexOf(key) === -1) return;
      var buttons = Array.prototype.slice.call(target.parentNode.querySelectorAll("[data-rm-group]"));
      var index = buttons.indexOf(target);
      var step = key === "ArrowRight" || key === "ArrowDown" ? 1 : -1;
      var next = buttons[(index + step + buttons.length) % buttons.length];
      event.preventDefault();
      next.focus();
      next.click();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !panel.hidden) {
        setOpen(false);
        toggle.focus();
      }
    });

    document.addEventListener("click", function (event) {
      if (!panel.hidden && !ui.contains(event.target)) setOpen(false);
    });

    render();
  }

  function render() {
    if (!ui) return;
    var buttons = ui.querySelectorAll("[data-rm-group]");
    for (var i = 0; i < buttons.length; i += 1) {
      var button = buttons[i];
      var groupName = button.getAttribute("data-rm-group");
      var checked = prefs[groupName] === button.getAttribute("data-rm-value");
      button.setAttribute("aria-checked", checked ? "true" : "false");
      button.tabIndex = checked ? 0 : -1;
    }
    var toggle = ui.querySelector(".rm-ui__toggle");
    var active = prefs.font !== "padrao" || prefs.style !== "padrao";
    toggle.setAttribute("data-rm-active", active ? "true" : "false");
  }

  // Outras abas do site acompanham a mudança.
  window.addEventListener("storage", function (event) {
    if (event.key === STORAGE_KEY) apply(load());
  });

  apply(prefs);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { build(); apply(prefs); });
  } else {
    build();
    apply(prefs);
  }

  window.AntigravityReadingModes = Object.freeze({
    storageKey: STORAGE_KEY,
    fonts: Object.keys(FONTS),
    styles: Object.keys(STYLES),
    get: function () { return { font: prefs.font, style: prefs.style }; },
    set: function (next) { apply(Object.assign({}, prefs, next || {})); save(prefs); }
  });
})();
