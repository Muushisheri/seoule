(() => {
  const cart = [];
  const badge = document.getElementById("cartCountBadge");
  const container = document.getElementById("cartItemsContainer");
  const subtotalEl = document.getElementById("cartSubtotal");
  const toastEl = document.getElementById("seouleToast");
  const toastMsg = document.getElementById("toastMessage");
  const toast = toastEl ? new bootstrap.Toast(toastEl, { delay: 2400 }) : null;

  function showToast(message) {
    if (!toast || !toastMsg) return;
    toastMsg.textContent = message;
    toast.show();
  }

  function renderCart() {
    const totalCount = cart.reduce((sum, item) => sum + item.qty, 0);
    const totalAmount = cart.reduce((sum, item) => sum + item.price * item.qty, 0);
    if (badge) badge.textContent = totalCount;
    if (subtotalEl) subtotalEl.textContent = `$${totalAmount.toFixed(2)}`;
    if (!container) return;

    if (cart.length === 0) {
      container.innerHTML = `
        <div class="text-center text-muted py-5">
          <i class="bi bi-bag fs-1 d-block mb-3 opacity-50"></i>
          <p class="small mb-0">Your SEOULÉ bag is currently empty.</p>
        </div>`;
      return;
    }

    container.innerHTML = cart
      .map(
        (item) => `
      <div class="d-flex justify-content-between align-items-start py-3 border-bottom border-beige">
        <div>
          <h6 class="font-serif fs-5 mb-0">${item.name}</h6>
          <small class="text-muted">${item.meta || "Seoul Atelier"} &times; ${item.qty}</small>
        </div>
        <div class="text-end">
          <div class="small fw-medium">$${(item.price * item.qty).toFixed(2)}</div>
          <button class="btn btn-link btn-sm text-muted p-0 text-decoration-none remove-item-btn" data-id="${item.id}">
            Remove
          </button>
        </div>
      </div>`
      )
      .join("");

    container.querySelectorAll(".remove-item-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = cart.findIndex((i) => i.id === btn.dataset.id);
        if (idx > -1) cart.splice(idx, 1);
        renderCart();
      });
    });
  }

  window.SeouleCart = {
    addItem(item) {
      const existing = cart.find((i) => i.id === item.id);
      if (existing) existing.qty += 1;
      else cart.push({ ...item, qty: 1 });
      renderCart();
      showToast(`${item.name} added to your bag.`);
    },
    addLook(items, lookTitle) {
      items.forEach((item) => {
        const existing = cart.find((i) => i.id === item.id);
        if (existing) existing.qty += 1;
        else cart.push({ ...item, qty: 1 });
      });
      renderCart();
      showToast(`Complete Look "${lookTitle}" added to your bag.`);
    },
  };

  // Standard Product Card Buttons
  document.querySelectorAll(".add-to-cart-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      window.SeouleCart.addItem({
        id: btn.dataset.id,
        name: btn.dataset.name,
        price: Number(btn.dataset.price),
        meta: btn.dataset.meta,
      });
    });
  });

  // Newsletter Handler
  const form = document.getElementById("newsletterForm");
  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      form.reset();
      showToast("Welcome to the SEOULÉ Edit. You are subscribed.");
    });
  }

  // GSAP Scroll Reveals
  if (window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    gsap.from(".hero-copy-col > *", {
      y: 22,
      opacity: 0,
      duration: 0.75,
      stagger: 0.08,
      ease: "power2.out",
    });

    document.querySelectorAll(".reveal-group").forEach((group) => {
      gsap.from(group.children, {
        y: 24,
        opacity: 0,
        duration: 0.65,
        stagger: 0.1,
        ease: "power2.out",
        scrollTrigger: {
          trigger: group,
          start: "top 82%",
          once: true,
        },
      });
    });
  }
})();
