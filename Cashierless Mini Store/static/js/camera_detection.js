/* Polls the server detector; each NEW stable detection event updates the basket. */
(() => {
  let lastEvent = null;                     // first poll only syncs, never adds
  const removeMode = document.getElementById("removeMode");
  const label = document.getElementById("modeLabel");
  removeMode.addEventListener("change", () =>
    label.textContent = removeMode.checked ? "Remove mode" : "Add mode");

  setInterval(async () => {
    try {
      const {event, tag} = await api("/api/detection/latest");
      if (lastEvent === null) { lastEvent = event; return; }
      if (event !== lastEvent) {
        lastEvent = event;
        Basket.change(tag, removeMode.checked ? "remove" : "add");
      }
    } catch (_) { /* server busy - retry next tick */ }
  }, 400);
})();
