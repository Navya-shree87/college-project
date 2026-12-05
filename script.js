document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");

  if (loginForm) {
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const emailError = document.getElementById("emailError");
    const passwordError = document.getElementById("passwordError");
    const passwordToggle = document.getElementById("passwordToggle");
    const forgotPassword = document.getElementById("forgotPassword");

    const isValidEmail = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

    const clearFieldError = (input, error) => {
      input.classList.remove("invalid");
      error.textContent = "";
    };

    emailInput.addEventListener("input", () => clearFieldError(emailInput, emailError));
    passwordInput.addEventListener("input", () => clearFieldError(passwordInput, passwordError));

    passwordToggle.addEventListener("click", () => {
      const showPassword = passwordInput.type === "password";
      passwordInput.type = showPassword ? "text" : "password";
      passwordToggle.setAttribute("aria-label", showPassword ? "Hide password" : "Show password");
    });

    forgotPassword.addEventListener("click", () => {
      alert("Please contact campus support to reset your password.");
    });

    loginForm.addEventListener("submit", (event) => {
      event.preventDefault();
      clearFieldError(emailInput, emailError);
      clearFieldError(passwordInput, passwordError);

      let valid = true;

      if (!isValidEmail(emailInput.value.trim())) {
        emailInput.classList.add("invalid");
        emailError.textContent = "Please enter a valid email address.";
        valid = false;
      }

      if (passwordInput.value.length < 6) {
        passwordInput.classList.add("invalid");
        passwordError.textContent = "Password must be at least 6 characters.";
        valid = false;
      }

      if (valid) {
        sessionStorage.setItem("campusLoggedIn", "true");
        window.location.href = "dashboard.html";
      }
    });
  }

  const logoutButton = document.getElementById("logoutButton");
  if (logoutButton) {
    logoutButton.addEventListener("click", () => {
      sessionStorage.removeItem("campusLoggedIn");
      window.location.href = "index.html";
    });

    const sidebar = document.getElementById("sidebar");
    const menuButton = document.getElementById("menuButton");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    const closeSidebar = () => {
      sidebar.classList.remove("open");
      sidebarOverlay.classList.remove("open");
      menuButton.setAttribute("aria-expanded", "false");
    };

    menuButton.addEventListener("click", () => {
      const isOpen = sidebar.classList.toggle("open");
      sidebarOverlay.classList.toggle("open", isOpen);
      menuButton.setAttribute("aria-expanded", String(isOpen));
    });

    sidebarOverlay.addEventListener("click", closeSidebar);

    document.querySelectorAll(".nav-link").forEach((link) => {
      link.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach((item) => item.classList.remove("active"));
        link.classList.add("active");
        if (window.innerWidth <= 800) closeSidebar();
      });
    });

    const viewAllButton = document.getElementById("viewAllButton");
    viewAllButton.addEventListener("click", () => {
      document.querySelector(".table-card").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
});
