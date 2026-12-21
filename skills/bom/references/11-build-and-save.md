# 11. Build and Save

Assemble all data into `reports/{TICKER}_{PRODUCT_SLUG}_bom.json` (every reported figure with its `id`; every cost with value, basis, source and date) and generate the HTML from it with a script (`references/data-access.md` Section 8.1). Copy the `<style>` block of `references/report-template.html` verbatim and append the short block below. BOM, bridge and sensitivity tables are not time series, so the columns-are-periods convention does not apply to them (`references/design-system.md`, Table Conventions); the supplier financial tables do follow it.

**Report order:**

1. A print button: `<div class="toolbar"><button type="button" id="print-btn">Download as PDF</button></div>`.
2. Title "{Company} ({TICKER}) — {Product} Bill of Materials" and the meta line: date, configuration, cost sources and their dates.
3. **Bottom-line block**: the call on what this BOM says about the product's margin and its largest cost or sourcing risk; three supporting numbers (estimates marked "est."); what would change the view.
4. **Exploded view** (Step 10), captioned "Schematic exploded view, not to scale and not a depiction of the actual internal layout", then the cost sources.
5. **Summary**: a table of list price, blended revenue per unit, total estimated BOM with its range and basis, costed share, BOM as % of list price, implied margin, reported margin, and units with their basis. Each row states its basis.
6. **BOM breakdown**: one inline SVG chart, a single horizontal 100% bar with one segment per component in descending cost order, each wide-enough segment labelled with its # and share, "Other" in gray and "Unallocated" in a dashed outline. Then the component table (`id="bom-table"`): #, Component, Subsystem, Supplier(s), Sourcing, Est. unit cost (range if sources disagree), % of BOM, Basis, Source and date. Costed components first, then "Other components", then "Unallocated". If the total is derived, add a short table of each derivation and which was used.
7. **Implied vs. reported margin**: the bridge table and an inline SVG waterfall, the residual as its own bar.
8. **Component cost sensitivity**: the gross-margin table and the EPS table as shaded heatmap tables, and an inline SVG of sorted horizontal bars for the +10% case.
9. **Generation-over-generation** (if any).
10. **Supplier exposure**: supplier, component(s), estimated revenue from the product, % of supplier revenue, disclosed concentration, gross margin, coverage.
11. **Sourcing risk**: single-source components, known second sources, in-sourcing.
12. **Expert views** (only if calls were available).
13. **Data quality and limitations**: costed share, whether the total is published or derived, teardown age, configuration, unit and price basis, whether source pages were opened, suppliers not pulled, the bridge residual.
14. **Sources**, including excluded figures and why.
15. **Next steps**.
16. **Appendix: component detail** (`<div id="appendix">`): one static `<section class="detail" id="detail-c{n}">` per component with its description, every cost source, sourcing status and second sources, and, for a covered supplier, its 8-quarter table (revenue, gross margin, pricing series) with citation links and its estimated dependence on this product.
17. The overlay shell `<div id="overlay"><div id="overlay-panel"><button type="button" id="overlay-close" aria-label="Close">&times;</button></div></div>`, then the footer.

**Interaction.** Mark every element that should open a component's detail with `data-detail="detail-c{n}"`: its table row, its bar segment, and its part and label in the exploded view (which also share `data-id`). Sortable header cells carry `data-sortable="text"` or `data-sortable="num"`, and numeric cells carry the raw number in `data-sort`. The "Other" and "Unallocated" rows carry `data-fixed` so they stay last. This is the same overlay pattern `/supply-chain` uses: detail sections are static markup that the script moves into the overlay and back.

```css
.toolbar { text-align: right; }
.toolbar button { font: inherit; font-size: var(--fs-small); padding: 6px 12px; border: 1px solid var(--mid-gray); background: #fff; color: var(--navy); border-radius: 4px; cursor: pointer; }
#bom-table th[data-sortable], [data-detail] { cursor: pointer; }
#appendix .detail { display: none; }
#overlay { position: fixed; inset: 0; background: rgba(27, 42, 74, 0.55); display: none; z-index: 10; overflow-y: auto; padding: 32px 16px; }
#overlay.open { display: block; }
#overlay-panel { background: #fff; max-width: 960px; margin: 0 auto; padding: 20px 28px 28px; position: relative; }
#overlay-panel .detail { display: block; }
#overlay-close { position: absolute; top: 10px; right: 14px; font: inherit; font-size: var(--fs-h3); border: 0; background: none; color: var(--dark-gray); cursor: pointer; }
@media print { .toolbar, #overlay { display: none !important; } #appendix .detail { display: block; break-inside: avoid; } }
```

```javascript
// Sorting reorders the existing rows; opening detail moves an existing static section. No HTML is built in script.
function sortTable(table, col, numeric) {
  var body = table.tBodies[0], dir = table.getAttribute("data-dir") === "asc" ? "desc" : "asc";
  var rows = Array.prototype.slice.call(body.rows).filter(function (r) { return !r.hasAttribute("data-fixed"); });
  var fixed = Array.prototype.slice.call(body.rows).filter(function (r) { return r.hasAttribute("data-fixed"); });
  var key = function (r) {
    var c = r.cells[col], v = c.getAttribute("data-sort") || c.textContent;
    return numeric ? parseFloat(v) || 0 : v.toLowerCase();
  };
  rows.sort(function (a, b) { var x = key(a), y = key(b); return (x < y ? -1 : x > y ? 1 : 0) * (dir === "asc" ? 1 : -1); });
  rows.concat(fixed).forEach(function (r) { body.appendChild(r); });   // "Other" and "Unallocated" stay last
  table.setAttribute("data-dir", dir);
}
function openDetail(id) {
  var sec = document.getElementById(id);
  if (!sec) return;
  closeDetail();
  document.getElementById("overlay-panel").appendChild(sec);
  document.getElementById("overlay").classList.add("open");
}
function closeDetail() {
  var sec = document.getElementById("overlay-panel").querySelector(".detail");
  if (sec) document.getElementById("appendix").appendChild(sec);
  document.getElementById("overlay").classList.remove("open");
}
document.addEventListener("DOMContentLoaded", function () {
  var table = document.getElementById("bom-table");
  Array.prototype.forEach.call(table.tHead.rows[0].cells, function (th, i) {
    if (!th.hasAttribute("data-sortable")) return;
    th.addEventListener("click", function () { sortTable(table, i, th.getAttribute("data-sortable") === "num"); });
  });
  var openers = document.querySelectorAll("[data-detail]");            // table rows, bar segments, exploded-view parts and labels
  Array.prototype.forEach.call(openers, function (el) {
    el.addEventListener("click", function () { openDetail(el.getAttribute("data-detail")); });
    el.addEventListener("keydown", function (ev) { if (ev.key === "Enter") openDetail(el.getAttribute("data-detail")); });
  });
  var pairs = document.querySelectorAll(".xv-part, .xv-label");        // hover links a part with its label
  Array.prototype.forEach.call(pairs, function (el) {
    var set = function (on) {
      Array.prototype.forEach.call(document.querySelectorAll('[data-id="' + el.getAttribute("data-id") + '"]'),
        function (m) { m.classList.toggle("xv-on", on); });
    };
    el.addEventListener("mouseenter", function () { set(true); });  el.addEventListener("mouseleave", function () { set(false); });
    el.addEventListener("focus", function () { set(true); });       el.addEventListener("blur", function () { set(false); });
  });
  document.getElementById("overlay-close").addEventListener("click", closeDetail);
  document.getElementById("overlay").addEventListener("click", function (ev) { if (ev.target === this) closeDetail(); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") closeDetail(); });
  window.addEventListener("beforeprint", closeDetail);
  document.getElementById("print-btn").addEventListener("click", function () { window.print(); });
});
```

**DOM safety.** JavaScript never writes HTML strings: no `innerHTML`, `outerHTML` or `document.write`. The script above only reorders and moves existing elements. If you add anything, use `createElement`, `textContent`, `setAttribute` and `appendChild`.

**Run the Final Checks in `references/design-system.md` before saving**, and the checks in `references/exploded-view.md` Section 12. For the arithmetic check: component costs plus Unallocated sum to the total BOM; each derived figure recomputes from its stated inputs; the bridge foots to the reported margin plus the stated residual. Confirm every cost reads "est." with a source and date, and that the print preview shows the appendix.

Save both files and tell the user where the HTML report was saved.

Summarize: the product and configuration analyzed (and why, if you chose it); the total estimated BOM and how much of it is actually costed; implied versus reported margin; the component that matters most to gross margin; and the supplier most dependent on this product. Be direct about reliability: a teardown BOM is a third-party estimate of a number the company never discloses. If most of the BOM is unallocated, say this is a key-component analysis and that user-supplied teardown data would close the gap. If the bridge does not close, units or price were proxied, the total is derived, or the teardown is stale, say so and tell the reader how much weight the sensitivity math can bear.
