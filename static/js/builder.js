/* builder.js
 * Custom DFA Builder page.
 *
 *   1. User types states and alphabet  ->  "Create transition table"
 *   2. User picks start state, accepting states and one next state per cell
 *   3. "Validate & build" sends the definition to the server
 *        POST /api/validate            (strict: missing transitions = errors)
 *        POST /api/complete-with-sink  (optional: missing cells -> dead state)
 *   4. If valid, the shared simulation panel is shown for the new DFA.
 */
(function () {
  "use strict";
  const api = window.DFASim.api;
  const el = window.DFASim.el;
  const showErrors = window.DFASim.showErrors;

  const $ = function (id) { return document.getElementById(id); };
  const f = {
    name: $("b-name"), states: $("b-states"), alphabet: $("b-alphabet"),
    step2: $("b-step2"), start: $("b-start"), accepts: $("b-accepts"),
    table: $("b-table"), sink: $("b-sink"), errors: $("b-errors"), success: $("b-success"),
    json: $("b-json"), sim: $("b-sim"), simTitle: $("b-sim-title"),
  };
  const panel = window.DFASim.createPanel(f.sim.querySelector("[data-sim-panel]"));

  let current = { states: [], alphabet: [] };   // what the table was built from

  function splitList(text) {
    return text.split(",").map(function (s) { return s.trim(); }).filter(function (s) { return s !== ""; });
  }

  function hideMessages() {
    showErrors(f.errors, null);
    f.success.hidden = true;
  }

  /** Read the current form into a DFA object (blank cells become ""). */
  function collect() {
    const transitions = {};
    current.states.forEach(function (s) { transitions[s] = {}; });
    f.table.querySelectorAll("select").forEach(function (sel) {
      transitions[sel.dataset.state][sel.dataset.symbol] = sel.value;
    });
    const accepts = Array.from(f.accepts.querySelectorAll("input:checked")).map(function (c) { return c.value; });
    return {
      name: f.name.value.trim() || "Custom DFA",
      states: current.states.slice(),
      alphabet: current.alphabet.slice(),
      transitions: transitions,
      start_state: f.start.value,
      accept_states: accepts,
    };
  }

  /** (Re)build the start/accept controls and the δ table. Keeps old choices. */
  function makeTable(preset) {
    hideMessages();
    const states = splitList(f.states.value);
    const alphabet = splitList(f.alphabet.value);
    const quick = [];
    if (states.length === 0) quick.push("Enter at least one state, e.g. q0, q1");
    if (alphabet.length === 0) quick.push("Enter at least one alphabet symbol, e.g. 0, 1");
    if (states.length > 50) quick.push("At most 50 states are allowed.");
    if (alphabet.length > 20) quick.push("At most 20 alphabet symbols are allowed.");
    if (quick.length) { showErrors(f.errors, quick); f.step2.hidden = true; return; }

    const old = preset || (f.step2.hidden ? null : collect());
    current = { states: states, alphabet: alphabet };

    // Start state
    f.start.replaceChildren();
    states.forEach(function (s) { f.start.appendChild(new Option(s, s)); });
    if (old && states.indexOf(old.start_state) >= 0) f.start.value = old.start_state;

    // Accepting states
    f.accepts.replaceChildren();
    const oldAcc = new Set(old ? old.accept_states : []);
    states.forEach(function (s, i) {
      const id = "acc-" + i;
      const label = el("label");
      label.htmlFor = id;
      const box = el("input");
      box.type = "checkbox"; box.id = id; box.value = s; box.checked = oldAcc.has(s);
      label.appendChild(box);
      label.appendChild(el("span", "mono", s));
      f.accepts.appendChild(label);
    });

    // δ table: rows = states, columns = symbols
    const table = el("table", "delta-table");
    const head = el("tr");
    head.appendChild(el("th", "", "δ"));
    alphabet.forEach(function (a) { head.appendChild(el("th", "mono", a)); });
    table.appendChild(el("thead")).appendChild(head);
    const body = el("tbody");
    states.forEach(function (s) {
      const tr = el("tr");
      tr.appendChild(el("td", "", s));
      alphabet.forEach(function (a) {
        const td = el("td");
        const sel = el("select");
        sel.dataset.state = s; sel.dataset.symbol = a;
        sel.setAttribute("aria-label", "δ(" + s + ", " + a + ")");
        sel.appendChild(new Option("—", ""));
        states.forEach(function (t) { sel.appendChild(new Option(t, t)); });
        const prev = old && old.transitions && old.transitions[s] && old.transitions[s][a];
        if (prev && states.indexOf(prev) >= 0) sel.value = prev;
        sel.classList.toggle("missing", !sel.value);
        sel.addEventListener("change", function () { sel.classList.toggle("missing", !sel.value); });
        td.appendChild(sel);
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
    table.appendChild(body);
    f.table.replaceChildren(table);
    f.step2.hidden = false;
  }

  /** Put a full DFA object into the form. */
  function loadIntoForm(dfa) {
    f.name.value = dfa.name || "";
    f.states.value = (dfa.states || []).join(", ");
    f.alphabet.value = (dfa.alphabet || []).join(", ");
    makeTable(dfa);
  }

  async function build() {
    hideMessages();
    const dfa = collect();
    const url = f.sink.checked ? "/api/complete-with-sink" : "/api/validate";
    try {
      const data = await api(url, { dfa: dfa });
      const d = data.dfa;
      if (data.sink_state) {
        loadIntoForm(d);                          // show the added dead state in the form
        f.sink.checked = true;
      }
      const core = {
        name: d.name, states: d.states, alphabet: d.alphabet, transitions: d.transitions,
        start_state: d.start_state, accept_states: d.accept_states,
      };
      f.success.textContent = "✓ Valid DFA with " + d.states.length + " states and " +
        d.alphabet.length + " symbols." +
        (data.sink_state ? " Missing transitions were sent to the new dead state '" + data.sink_state + "'." : "");
      f.success.hidden = false;
      f.simTitle.textContent = "Simulate: " + d.name;
      f.sim.hidden = false;
      panel.setDfa(d, { dfa: core }, []);
      f.json.value = JSON.stringify(core, null, 2);
      f.sim.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (err) {
      f.sim.hidden = true;
      showErrors(f.errors, err.errors, "This is not a valid DFA yet:");
    }
  }

  // ---------- buttons ----------
  $("b-make-table").addEventListener("click", function () { makeTable(); });
  $("b-build").addEventListener("click", build);
  $("b-example").addEventListener("click", function () {
    f.sink.checked = false;
    loadIntoForm({
      name: "Even number of 1s (custom copy)",
      states: ["q0", "q1"],
      alphabet: ["0", "1"],
      transitions: { q0: { "0": "q0", "1": "q1" }, q1: { "0": "q1", "1": "q0" } },
      start_state: "q0",
      accept_states: ["q0"],
    });
  });
  $("b-clear").addEventListener("click", function () {
    f.name.value = ""; f.states.value = ""; f.alphabet.value = ""; f.json.value = "";
    f.step2.hidden = true; f.sim.hidden = true; f.sink.checked = false;
    current = { states: [], alphabet: [] };
    hideMessages();
  });
  $("b-export").addEventListener("click", function () {
    if (f.step2.hidden) { showErrors(f.errors, ["Create the transition table first."]); return; }
    f.json.value = JSON.stringify(collect(), null, 2);
  });
  $("b-import").addEventListener("click", function () {
    hideMessages();
    let dfa;
    try { dfa = JSON.parse(f.json.value); } catch (e) {
      showErrors(f.errors, ["That text is not valid JSON: " + e.message]); return;
    }
    if (!dfa || typeof dfa !== "object" || !Array.isArray(dfa.states) || !Array.isArray(dfa.alphabet)) {
      showErrors(f.errors, ['JSON must contain "states" and "alphabet" lists.']); return;
    }
    loadIntoForm(dfa);
  });
})();
