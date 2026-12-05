(() => {
  "use strict";

  function workspaceMenu() {
    const sidebar = document.querySelector("[data-sidebar]");
    const dialog = document.querySelector("[data-drawer]");
    if (!sidebar || !dialog || typeof dialog.showModal !== "function") return;

    const toggle = document.querySelector("[data-menu-toggle]");
    const links = sidebar.querySelector("[data-workspace-links]");
    const drawerLinks = dialog.querySelector("[data-drawer-links]");
    const narrow = window.matchMedia("(max-width: 62rem)");

    function updateLayout() {
      if (narrow.matches) {
        drawerLinks.append(links);
        sidebar.hidden = true;
        toggle.hidden = false;
      } else {
        if (dialog.open) dialog.close();
        sidebar.append(links);
        sidebar.hidden = false;
        toggle.hidden = true;
      }
    }

    toggle.addEventListener("click", () => {
      dialog.showModal();
      toggle.setAttribute("aria-expanded", "true");
    });
    dialog.addEventListener("close", () => {
      toggle.setAttribute("aria-expanded", "false");
      if (!toggle.hidden) toggle.focus();
    });
    narrow.addEventListener("change", updateLayout);
    updateLayout();
  }

  function showPasswordControls() {
    for (const field of document.querySelectorAll("main input[type=password]")) {
      const label = field.labels[0]?.textContent.trim().replace(/:$/, "") || "password";
      const toggle = document.createElement("button");
      toggle.className = "quiet reveal-password";
      toggle.type = "button";
      const action = document.createTextNode("Show");
      const context = document.createElement("span");
      context.className = "visually-hidden";
      context.textContent = ` ${label.toLowerCase()}`;
      toggle.append(action, context);
      toggle.setAttribute("aria-controls", field.id);
      toggle.addEventListener("click", () => {
        const showing = field.type === "password";
        field.type = showing ? "text" : "password";
        action.nodeValue = showing ? "Hide" : "Show";
      });
      const control = document.createElement("div");
      control.className = "password-control";
      field.before(control);
      control.append(field, toggle);
    }
  }

  workspaceMenu();
  showPasswordControls();
  document.querySelector("[data-error-summary]")?.focus();
})();
