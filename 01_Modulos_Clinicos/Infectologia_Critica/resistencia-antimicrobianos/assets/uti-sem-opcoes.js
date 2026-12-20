(function (root) {
  "use strict";

  // Box prices are stored in integer cents. Round only the displayed total,
  // never the per-vial price before multiplying the consumption.
  function calculate(product, vialsPerDay, days) {
    if (!product || !Number.isSafeInteger(product.boxPriceCents) || product.boxPriceCents <= 0 ||
        !Number.isSafeInteger(product.nVials) || product.nVials <= 0 ||
        !Number.isSafeInteger(vialsPerDay) || vialsPerDay <= 0 ||
        !Number.isSafeInteger(days) || days < 1 || days > 60) {
      throw new RangeError("Use um exemplo válido e um número inteiro de 1 a 60 dias.");
    }
    const vials = vialsPerDay * days;
    const boxes = Math.ceil(vials / product.nVials);
    const numerator = product.boxPriceCents * vials;
    if (!Number.isSafeInteger(numerator) || !Number.isSafeInteger(boxes * product.boxPriceCents)) {
      throw new RangeError("Valor fora do limite de cálculo.");
    }
    return {
      vials: vials,
      boxes: boxes,
      leftover: boxes * product.nVials - vials,
      consumptionCents: Math.floor((2 * numerator + product.nVials) / (2 * product.nVials)),
      purchaseCents: boxes * product.boxPriceCents
    };
  }

  if (typeof module === "object" && module.exports) module.exports = { calculate: calculate };
  if (!root || !root.document) return;

  const data = root.AMR_COST_DATA;
  const doc = root.document;
  const select = doc.getElementById("amr-drug");
  const daysInput = doc.getElementById("amr-days");
  const error = doc.getElementById("amr-calc-error");
  const result = doc.getElementById("amr-calc-result");
  const regimen = doc.getElementById("amr-regimen");
  const currency = new Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"});
  const money = cents => currency.format(cents / 100);

  function card(title, amount, explanation) {
    const article = doc.createElement("article");
    const heading = doc.createElement("h4");
    const value = doc.createElement("span");
    const text = doc.createElement("p");
    heading.textContent = title;
    value.className = "amount";
    value.textContent = money(amount);
    text.textContent = explanation;
    article.append(heading, value, text);
    return article;
  }

  function update() {
    const product = data.products.find(item => item.id === select.value);
    const simulation = data.simulations.find(item => item.productId === select.value);
    regimen.textContent = product.brand + " · " + simulation.exampleRegimen + ". " + simulation.clinicalConditions +
      (product.id === "recarbrio" ? " Atenção: importação descontinuada; confirmar eventual estoque remanescente." : "");
    try {
      if (!/^\d+$/.test(daysInput.value)) throw new RangeError("Informe um número inteiro de 1 a 60 dias.");
      const days = Number(daysInput.value);
      const totals = calculate(product, simulation.vialsPerDay, days);
      error.hidden = true;
      daysInput.removeAttribute("aria-invalid");
      daysInput.removeAttribute("aria-describedby");
      result.hidden = false;
      result.replaceChildren(
        card("Consumo proporcional · " + days + " dias", totals.consumptionCents,
          totals.vials + " frascos (" + simulation.vialsPerDay + "/dia). O horizonte é contábil, não uma duração recomendada."),
        card("Compra em caixas fechadas", totals.purchaseCents,
          totals.boxes + " caixas de " + product.nVials + " frascos. Sobra: " + totals.leftover + " frascos. PF com ICMS 20%; não é cotação.")
      );
    } catch (exception) {
      error.textContent = exception.message;
      error.hidden = false;
      result.hidden = true;
      daysInput.setAttribute("aria-invalid", "true");
      daysInput.setAttribute("aria-describedby", "amr-calc-error");
    }
  }

  if (data && Array.isArray(data.products) && Array.isArray(data.simulations)) {
    select.addEventListener("change", update);
    daysInput.addEventListener("input", update);
    update();
  } else {
    select.disabled = true;
    daysInput.disabled = true;
    error.textContent = "Os dados do simulador não carregaram. Os valores estáticos permanecem disponíveis abaixo e na tabela.";
    error.hidden = false;
  }
  doc.getElementById("amr-print").addEventListener("click", () => root.print());
  doc.querySelectorAll('a[href^="#amr-ref-"]').forEach(link => {
    link.addEventListener("click", () => {
      const reference = doc.getElementById(link.getAttribute("href").slice(1));
      const disclosure = reference && reference.closest("details");
      if (disclosure) disclosure.open = true;
    });
  });
})(typeof window === "object" ? window : null);
