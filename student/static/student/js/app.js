document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector("[data-menu]");
  const sidebar = document.querySelector("[data-sidebar]");
  if (button && sidebar) {
    button.addEventListener("click", () => sidebar.classList.toggle("open"));
  }
});
