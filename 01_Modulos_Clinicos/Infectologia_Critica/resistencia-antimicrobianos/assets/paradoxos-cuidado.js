(function (root) {
  "use strict";
  const MAX_CENTS = 10000000000;
  function roundedDivision(numerator, denominator) {
    return Number((2n * numerator + denominator) / (2n * denominator));
  }
  function calculate(baseCents, reductionBps, cashBps, investmentCents) {
    if (![baseCents, reductionBps, cashBps, investmentCents].every(Number.isSafeInteger) ||
        baseCents < 0 || baseCents > MAX_CENTS || investmentCents < 0 || investmentCents > MAX_CENTS ||
        reductionBps < 0 || reductionBps > 10000 || cashBps < 0 || cashBps > 10000) {
      throw new RangeError("Informe valores de R$ 0 a R$ 100 milhões e percentuais de 0 a 100, com até duas casas decimais.");
    }
    const base = BigInt(baseCents), reduction = BigInt(reductionBps), cash = BigInt(cashBps);
    const grossCents = roundedDivision(base * reduction, 10000n);
    const releasedCents = roundedDivision(base * reduction * cash, 100000000n);
    return {
      grossCents, releasedCents, noncashCents: grossCents - releasedCents,
      netCents: releasedCents - investmentCents,
      breakEvenPercent: investmentCents === 0 ? 0 : baseCents === 0 || cashBps === 0 ? null :
        investmentCents * 1000000 / (baseCents * cashBps)
    };
  }
  function formatThreshold(value) {
    if (value > 0 && value < 0.01) return "menor que 0,01%";
    if (value === 0) return "0%";
    return "aproximadamente " + new Intl.NumberFormat("pt-BR", {maximumFractionDigits:2}).format(value) + "%";
  }
  if (typeof module === "object" && module.exports) module.exports = {calculate, formatThreshold};
  if (!root || !root.document) return;
  const doc = root.document;
  const ids = ["px-base", "px-reduction", "px-cash", "px-investment"];
  const fields = ids.map(id => doc.getElementById(id));
  const result = doc.getElementById("px-results");
  const error = doc.getElementById("px-error");
  const money = value => new Intl.NumberFormat("pt-BR", {style:"currency",currency:"BRL"}).format(value / 100);
  function scaledValue(field) {
    if (!/^\d+(?:\.\d{1,2})?$/.test(field.value)) throw new RangeError("Preencha os quatro campos com números não negativos e até duas casas decimais.");
    return Math.round(Number(field.value) * 100);
  }
  function card(title, cents, explanation, className) {
    const article = doc.createElement("article");
    const heading = doc.createElement("h4"), amount = doc.createElement("span"), text = doc.createElement("p");
    article.className = className || "";
    heading.textContent = title;
    amount.className = "px-amount";
    amount.textContent = money(cents);
    text.textContent = explanation;
    article.append(heading, amount, text);
    return article;
  }
  function update() {
    try {
      const values = fields.map(scaledValue);
      const totals = calculate(...values);
      error.hidden = true;
      fields.forEach(field => {field.removeAttribute("aria-invalid");field.removeAttribute("aria-describedby");});
      result.hidden = false;
      result.replaceChildren(
        card("Consumo evitável proposto", totals.grossCents, "Hipótese a validar em auditoria; não é desperdício já demonstrado."),
        card("Dinheiro potencialmente liberado", totals.releasedCents, "Depende de efetiva redução de desembolso no mesmo período."),
        card("Parcela sem liberação de caixa", totals.noncashCents, "Pode representar capacidade ou outros recursos; não deve ser contada como dinheiro disponível."),
        card(totals.netCents < 0 ? "Necessidade adicional de financiamento" : "Saldo após o investimento", Math.abs(totals.netCents),
          totals.netCents < 0 ? "O investimento supera a liberação de caixa. Isso não determina seu valor clínico." :
          "Disponibilidade hipotética mensal após " + money(values[3]) + " de investimento; não é economia comprovada.",
          "px-net" + (totals.netCents < 0 ? " px-negative" : ""))
      );
      const equilibrium = doc.createElement("p");
      equilibrium.className = "px-break-even";
      equilibrium.textContent = totals.breakEvenPercent === null ? "Não há equilíbrio financeiro por essa via quando a base ou a fração realizável em caixa é zero." :
        totals.breakEvenPercent > 100 ? "O investimento não se paga apenas por essa base, mesmo que toda a parcela fosse evitável. Requer outra fonte de financiamento." :
        "Parcela evitável necessária para equilíbrio neste modelo: " + formatThreshold(totals.breakEvenPercent) + ". É um limite contábil, não uma meta de redução do cuidado.";
      result.append(equilibrium);
    } catch (exception) {
      error.textContent = exception.message;
      error.hidden = false;
      result.hidden = true;
      fields.forEach(field => {field.setAttribute("aria-describedby", "px-error");field.setAttribute("aria-invalid", "true");});
    }
  }
  const scenarios = {base:[100000,20,70,10000],capacity:[100000,20,0,10000],adverse:[100000,5,50,10000]};
  fields.forEach(field => field.addEventListener("input", update));
  doc.querySelectorAll("[data-px-scenario]").forEach(button => button.addEventListener("click", () => {
    const values = scenarios[button.dataset.pxScenario];
    fields.forEach((field,index) => {field.value = String(values[index]);});
    update();
  }));
  doc.querySelectorAll('a[href^="#px-ref-"]').forEach(link => link.addEventListener("click", () => {
    const target = doc.getElementById(link.getAttribute("href").slice(1));
    const disclosure = target && target.closest("details");
    if (disclosure) disclosure.open = true;
  }));
  update();
})(typeof window === "object" ? window : null);
