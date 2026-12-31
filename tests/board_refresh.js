// Run the template's actual timer callbacks with a deterministic clock.
const assert = require("node:assert/strict");
const vm = require("node:vm");
const html = require("node:fs").readFileSync("tools/board.html", "utf8");
const script = html.slice(html.indexOf("// Watch mode"), html.lastIndexOf("</script>"));

function board(run) {
  const timers = [];
  const context = {
    run, state: {}, fallback: {}, confirmClear: false, reloads: 0,
    document: { addEventListener() {} },
    window: { addEventListener() {} },
    saved: true, reviewCount: () => 1,
    location: { reload() { context.reloads++; } },
    getSelection: () => context.selection || "",
    setInterval(fn, ms) { timers.push({fn, ms}); }
  };
  vm.runInNewContext(script, context);
  return {context, timers};
}

assert.deepEqual(board({}).timers, []);
for (const [run, delay] of [[{resumable:true}, 10000], [{live:true}, 5000]]) {
  const {context: c, timers} = board(run);
  assert.deepEqual(timers.map(t => t.ms), [delay]);
  const tick = timers[0].fn;
  for (const [obj, key, value] of [
    [c.state, "paused", true], [c.document, "hidden", true],
    [c.document, "activeElement", {tagName:"TEXTAREA"}],
    [c.document, "activeElement", {tagName:"INPUT"}],
    [c, "confirmClear", true], [c.fallback, "open", true], [c, "selection", "text"]
  ]) {
    obj[key] = value;
    tick();
    assert.equal(c.reloads, 0, key);
    obj[key] = null;
  }
  c.saved = false;
  tick();
  assert.equal(c.reloads, 0);
  c.saved = true;
  tick();
  assert.equal(c.reloads, 1);
}

// Title-only boards still need the base revision to isolate browser notes.
const keys = html.slice(html.indexOf("const legacyKey"), html.indexOf("let saved ="));
function storageKey(run) {
  return vm.runInNewContext(keys + "\nKEY", {run, location: {pathname: "/run.html"}});
}
const implicit = {run_id: "A", title: "A", base: "v1", explicit_run_id: false};
assert.notEqual(storageKey(implicit), storageKey({...implicit, base:"v2"}));
const stable = {...implicit, explicit_run_id: true};
assert.equal(storageKey(stable), storageKey({...stable, title:"B"}));
