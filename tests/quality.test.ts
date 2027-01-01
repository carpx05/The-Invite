import assert from "node:assert/strict";
import { test } from "node:test";
import { forcedTier, pickTier, stepDown } from "../lib/quality.ts";

const desktop = { webgl2: true, touch: false, saveData: false, memoryGb: 16, cores: 12 };

test("tier follows the device", () => {
  assert.equal(pickTier(desktop), "high");
  assert.equal(pickTier({ ...desktop, touch: true }), "balanced");
  assert.equal(pickTier({ ...desktop, memoryGb: undefined, cores: undefined }), "high");
  assert.equal(pickTier({ ...desktop, memoryGb: 2 }), "lite");
  assert.equal(pickTier({ ...desktop, saveData: true }), "lite");
  assert.equal(pickTier({ ...desktop, webgl2: false }), "lite");
});

test("step down and forced tiers", () => {
  assert.equal(stepDown("high"), "balanced");
  assert.equal(stepDown("balanced"), "lite");
  assert.equal(forcedTier("?q=lite"), "lite");
  assert.equal(forcedTier("?q=ultra"), null);
});
