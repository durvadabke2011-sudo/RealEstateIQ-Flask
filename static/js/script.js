/* =========================================================
   script.js — Indian Real Estate AI
   ========================================================= */

/* ── Tab Switching (Predict Page) ─────────────────────── */
function switchTab(type) {
  const priceForm = document.getElementById("form-price");
  const rentForm  = document.getElementById("form-rent");
  const priceTab  = document.getElementById("tab-price");
  const rentTab   = document.getElementById("tab-rent");

  if (!priceForm || !rentForm) return;

  if (type === "price") {
    priceForm.classList.remove("hidden");
    rentForm.classList.add("hidden");
    priceTab.classList.add("active");
    rentTab.classList.remove("active");
  } else {
    rentForm.classList.remove("hidden");
    priceForm.classList.add("hidden");
    rentTab.classList.add("active");
    priceTab.classList.remove("active");
  }
}

/* ── Show Loading Overlay on Form Submit ─────────────── */
function showLoader() {
  const loader = document.getElementById("loader");
  if (loader) {
    loader.style.display = "flex";
  }
}

/* ── Auto-detect Tab from URL param ─────────────────── */
document.addEventListener("DOMContentLoaded", function () {
  const params = new URLSearchParams(window.location.search);
  const type   = params.get("type");
  if (type === "rent") {
    switchTab("rent");
  }

  /* ── Input number formatting hint ─────────────────── */
  const numberInputs = document.querySelectorAll('input[type="number"]');
  numberInputs.forEach(function (input) {
    input.addEventListener("input", function () {
      // Remove leading zeros
      if (this.value.startsWith("0") && this.value.length > 1 && !this.value.startsWith("0.")) {
        this.value = parseFloat(this.value).toString();
      }
    });
  });

  /* ── Navbar active link highlight ─────────────────── */
  const currentPath = window.location.pathname;
  const navLinks = document.querySelectorAll(".nav-links a");
  navLinks.forEach(function (link) {
    if (link.getAttribute("href") === currentPath) {
      link.classList.add("active");
    }
  });

  /* ── Form validation feedback ─────────────────────── */
  const forms = document.querySelectorAll("form");
  forms.forEach(function (form) {
    form.addEventListener("submit", function (e) {
      const required = form.querySelectorAll("[required]");
      let valid = true;
      required.forEach(function (field) {
        field.style.borderColor = "";
        if (!field.value || field.value.trim() === "") {
          field.style.borderColor = "#f87171";
          valid = false;
        }
      });
      if (!valid) {
        e.preventDefault();
        const firstInvalid = form.querySelector("[required]:invalid, [required][style*='f87171']");
        if (firstInvalid) firstInvalid.focus();
      }
    });
  });
});

/* ── Hide loader if page reloads (e.g. validation error) */
window.addEventListener("pageshow", function () {
  const loader = document.getElementById("loader");
  if (loader) loader.style.display = "none";
});
