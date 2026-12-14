/* ============================================================================
   RUANG MITRA — Global Frontend Helpers & Alpine/Lucide Utilities
   ============================================================================ */

window.RuangMitraUI = {
  /**
   * Dispatch a global toast notification event listened by the Toast container.
   * @param {string} title
   * @param {string} message
   * @param {'success'|'warning'|'danger'|'info'} variant
   */
  toast(title, message = "", variant = "info") {
    window.dispatchEvent(
      new CustomEvent("rm-toast", {
        detail: {
          id: Date.now() + Math.random(),
          title,
          message,
          variant,
        },
      })
    );
  },

  /**
   * Open global confirmation dialog and execute callback when confirmed.
   * @param {{ title: string, message: string, confirmLabel?: string, variant?: 'danger'|'primary', onConfirm?: Function }} options
   */
  confirm(options) {
    window.dispatchEvent(
      new CustomEvent("rm-confirm", {
        detail: options,
      })
    );
  },

  /**
   * Format digits into Indonesian Rupiah thousand-separated string (e.g. 15.000.000).
   * @param {string|number} raw
   * @returns {string}
   */
  formatRupiahDigits(raw) {
    const digits = String(raw || "").replace(/[^\d]/g, "");
    if (!digits) return "";
    return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  },
};

document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
});

/* Keyboard shortcut '/' focuses global search input when not typing in an input */
document.addEventListener("keydown", (event) => {
  const tag = document.activeElement?.tagName?.toLowerCase();
  const isEditable =
    tag === "input" ||
    tag === "textarea" ||
    tag === "select" ||
    document.activeElement?.isContentEditable;

  if (event.key === "/" && !isEditable) {
    const searchInput = document.getElementById("rm-global-search-input");
    if (searchInput) {
      event.preventDefault();
      searchInput.focus();
    }
  }
});
