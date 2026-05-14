document.addEventListener("DOMContentLoaded", () => {

  // Navbar toggle (menu icon) removed to match requested UI.
  // Keeping links always visible.


  // ─── Active Nav Link Highlighting ───
  const currentPath = window.location.pathname;
  document.querySelectorAll(".navbar-links a").forEach((link) => {
    const href = link.getAttribute("href");
    if (href && currentPath.startsWith(href) && href !== "/") {
      link.classList.add("active");
    } else if (href === "/" && currentPath === "/") {
      link.classList.add("active");
    }
  });

  // ─── Spinner on Form Submits ───
  const spinner = document.getElementById("globalSpinner");
  document.querySelectorAll("form").forEach((form) => {
    form.addEventListener("submit", () => {
      if (spinner) spinner.classList.add("active");
    });
  });

  // ─── Auto-dismiss alerts after 4 seconds ───
  const alerts = document.querySelectorAll(".alert");
  if (alerts.length) {
    setTimeout(() => {
      alerts.forEach((alert) => {
        alert.style.transition = "opacity 0.5s ease, transform 0.5s ease";
        alert.style.opacity = "0";
        alert.style.transform = "translateX(100%)";
        setTimeout(() => alert.remove(), 500);
      });
    }, 4000);
  }
});
