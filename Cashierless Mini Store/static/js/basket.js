/* Basket rendering + actions (customer, basket and checkout pages) */
const Basket = {
  body: document.getElementById("basketBody"),
  total: document.getElementById("basketTotal"),

  render(d) {
    const ro = this.body.dataset.readonly;
    this.body.innerHTML = d.items.map(i => `<tr><td>${esc(i.name)}</td><td>${i.qty}</td><td>${money(i.line)}</td>
      <td>${ro ? "" : `<button class="btn danger sm" data-tag="${esc(i.tag)}">−</button>`}</td></tr>`).join("")
      || `<tr><td colspan="4" style="color:var(--muted)">Basket is empty</td></tr>`;
    this.total.textContent = money(d.total);
  },
  async load() { this.render(await api("/api/basket")); },
  async change(tag, action) {
    try { const d = await api(`/api/basket/${action}`, "POST", {tag});
          if (!d.ignored) toast(`${action === "add" ? "Added" : "Removed"}: ${tag}`);
          this.render(d); }
    catch (e) { toast(e.message, false); }
  },
  async pay() {
    try {
      const {receipt: r} = await api("/api/checkout", "POST");
      checkoutBox.hidden = true; receipt.hidden = false;
      receipt.innerHTML = `<h2>🧾 Receipt #${r.sale}</h2><p>${esc(r.customer)} · ${esc(r.time)}</p>
        <table>${r.items.map(i => `<tr><td>${esc(i.name)} × ${i.qty}</td><td>${money(i.line)}</td></tr>`).join("")}</table>
        <p class="total">Total: <b>${money(r.total)}</b></p>
        <a class="btn" href="/">Done</a> <button class="btn ghost" onclick="print()">Print</button>`;
    } catch (e) { toast(e.message, false); }
  }
};

Basket.body.addEventListener("click", e => {
  const b = e.target.closest("button[data-tag]"); if (b) Basket.change(b.dataset.tag, "remove");
});
document.getElementById("payBtn")?.addEventListener("click", () => Basket.pay());
Basket.load();
