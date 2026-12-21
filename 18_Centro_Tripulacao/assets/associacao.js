/* Avisos públicos e opcionais. Preferências e referências de publicações
   permanecem no navegador e não incluem endereços, sessões ou identidade. */
(() => {
  "use strict";
  if (window.top !== window || !document.currentScript?.src) return;
  const center = new URL("../", document.currentScript.src);
  const feed = new URL("feeds/atualizacoes.json", center);
  if (center.origin !== location.origin) return;
  const key = "aldenirmed360x:associacao:v1";
  const tag = "aldenirmed360x-novidades";
  const every = 15 * 60 * 1000;
  const by = (id) => document.getElementById(id);
  const panel = document.querySelector("#associacao #feedTopic");
  const names = ["blog", "radar", "clinica", "temi", "biblioteca", "ferramentas", "comunidade"];
  const itemID = (value) => typeof value === "string" && /^[a-f0-9]{64}$/.test(value);
  const permitted = () => window.isSecureContext && "Notification" in window && Notification.permission === "granted";
  const read = () => {
    try {
      const stored = JSON.parse(localStorage.getItem(key));
      if (stored?.active === true && Array.isArray(stored.topics) && stored.topics.length &&
        stored.topics.every(id => names.includes(id)) && Array.isArray(stored.seen) &&
        stored.seen.length <= 100 && stored.seen.every(itemID) && Number.isFinite(stored.updated)) {
        return stored;
      }
    } catch (_) { /* Sem armazenamento, não iniciar a consulta em outras páginas. */ }
    return null;
  };
  function save(value) {
    try {
      if (value) localStorage.setItem(key, JSON.stringify(value));
      else localStorage.removeItem(key);
      return true;
    } catch (_) { return false; }
  }
  const status = (id, text, error = false) => {
    if (!panel) return;
    by(id).textContent = text;
    by(id).toggleAttribute("data-error", error);
  };
  const choices = () => [...by("topicList").querySelectorAll("input:checked")].map(input => input.value);
  const date = new Intl.DateTimeFormat("pt-BR", {dateStyle:"short", timeZone:"America/Fortaleza"});
  let latest, pending = false, limit = 5, stopped = false, focusBell = false;
  function valid(item) {
    if (!itemID(item?.id) || !names.includes(item.section) || typeof item.title !== "string" ||
        !item.title.trim() || !Number.isFinite(Date.parse(item.publishedAt))) return false;
    const link = new URL(item.url);
    return link.origin === "https://aldenirfilho.github.io" && !link.username && !link.password &&
      link.pathname.startsWith("/aldenirmed89/") && !link.search;
  }
  const query = by("newsQuery");
  const normalize = value => value.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLocaleLowerCase("pt-BR");
  function list() {
    if (!panel || !latest) return;
    const topics = choices();
    const words = normalize(query?.value || "").trim().split(/\s+/).filter(Boolean);
    const all = latest.items.filter(item => {
      if (!topics.includes(item.section)) return false;
      const text = normalize(item.title + " " + panel.querySelector('option[value="' + item.section + '"]').textContent);
      return words.every(word => text.includes(word));
    });
    by("newsList").replaceChildren(...all.slice(0,limit).map(item => {
      const li = document.createElement("li"), link = document.createElement("a"), meta = document.createElement("span");
      meta.textContent = panel.querySelector('option[value="' + item.section + '"]').textContent +
        " · " + date.format(new Date(item.publishedAt));
      link.textContent = item.title;
      link.href = item.url;
      li.append(meta, link);
      return li;
    }));
    by("moreNews").hidden = all.length <= limit;
    status("newsStatus", !topics.length ? "Marque uma ou mais seções para ver as publicações." :
      all.length ? "Exibindo " + Math.min(limit,all.length) + " de " + all.length + " nas seções marcadas." :
      words.length ? "Nenhum resultado nas seções marcadas. Limpe a busca ou mude as seções." :
      "Ainda não há novidades recentes para essa seleção.");
  }
  function controls() {
    if (!panel) return;
    const saved = read();
    const supported = window.isSecureContext && typeof window.Notification?.requestPermission === "function";
    const blocked = supported && Notification.permission === "denied";
    const active = Boolean(saved && permitted() && !stopped);
    by("disableBell").hidden = !saved;
    by("enableBell").textContent = active ? "Salvar seções" : "Ativar avisos";
    by("enableBell").disabled = !latest || !choices().length || !supported || blocked;
    if (focusBell && latest) {
      focusBell = false;
      if (!by("enableBell").disabled && document.activeElement === by("avisos")) {
        by("enableBell").focus();
      }
    }
    if (!supported || blocked) {
      status("bellStatus", blocked ? "O navegador bloqueou avisos. Para permitir, ajuste as permissões do site ou use o e-mail." :
        "Avisos do sistema indisponíveis neste navegador. Você pode ler a lista ou assinar por e-mail.");
    } else if (active) {
      const same = saved.topics.join() === choices().join();
      status("bellStatus", same ? "Avisos ativos neste navegador. Você acompanha " + saved.topics.length + (saved.topics.length === 1 ? " seção." : " seções.") :
        "Seleção alterada. Salve para atualizar seus avisos.");
    } else {
      status("bellStatus", "Avisos desativados. Marque as seções, toque em Ativar e permita o envio quando solicitado.");
    }
  }
  function restore(topics = read()?.topics || names) {
    if (!panel) return;
    for (const input of by("topicList").querySelectorAll("input")) input.checked = topics.includes(input.value);
    controls();
    list();
  }
  async function notify() {
    const opts = {tag, data: {kind: tag}, body: "Novas publicações nas seções que você acompanha. Abra para conferir."};
    const registration = await navigator.serviceWorker?.getRegistration()?.catch(() => null);
    if (stopped || !read() || !permitted()) return;
    if (registration?.active && registration.showNotification) {
      await registration.showNotification("AldenirMed 360X", opts);
    } else {
      const notice = new Notification("AldenirMed 360X", opts);
      notice.onclick = () => {
        notice.close();
        window.focus();
        location.assign(new URL("./#associacao", center));
      };
    }
  }
  async function compare() {
    const previous = read();
    if (!previous || stopped || !permitted() || previous.updated >= latest.updated) return;
    const hasNew = latest.items.some(i => previous.topics.includes(i.section) && !previous.seen.includes(i.id));
    if (hasNew) {
      try { await notify(); }
      catch (_) {
        status("bellStatus", "Este dispositivo não conseguiu mostrar o alerta. Confira as publicações abaixo ou use o e-mail.", true);
        return;
      }
    }
    const current = read();
    if (current && !stopped && current.updated === previous.updated && current.topics.join() === previous.topics.join()) {
      save({...current, updated:latest.updated, seen:latest.items.map(i => i.id)});
    }
  }
  async function refresh() {
    if (pending || (!panel && (stopped || !read() || !permitted()))) return;
    pending = true;
    if (panel) by("refreshNews").disabled = true;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);
    try {
      const result = await fetch(feed, {cache:"no-store", credentials:"omit", referrerPolicy:"no-referrer", redirect:"error", signal:controller.signal});
      if (!result.ok) throw Error();
      const data = await result.json();
      const updated = Date.parse(data.generatedAt);
      if (data.schemaVersion !== 1 || !Number.isFinite(updated) || !Array.isArray(data.items) ||
          data.items.length > 100 || !data.items.every(valid) || updated < (latest?.updated || 0)) throw Error();
      latest = {items:data.items, updated};
      if (panel) { controls(); list(); }
      if (navigator.locks?.request) await navigator.locks.request(key, compare);
      else await compare();
    } catch (_) {
      status("newsStatus", "Não foi possível atualizar. Tente novamente em instantes." +
        (latest ? " Mantivemos a lista anterior." : ""), true);
    } finally {
      clearTimeout(timer);
      pending = false;
      if (panel) by("refreshNews").disabled = false;
    }
  }
  if (panel) {
    panel.disabled = false;
    by("copyFeed").disabled = false;
    for (const option of [...panel.options].slice(1)) {
      const label = document.createElement("label"), input = document.createElement("input");
      input.type = "checkbox";
      input.value = option.value;
      label.append(input, option.textContent);
      by("topicList").append(label);
    }
    const updateURL = () => {
      const topic = names.includes(panel.value) ? panel.value : "todos";
      const target = new URL("feeds/" + topic + ".xml", "https://aldenirfilho.github.io/aldenirmed89/18_Centro_Tripulacao/");
      // O HTML anterior pode permanecer no cache até a atualização do site.
      const newsletter = by("emailOnly");
      for (const link of [by("joinMember"), by("pushMember")]) {
        if (link) link.search = new URLSearchParams({canal:topic}).toString();
      }
      if (newsletter) newsletter.search = new URLSearchParams({feed:target.href}).toString();
      if (by("blogWelcome")) by("blogWelcome").hidden = topic !== "blog";
      by("feedURL").value = target.href;
      by("openFeed").href = target.href;
      status("copyResult", "");
    };
    const preselect = () => {
      const topic = panel.dataset.requestedTopic;
      if (!topic) return;
      delete panel.dataset.requestedTopic;
      if (topic !== "todos" && !names.includes(topic)) return;
      // Pré-selecionar nunca altera a preferência salva nem solicita permissão.
      panel.value = topic;
      updateURL();
      limit = 5;
      focusBell = true;
      restore(topic === "todos" ? names : [topic]);
    };
    window.addEventListener("hashchange", preselect);
    panel.addEventListener("change", updateURL);
    by("copyFeed").addEventListener("click", async () => {
      const box = by("feedURL");
      try {
        await navigator.clipboard.writeText(box.value);
        status("copyResult", "Endereço copiado. Abra o Blogtrottr para confirmar a assinatura.");
      } catch (_) {
        box.focus();
        box.select();
        status("copyResult", "Copie o endereço selecionado e cole no Blogtrottr.");
      }
    });
    if (query && by("clearNews") && by("newsFilters")) {
      by("newsFilters").hidden = false;
      const search = () => {
        limit = 5;
        by("clearNews").hidden = !query.value;
        list();
      };
      query.addEventListener("input", search);
      by("clearNews").addEventListener("click", () => {
        query.value = "";
        search();
        query.focus();
      });
    }
    by("topicList").addEventListener("change", () => { limit = 5; controls(); list(); });
    by("moreNews").addEventListener("click", () => { limit += 10; list(); });
    by("refreshNews").addEventListener("click", refresh);
    by("enableBell").addEventListener("click", async () => {
      const topics = choices();
      if (!topics.length || !latest) return;
      by("enableBell").disabled = true;
      try {
        const granted = permitted() || await Notification.requestPermission() === "granted";
        if (!granted) {
          controls();
          status("bellStatus", "Permissão não concedida. Você pode acompanhar por e-mail ou ler as publicações aqui.");
          return;
        }
        if (!save({active:true, topics, updated:latest.updated, seen:latest.items.map(i => i.id)})) throw Error();
        stopped = false;
        restore();
      } catch (_) {
        controls();
        status("bellStatus", "Não foi possível ativar. Verifique as permissões e o armazenamento local.", true);
      }
    });
    const stop = () => {
      stopped = true;
      const ok = save(null);
      restore();
      status("bellStatus", ok ? "Avisos locais desativados. As assinaturas externas são independentes." :
        "Não conseguimos apagar a preferência. Revogue a permissão de notificações no navegador.", !ok);
    };
    by("disableBell").addEventListener("click", stop);
    by("resetLocalPreferences").addEventListener("click", stop);
    window.addEventListener("storage", e => {
      if (e.key === key || e.key === null) { stopped = false; restore(); }
    });
    restore();
    updateURL();
    preselect();
  }
  // Sem adesão, nenhuma outra página solicita o canal.
  if (!panel && !read()) return;
  let checked = Date.now();
  refresh();
  const checkAgain = () => {
    if (Date.now() - checked < every || !read()) return;
    checked = Date.now();
    refresh();
  };
  setInterval(checkAgain, every);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) checkAgain(); });
})();
