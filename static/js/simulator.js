/* simulator.js
 * The simulation panel used on both the Simulator page and the Builder page.
 *
 * Flow:
 *   1. setDfa() shows the table, formal definition and diagram of a DFA.
 *   2. Start sends the input string to POST /api/simulate.
 *      The SERVER computes the whole run (trace + ACCEPTED/REJECTED).
 *   3. Next / Prev / Play / Pause / Reset only move a "position" k through
 *      the trace the server returned (k = number of symbols processed).
 *      The browser never decides acceptance on its own.
 */
(function () {
  "use strict";

  // ---------- small helpers ----------
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;   // textContent = safe, no HTML injection
    return node;
  }

  async function api(url, body) {
    const options = body === undefined ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    };
    let response;
    try {
      response = await fetch(url, options);
    } catch (e) {
      throw { errors: ["Cannot reach the server. Is `python app.py` still running?"] };
    }
    let data;
    try { data = await response.json(); } catch (e) { data = null; }
    if (!response.ok || !data || !data.ok) {
      throw { errors: (data && data.errors) || ["Server error (HTTP " + response.status + ")."] };
    }
    return data;
  }

  function showErrors(box, errors, title) {
    box.replaceChildren();
    if (!errors || errors.length === 0) { box.hidden = true; return; }
    box.appendChild(el("strong", "", title || "Please fix the following:"));
    const ul = el("ul");
    errors.forEach(function (msg) { ul.appendChild(el("li", "", msg)); });
    box.appendChild(ul);
    box.hidden = false;
  }

  function renderTable(container, dfa) {
    const table = el("table", "delta-table");
    const head = el("tr");
    head.appendChild(el("th", "", "δ"));
    dfa.alphabet.forEach(function (a) { head.appendChild(el("th", "mono", a)); });
    table.appendChild(el("thead")).appendChild(head);
    const body = el("tbody");
    dfa.table.rows.forEach(function (row) {
      const tr = el("tr", row.is_accept ? "is-accept" : "");
      tr.dataset.state = row.state;
      const mark = (row.is_start ? "→ " : "") + (row.is_accept ? "* " : "");
      tr.appendChild(el("td", "", mark + row.state));
      row.next.forEach(function (n, i) {
        const td = el("td", "", n);
        td.dataset.symbol = dfa.alphabet[i];
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
    table.appendChild(body);
    container.replaceChildren(table);
  }

  function renderFormal(container, dfa) {
    const f = dfa.formal;
    container.replaceChildren();
    container.appendChild(el("p", "math big", f.tuple));
    const dl = el("dl", "formal-list");
    [["Q", f.Q], ["Σ", f.Sigma], ["q0", f.q0], ["F", f.F], ["δ", f.delta_signature]].forEach(function (pair) {
      dl.appendChild(el("dt", "", pair[0]));
      dl.appendChild(el("dd", "", pair[1]));
    });
    container.appendChild(dl);
    const details = el("details");
    details.appendChild(el("summary", "small", "Show all " + f.delta.length + " values of δ"));
    const list = el("ul", "mono small");
    f.delta.forEach(function (line) { list.appendChild(el("li", "", line)); });
    details.appendChild(list);
    container.appendChild(details);

    const map = el("div", "formal-map");
    map.innerHTML =
      "<strong>In the code:</strong> Q → <code>states</code>, Σ → <code>alphabet</code>, " +
      "δ → <code>transitions[state][symbol]</code>, q0 → <code>start_state</code>, " +
      "F → <code>accept_states</code> (see <code>dfa_engine.py</code>).";
    container.appendChild(map);
  }

  // ---------- the panel ----------
  function createPanel(root) {
    const $ = function (sel) { return root.querySelector(sel); };
    // Parts that live in the shared include but outside [data-sim-panel]
    const scope = root.parentElement;
    const parts = {
      form: $("[data-sim-form]"),
      input: $("[data-input]"),
      hint: $("[data-alphabet-hint]"),
      examples: $("[data-examples]"),
      chips: $("[data-example-chips]"),
      error: $("[data-error]"),
      status: $("[data-status]"),
      stepNo: $("[data-step-no]"),
      curState: $("[data-cur-state]"),
      curSymbol: $("[data-cur-symbol]"),
      nextState: $("[data-next-state]"),
      tape: $("[data-tape]"),
      line: $("[data-transition-line]"),
      result: $("[data-result]"),
      diagram: $("[data-diagram]"),
      speed: $("[data-speed]"),
      table: scope.querySelector("[data-table]"),
      formal: scope.querySelector("[data-formal]"),
      trace: scope.querySelector("[data-trace]"),
      btn: {},
    };
    ["start", "prev", "next", "play", "pause", "reset"].forEach(function (name) {
      parts.btn[name] = root.querySelector('[data-btn="' + name + '"]');
    });

    const state = { dfa: null, source: null, run: null, k: 0, timer: null };

    function stopTimer() {
      if (state.timer) { clearInterval(state.timer); state.timer = null; }
    }

    function updateButtons() {
      const has = !!state.run;
      const n = has ? state.run.steps.length : 0;
      parts.btn.prev.disabled = !has || state.k === 0;
      parts.btn.next.disabled = !has || state.k >= n;
      parts.btn.play.disabled = !has || state.k >= n || !!state.timer;
      parts.btn.pause.disabled = !state.timer;
      parts.btn.reset.disabled = !has;
    }

    function clearRun() {
      stopTimer();
      state.run = null;
      state.k = 0;
      parts.status.hidden = true;
      parts.tape.hidden = true;
      parts.result.hidden = true;
      parts.line.textContent = "";
      parts.trace.replaceChildren(el("li", "muted", "Press Start to see the trace."));
      showErrors(parts.error, null);
      highlightTable(null, null);
      if (state.dfa) window.DFADiagram.render(parts.diagram, state.dfa, { current: state.dfa.start_state });
      updateButtons();
    }

    function highlightTable(stateName, symbol) {
      parts.table.querySelectorAll("tr").forEach(function (tr) {
        tr.classList.toggle("is-current", !!stateName && tr.dataset.state === stateName);
        tr.querySelectorAll("td").forEach(function (td) {
          td.classList.toggle("is-active-cell",
            !!stateName && tr.dataset.state === stateName && td.dataset.symbol === symbol);
        });
      });
    }

    function buildTrace(run) {
      parts.trace.replaceChildren();
      const first = el("li", "", "Step 0: Current State " + run.start_state + " — Initial State" +
        (run.is_empty ? " (input is ε, no symbols to read)" : ""));
      parts.trace.appendChild(first);
      run.steps.forEach(function (s) {
        parts.trace.appendChild(el("li", "",
          "Step " + s.step + ": read '" + s.symbol + "'   " +
          s.current_state + " --" + s.symbol + "--> " + s.next_state));
      });
      parts.trace.appendChild(el("li", "final",
        "Final State: " + run.final_state + "   Result: " + run.result));
    }

    // Draw everything for position k (k symbols have been processed).
    function show(k) {
      const run = state.run;
      const n = run.steps.length;
      state.k = Math.max(0, Math.min(k, n));
      k = state.k;
      const last = k > 0 ? run.steps[k - 1] : null;
      const here = run.path[k];
      const done = k === n;

      parts.status.hidden = false;
      parts.stepNo.textContent = k + " / " + n;
      parts.curState.textContent = last ? last.current_state : here;
      parts.curSymbol.textContent = last ? last.symbol : "–";
      parts.nextState.textContent = last ? last.next_state : "–";

      // Tape: processed | just read | remaining
      parts.tape.hidden = false;
      parts.tape.replaceChildren();
      if (n === 0) {
        parts.tape.appendChild(el("span", "cell empty", "ε"));
      } else {
        run.input.split("").forEach(function (ch, i) {
          let cls = "cell";
          if (i < k - 1) cls += " done";
          else if (i === k - 1) cls += " active";
          const cell = el("span", cls, ch);
          cell.setAttribute("aria-label",
            "symbol " + (i + 1) + ": " + ch + (i < k ? " (processed)" : " (remaining)"));
          parts.tape.appendChild(cell);
        });
      }

      parts.line.textContent = last
        ? "δ(" + last.current_state + ", " + last.symbol + ") = " + last.next_state +
          "     " + last.current_state + " --" + last.symbol + "--> " + last.next_state
        : "Start in the initial state " + here + ".";

      // Trace highlight
      const items = parts.trace.children;
      for (let i = 0; i < items.length; i++) {
        items[i].classList.toggle("is-current", i === k || (done && i === items.length - 1));
      }
      if (items[k]) items[k].scrollIntoView({ block: "nearest" });

      // Result
      parts.result.hidden = false;
      parts.result.replaceChildren();
      if (done) {
        parts.result.className = "result " + (run.accepted ? "ok" : "bad");
        parts.result.appendChild(el("span", "verdict", run.result));
        parts.result.appendChild(el("span", "why",
          "Final state " + run.final_state + (run.accepted ? " ∈ F" : " ∉ F") +
          (run.is_empty ? " (empty string ε: the DFA stayed in the start state)" : "") + "."));
      } else {
        parts.result.className = "result pending";
        parts.result.appendChild(el("span", "why",
          "Processing… " + (n - k) + " symbol" + (n - k === 1 ? "" : "s") + " left."));
      }

      // Visited edges so far, for the path highlight
      const visited = new Set();
      for (let i = 0; i < k - 1; i++) {
        visited.add(run.steps[i].current_state + "\u0000" + run.steps[i].next_state);
      }
      window.DFADiagram.render(parts.diagram, state.dfa, {
        current: here,
        activeEdge: last ? [last.current_state, last.next_state] : null,
        visited: visited,
        verdict: done ? (run.accepted ? "accept" : "reject") : null,
      });
      highlightTable(last ? last.current_state : null, last ? last.symbol : null);
      if (done) stopTimer();
      updateButtons();
    }

    function markInvalidTape(input) {
      const allowed = new Set(state.dfa.alphabet);
      parts.tape.hidden = false;
      parts.tape.replaceChildren();
      input.split("").forEach(function (ch) {
        parts.tape.appendChild(el("span", "cell" + (allowed.has(ch) ? "" : " invalid"),
          ch === " " ? "␣" : ch));
      });
    }

    async function start() {
      if (!state.dfa) return;
      const input = parts.input.value;
      clearRun();
      const body = Object.assign({ input: input }, state.source);
      try {
        const data = await api("/api/simulate", body);
        state.run = data.result;
        buildTrace(state.run);
        show(0);
      } catch (err) {
        showErrors(parts.error, err.errors, "Invalid input — the string was not simulated");
        if (input) markInvalidTape(input);
        updateButtons();
      }
    }

    function play() {
      if (!state.run || state.timer) return;
      if (state.k >= state.run.steps.length) return;
      state.timer = setInterval(function () {
        if (state.k >= state.run.steps.length) { stopTimer(); updateButtons(); return; }
        show(state.k + 1);
      }, Number(parts.speed.value) || 800);
      updateButtons();
    }

    // ---------- wire up events ----------
    parts.form.addEventListener("submit", function (e) { e.preventDefault(); start(); });
    parts.btn.next.addEventListener("click", function () { stopTimer(); show(state.k + 1); });
    parts.btn.prev.addEventListener("click", function () { stopTimer(); show(state.k - 1); });
    parts.btn.play.addEventListener("click", play);
    parts.btn.pause.addEventListener("click", function () { stopTimer(); updateButtons(); });
    parts.btn.reset.addEventListener("click", function () { stopTimer(); show(0); });
    parts.speed.addEventListener("change", function () {
      if (state.timer) { stopTimer(); play(); }
    });
    // Editing the string invalidates the old run.
    parts.input.addEventListener("input", function () { if (state.run) clearRun(); });

    // Keyboard shortcuts (ignored while typing in a text field)
    document.addEventListener("keydown", function (e) {
      if (!state.run || root.offsetParent === null) return;
      const tag = (e.target.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (e.key === "ArrowRight") { e.preventDefault(); parts.btn.next.click(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); parts.btn.prev.click(); }
      else if (e.key === " " && tag !== "button") { e.preventDefault(); state.timer ? parts.btn.pause.click() : play(); }
      else if (e.key === "r" || e.key === "R") { parts.btn.reset.click(); }
    });

    return {
      /** dfa = described DFA from the API; source = {dfa_id: ...} or {dfa: ...} */
      setDfa: function (dfa, source, examples) {
        state.dfa = dfa;
        state.source = source;
        parts.hint.textContent = "Alphabet Σ = {" + dfa.alphabet.join(", ") + "}. Other symbols are reported as invalid.";
        renderTable(parts.table, dfa);
        renderFormal(parts.formal, dfa);
        parts.chips.replaceChildren();
        (examples || []).forEach(function (s) {
          const chip = el("button", "chip", s === "" ? "ε" : s);
          chip.type = "button";
          chip.title = "Simulate " + (s === "" ? "the empty string" : s);
          chip.addEventListener("click", function () { parts.input.value = s; start(); });
          parts.chips.appendChild(chip);
        });
        parts.examples.hidden = !(examples && examples.length);
        clearRun();
      },
      start: start,
    };
  }

  // ---------- Simulator page ----------
  async function initSimulatorPage() {
    const panel = createPanel(document.querySelector("[data-sim-panel]"));
    const pickers = Array.from(document.querySelectorAll(".pick"));
    const about = {
      name: document.querySelector("[data-about-name]"),
      language: document.querySelector("[data-about-language]"),
      explanation: document.querySelector("[data-about-explanation]"),
      states: document.querySelector("[data-about-states]"),
      acc: document.querySelector("[data-about-acc]"),
      rej: document.querySelector("[data-about-rej]"),
    };
    const fmt = function (list) {
      return list.map(function (s) { return s === "" ? "ε" : s; }).join(",  ");
    };

    async function choose(id) {
      pickers.forEach(function (p) { p.setAttribute("aria-checked", String(p.dataset.dfaId === id)); });
      try {
        const data = await api("/api/dfas/" + encodeURIComponent(id));
        const d = data.dfa;
        about.name.textContent = d.name;
        about.language.textContent = d.language;
        about.explanation.textContent = d.explanation;
        about.states.replaceChildren();
        Object.keys(d.state_meanings).forEach(function (s) {
          const li = el("li");
          li.appendChild(el("strong", "mono", s + ": "));
          li.appendChild(document.createTextNode(d.state_meanings[s]));
          about.states.appendChild(li);
        });
        about.acc.textContent = fmt(d.accepted_examples);
        about.rej.textContent = fmt(d.rejected_examples);
        panel.setDfa(d, { dfa_id: id }, d.accepted_examples.concat(d.rejected_examples).slice(0, 8));
        history.replaceState(null, "", "?dfa=" + encodeURIComponent(id));
      } catch (err) {
        about.name.textContent = "Could not load DFA";
        about.explanation.textContent = (err.errors || []).join(" ");
      }
    }

    pickers.forEach(function (p) {
      p.addEventListener("click", function () { choose(p.dataset.dfaId); });
    });
    const wanted = new URLSearchParams(location.search).get("dfa");
    const valid = pickers.some(function (p) { return p.dataset.dfaId === wanted; });
    choose(valid ? wanted : pickers[0].dataset.dfaId);
  }

  window.DFASim = {
    api: api,
    el: el,
    showErrors: showErrors,
    createPanel: createPanel,
    initSimulatorPage: initSimulatorPage,
  };
})();
