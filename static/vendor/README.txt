viz-global.js  —  Viz.js 3.31.0 (npm package @viz-js/viz), Copyright (c) Michael Daines, MIT licence.
It is Graphviz (https://graphviz.org) compiled to WebAssembly so it runs inside the browser.
It is stored here (instead of loaded from a CDN) so the project works without internet.

Usage in this project (static/js/diagram.js):
    Viz.instance().then(viz => viz.renderSVGElement(dotText))

To update it:  npm install @viz-js/viz  and copy node_modules/@viz-js/viz/dist/viz-global.js here.
