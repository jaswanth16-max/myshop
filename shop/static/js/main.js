/* MyShop front-end interactions. Django remains responsible for data and security. */
(() => {
  "use strict";
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => Array.from(root.querySelectorAll(s));
  function toast(message, type = "success") {
    let region = $("[data-toast-region]");
    if (!region) { region = document.createElement("div"); region.className = "toast-region"; region.dataset.toastRegion = ""; region.setAttribute("aria-live", "polite"); document.body.appendChild(region); }
    const item = document.createElement("div"); item.className = `toast ${type}`; item.textContent = message; region.appendChild(item);
    window.setTimeout(() => { item.style.opacity = "0"; item.style.transform = "translateY(8px)"; window.setTimeout(() => item.remove(), 220); }, 2600);
  }
  // Responsive menu: supports either common toggle class used in the templates.
  const menu = $(".mobile-menu-toggle, [data-menu-toggle]");
  const nav = $("#main-navigation, .main-nav, [data-main-nav]");
  if (menu && nav) menu.addEventListener("click", () => { const open = nav.classList.toggle("is-open"); menu.setAttribute("aria-expanded", String(open)); });
  $$(".message-close, [data-dismiss-message]").forEach(btn => btn.addEventListener("click", () => btn.closest(".message, [data-message]")?.remove()));
  // Instant filtering of product cards already present on the page.
  const filter = $("[data-client-filter], #client-product-search");
  if (filter) {
    const cards = $$("[data-product-card], .product-card"); const empty = $("[data-filter-empty]");
    filter.addEventListener("input", () => { const q = filter.value.trim().toLocaleLowerCase(); let count = 0; cards.forEach(card => { const text = (card.dataset.searchText || card.textContent).toLocaleLowerCase(); const show = text.includes(q); card.hidden = !show; if (show) count++; }); if (empty) empty.hidden = count > 0; });
  }
  $$('[data-auto-submit]').forEach(el => el.addEventListener('change', () => el.form?.requestSubmit()));
  // Bound quantity inputs to their min/max values.
  $$('input[type="number"][name="quantity"], [data-quantity-input]').forEach(input => { const fix = () => { const min = Number(input.min || 1), max = Number(input.max || 9999); let n = Math.floor(Number(input.value || min)); if (!Number.isFinite(n)) n = min; input.value = String(Math.max(min, Math.min(max, n))); }; input.addEventListener('change', fix); input.addEventListener('blur', fix); });
  // Switch main product image if gallery thumbnails are added to the template.
  $$('[data-gallery-thumb]').forEach(thumb => thumb.addEventListener('click', () => { const main = $('[data-main-product-image]'); if (!main || !thumb.dataset.imageUrl) return; main.src = thumb.dataset.imageUrl; $$('.gallery-thumb').forEach(x => x.classList.remove('is-active')); thumb.classList.add('is-active'); }));
  // Copy product URLs with friendly feedback.
  $$('[data-copy-link]').forEach(btn => btn.addEventListener('click', async () => { try { await navigator.clipboard.writeText(btn.dataset.copyLink); toast('Product link copied.'); } catch (_) { toast('Copy was blocked by your browser. You can copy the page URL from the address bar.', 'error'); } }));
  // Avoid accidental double submit on checkout; Django still validates stock and order data.
  const checkout = $('[data-checkout-form]'); if (checkout) checkout.addEventListener('submit', () => { const btn = $('button[type="submit"]', checkout); if (btn && checkout.checkValidity()) { btn.dataset.originalText = btn.textContent; btn.textContent = 'Processing…'; btn.disabled = true; } });
})();
