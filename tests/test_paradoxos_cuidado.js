"use strict";
const assert = require("node:assert/strict");
const {calculate,formatThreshold} = require("../01_Modulos_Clinicos/Infectologia_Critica/resistencia-antimicrobianos/assets/paradoxos-cuidado.js");

const base = calculate(10000000, 2000, 7000, 1000000);
assert.deepEqual([base.grossCents,base.releasedCents,base.noncashCents,base.netCents], [2000000,1400000,600000,400000]);
assert.ok(Math.abs(base.breakEvenPercent - 100 / 7) < 1e-12);
assert.deepEqual(calculate(10000000,2000,0,1000000), {
  grossCents:2000000,releasedCents:0,noncashCents:2000000,netCents:-1000000,breakEvenPercent:null
});
assert.deepEqual(calculate(10000000,500,5000,1000000), {
  grossCents:500000,releasedCents:250000,noncashCents:250000,netCents:-750000,breakEvenPercent:20
});
assert.deepEqual(calculate(0,0,0,0), {
  grossCents:0,releasedCents:0,noncashCents:0,netCents:0,breakEvenPercent:0
});
assert.equal(calculate(10000000,10000,1000,2000000).breakEvenPercent,200);
// Half-cent rounding must not become an intermediate base for the cash calculation.
assert.equal(calculate(1,5000,5000,0).grossCents,1);
assert.equal(calculate(1,5000,5000,0).releasedCents,0);
assert.equal(calculate(10000000000,10000,10000,0).releasedCents,10000000000);
assert.equal(calculate(10000000000,10000,10000,0).netCents,10000000000);
assert.equal(formatThreshold(calculate(10000000000,2000,10000,100).breakEvenPercent),"menor que 0,01%");
assert.equal(formatThreshold(0),"0%");
assert.equal(formatThreshold(20),"aproximadamente 20%");
for (const bad of [-1,0.5,NaN,Infinity,"100",null,10000000001]) {
  assert.throws(()=>calculate(bad,2000,7000,0),RangeError);
  assert.throws(()=>calculate(100,2000,7000,bad),RangeError);
}
for (const bad of [-1,0.5,10001,NaN,Infinity,"20"]) {
  assert.throws(()=>calculate(100,bad,7000,0),RangeError);
  assert.throws(()=>calculate(100,2000,bad,0),RangeError);
}
console.log("Paradoxos: budget scenarios, break-even, rounding and input limits passed.");
