/* Shared helpers + admin dashboard logic */
const money = n => "Rs " + Number(n).toFixed(2);
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

async function api(url, method = "GET", body) {
  const r = await fetch(url, {method, headers: {"Content-Type": "application/json"},
                              body: body ? JSON.stringify(body) : undefined});
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}

function toast(msg, ok = true) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.className = "show " + (ok ? "good" : "bad");
  clearTimeout(toast.t); toast.t = setTimeout(() => t.className = "", 2200);
}

/* ---------- Admin dashboard ---------- */
async function loadDashboard() {
  const [products, s] = await Promise.all([api("/admin/api/products"), api("/admin/api/stats")]);
  sRevenue.textContent = money(s.revenue); sOrders.textContent = s.orders; sLow.textContent = s.low_stock.length;
  document.querySelector("#productTable tbody").innerHTML = products.map(p => `
    <tr><td>${esc(p.tag)}</td><td>${esc(p.name)}</td><td>${money(p.price)}</td>
    <td class="${p.stock <= 5 ? "low" : ""}">${p.stock}</td>
    <td><button class="btn ghost sm" data-edit='${esc(JSON.stringify(p))}'>Edit</button>
        <button class="btn danger sm" data-del="${esc(p.tag)}">✕</button></td></tr>`).join("");
  document.querySelector("#salesTable tbody").innerHTML = s.recent.map(r =>
    `<tr><td>${r.id}</td><td>${esc(r.customer)}</td><td>${money(r.total)}</td><td>${esc(r.ts)}</td></tr>`).join("");
  topList.innerHTML = s.top.map(t => `<li>${esc(t.name)} — ${t.sold} sold</li>`).join("") || "<li>No sales yet</li>";
}

if (document.getElementById("productTable")) {
  loadDashboard();
  productForm.addEventListener("submit", async e => {
    e.preventDefault();
    try { await api("/admin/api/products", "POST", Object.fromEntries(new FormData(productForm)));
          productForm.reset(); toast("Product saved"); loadDashboard(); }
    catch (err) { toast(err.message, false); }
  });
  productTable.addEventListener("click", async e => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.edit) { const p = JSON.parse(b.dataset.edit);
      for (const k in p) productForm.elements[k].value = p[k]; }
    if (b.dataset.del && confirm("Delete product?")) { await api("/admin/api/products/" + b.dataset.del, "DELETE"); loadDashboard(); }
  });
  setInterval(loadDashboard, 10000);          // live refresh
}
