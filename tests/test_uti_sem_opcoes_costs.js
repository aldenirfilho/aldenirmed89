"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const base = path.join(__dirname, "../01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos");
const data = JSON.parse(fs.readFileSync(path.join(base, "data/custos-antibacterianos-2026-12.json"), "utf8"));
const { calculate } = require(path.join(base, "assets/uti-sem-opcoes.js"));
const product = id => data.products.find(item => item.id === id);

// Known accounting results independently checked against CMED box prices.
assert.deepEqual(calculate(product("torgena"), 3, 14), {
  vials: 42, boxes: 5, leftover: 8, consumptionCents: 3646604, purchaseCents: 4341195
});
assert.deepEqual(calculate(product("zerbaxa"), 6, 14), {
  vials: 84, boxes: 9, leftover: 6, consumptionCents: 3928806, purchaseCents: 4209435
});
assert.deepEqual(calculate(product("recarbrio"), 4, 14), {
  vials: 56, boxes: 3, leftover: 19, consumptionCents: 3556282, purchaseCents: 4762878
});
assert.deepEqual(calculate(product("amp_sulb_blau"), 9, 14), {
  vials: 126, boxes: 7, leftover: 14, consumptionCents: 872556, purchaseCents: 969507
});
// Half-cent display rounding, exact full box and invalid horizons.
assert.equal(calculate({boxPriceCents: 101, nVials: 2}, 1, 1).consumptionCents, 51);
assert.deepEqual(calculate(product("torgena"), 3, 10), {
  vials: 30, boxes: 3, leftover: 0, consumptionCents: 2604717, purchaseCents: 2604717
});
for (const days of [0, -1, 1.5, 61, NaN, Infinity, "14", null]) {
  assert.throws(() => calculate(product("torgena"), 3, days), RangeError);
}
assert.equal(calculate(product("torgena"), 3, 60).vials, 180);
const js = fs.readFileSync(path.join(base, "data/custos-antibacterianos-2026-12.js"), "utf8");
assert.deepEqual(JSON.parse(js.slice("window.AMR_COST_DATA = ".length).trim().replace(/;$/, "")), data);
assert.equal(data.unconfirmed.unasyn.price, null);
console.log("Cost calculations, rounding, input limits and data parity passed.");
