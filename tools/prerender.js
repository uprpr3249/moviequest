// Run the page scripts of one language at build time and write out what each page shows.
// Called by tools/build.py: node tools/prerender.js IN.json OUT.json
// IN: {data, site, bodies:{templateId:text}, pages:{templateId:html}, routes:[id]}
// OUT: {pages:{id:html}, flat:[...], parts:[...], groups:[...]}
const fs = require("fs"), vm = require("vm");
const inp = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));

// A stand-in for any DOM object the scripts touch at load time but that no page needs.
const any = new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.toPrimitive ? () => "" : k === "length" ? 0 : any),
  set: () => true,
  apply: () => any,
});
const app = { innerHTML: "" };
const document = {
  body: { dataset: { page: "top" }, appendChild() {} },
  documentElement: { style: {} },
  getElementById(id) {
    if (id === "app") return app;
    if (id in inp.bodies) return { content: { textContent: inp.bodies[id] } };
    if (id in inp.pages) return { innerHTML: inp.pages[id] };
    return null;
  },
  createElement: () => any,
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener() {},
};
const store = { getItem: () => null, setItem() {}, removeItem() {} };
const ctx = {
  MQ_PRERENDER: true, document, navigator: {}, console,
  location: { hash: "", pathname: "/" },
  sessionStorage: store, localStorage: store,
  addEventListener() {}, setTimeout() {}, clearTimeout() {}, requestAnimationFrame() {},
  matchMedia: () => ({ matches: false }), scrollTo() {},
  JSON, Math, String, Date, Promise, Object, Array, RegExp,
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(inp.data + "\nthis.PARTS=PARTS;this.GLOSSARY=GLOSSARY;", ctx);
vm.runInContext(inp.site, ctx);

const out = { pages: {}, flat: [], parts: [], groups: [] };
for (const id of inp.routes) {
  app.innerHTML = "";
  ctx.MQ_GO(id);
  out.pages[id] = app.innerHTML;
}
for (const p of ctx.PARTS) {
  out.parts.push({ id: p.id, label: p.label, name: p.name, desc: p.desc, c: p.c });
  for (const g of p.groups || []) out.groups.push({ id: g.id, title: g.title, summary: g.summary || "", part: p.id });
  for (const a of p.articles)
    out.flat.push({
      id: a.id, num: a.num, title: a.title, sub: a.sub || "", summary: a.summary || "",
      pub: !!a.pub, body: a.body || "", part: p.id, group: a.group ? a.group.id : null, index: a.index,
    });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
