/* diagram.js
 * Draws the state-transition diagram with Graphviz (viz.js, bundled in
 * static/vendor so it works offline).
 *
 * The DOT text is generated from the DFA's real transition table every
 * time, so the picture can never disagree with the data. This mirrors
 * to_dot() in dfa_engine.py, plus highlight options for the simulation.
 */
(function () {
  "use strict";

  const COLORS = {
    text: "#1c2233",
    start: "#4338ca",
    currentFill: "#fde68a",
    currentLine: "#b45309",
    acceptFill: "#bbf7d0",
    acceptLine: "#15803d",
    rejectFill: "#fecaca",
    rejectLine: "#b91c1c",
    visited: "#6366f1",
    active: "#dc2626",
  };

  let vizPromise = null;
  function getViz() {
    if (!vizPromise) {
      if (!window.Viz) {
        return Promise.reject(new Error("Graphviz library failed to load."));
      }
      vizPromise = window.Viz.instance();
    }
    return vizPromise;
  }

  // Escape text for use inside a double-quoted DOT string.
  function q(text) {
    return '"' + String(text).replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"';
  }

  /**
   * Build DOT text.
   * options = {
   *   current:  "q1",                         // state to fill amber
   *   activeEdge: ["q0", "q1"],               // edge being followed now (red)
   *   visited:  Set of "src\u0000dst" keys    // edges already used (indigo)
   *   verdict:  "accept" | "reject" | null    // colour the final state
   * }
   */
  function buildDot(dfa, options) {
    options = options || {};
    const accept = new Set(dfa.accept_states);
    const lines = [
      "digraph DFA {",
      "  rankdir=LR; bgcolor=transparent; pad=0.2; nodesep=0.5; ranksep=0.7;",
      '  node [shape=circle, fontname="Helvetica", fontsize=14, width=0.6, fixedsize=false, color="' + COLORS.text + '", penwidth=1.4];',
      '  edge [fontname="Helvetica", fontsize=13, color="#475569", arrowsize=0.8];',
      '  __start [shape=point, width=0.01, height=0.01, label="", color="' + COLORS.start + '"];',
    ];

    dfa.states.forEach(function (s) {
      const attrs = ["shape=" + (accept.has(s) ? "doublecircle" : "circle")];
      if (s === options.current) {
        let fill = COLORS.currentFill, line = COLORS.currentLine;
        if (options.verdict === "accept") { fill = COLORS.acceptFill; line = COLORS.acceptLine; }
        if (options.verdict === "reject") { fill = COLORS.rejectFill; line = COLORS.rejectLine; }
        attrs.push('style=filled', 'fillcolor="' + fill + '"', 'color="' + line + '"', "penwidth=2.6");
      }
      lines.push("  " + q(s) + " [" + attrs.join(", ") + "];");
    });
    lines.push('  __start -> ' + q(dfa.start_state) + ' [color="' + COLORS.start + '", penwidth=2];');

    // Merge parallel edges: δ(q0,0)=q0 and δ(q0,1)=q0 become one loop "0, 1".
    const merged = new Map();
    dfa.states.forEach(function (s) {
      dfa.alphabet.forEach(function (a) {
        const t = dfa.transitions[s][a];
        const key = s + "\u0000" + t;
        if (!merged.has(key)) merged.set(key, { src: s, dst: t, symbols: [] });
        merged.get(key).symbols.push(a);
      });
    });

    merged.forEach(function (e, key) {
      const attrs = ["label=" + q(" " + e.symbols.join(", ") + " ")];
      const isActive = options.activeEdge &&
        options.activeEdge[0] === e.src && options.activeEdge[1] === e.dst;
      if (isActive) {
        attrs.push('color="' + COLORS.active + '"', 'fontcolor="' + COLORS.active + '"', "penwidth=3");
      } else if (options.visited && options.visited.has(key)) {
        attrs.push('color="' + COLORS.visited + '"', 'fontcolor="' + COLORS.visited + '"', "penwidth=2");
      }
      lines.push("  " + q(e.src) + " -> " + q(e.dst) + " [" + attrs.join(", ") + "];");
    });

    lines.push("}");
    return lines.join("\n");
  }

  let renderCounter = 0;
  /** Render into `container`. Later calls win if two renders overlap. */
  function render(container, dfa, options) {
    const myTurn = ++renderCounter;
    return getViz().then(function (viz) {
      if (myTurn !== renderCounter) return;            // a newer render started
      const svg = viz.renderSVGElement(buildDot(dfa, options));
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", "State transition diagram of " + (dfa.name || "the DFA"));
      container.replaceChildren(svg);
    }).catch(function (err) {
      const p = document.createElement("p");
      p.className = "error-box";
      p.textContent = "Could not draw the diagram: " + err.message;
      container.replaceChildren(p);
    });
  }

  window.DFADiagram = { buildDot: buildDot, render: render };
})();
