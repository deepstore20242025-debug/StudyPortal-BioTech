"use strict";

document.addEventListener("DOMContentLoaded", () => {
    initializeTheme();
    initializeBackToTop();
    initializeMobileNavigation();
    initializeFlashMessages();
    initializeScrollAnimations();
    initializeCounters();
});


/* =========================================================
   DARK MODE
   ========================================================= */

function initializeTheme() {
    const root = document.documentElement;
    const toggle = document.getElementById("themeToggle");
    const icon = document.getElementById("themeIcon");

    const savedTheme = localStorage.getItem("theme") || "light";

    applyTheme(savedTheme);

    if (!toggle) {
        return;
    }

    toggle.addEventListener("click", () => {
        const currentTheme =
            root.getAttribute("data-bs-theme") || "light";

        const nextTheme =
            currentTheme === "dark" ? "light" : "dark";

        applyTheme(nextTheme);
        localStorage.setItem("theme", nextTheme);
    });

    function applyTheme(theme) {
        root.setAttribute("data-bs-theme", theme);

        if (icon) {
            icon.className =
                theme === "dark"
                    ? "fa-solid fa-sun"
                    : "fa-solid fa-moon";
        }

        if (toggle) {
            toggle.setAttribute(
                "aria-label",
                theme === "dark"
                    ? "Chuyển sang chế độ sáng"
                    : "Chuyển sang chế độ tối"
            );

            toggle.setAttribute(
                "title",
                theme === "dark"
                    ? "Chuyển sang chế độ sáng"
                    : "Chuyển sang chế độ tối"
            );
        }
    }
}


/* =========================================================
   NÚT QUAY VỀ ĐẦU TRANG
   ========================================================= */

function initializeBackToTop() {
    const button = document.getElementById("backToTop");

    if (!button) {
        return;
    }

    const updateVisibility = () => {
        if (window.scrollY > 350) {
            button.classList.add("show");
        } else {
            button.classList.remove("show");
        }
    };

    window.addEventListener("scroll", updateVisibility, {
        passive: true
    });

    button.addEventListener("click", () => {
        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    });

    updateVisibility();
}


/* =========================================================
   MENU MOBILE
   ========================================================= */

function initializeMobileNavigation() {
    const navigation = document.getElementById("mainNavigation");

    if (!navigation) {
        return;
    }

    const links = navigation.querySelectorAll("a.nav-link");

    links.forEach((link) => {
        link.addEventListener("click", () => {
            if (window.innerWidth >= 1200) {
                return;
            }

            const collapse =
                bootstrap.Collapse.getInstance(navigation);

            if (collapse) {
                collapse.hide();
            }
        });
    });
}


/* =========================================================
   FLASH MESSAGE
   ========================================================= */

function initializeFlashMessages() {
    const alerts = document.querySelectorAll(
        ".alert.alert-dismissible"
    );

    alerts.forEach((alertElement) => {
        window.setTimeout(() => {
            if (!document.body.contains(alertElement)) {
                return;
            }

            const alertInstance =
                bootstrap.Alert.getOrCreateInstance(alertElement);

            alertInstance.close();
        }, 5000);
    });
}


/* =========================================================
   HIỆU ỨNG XUẤT HIỆN KHI CUỘN
   ========================================================= */

function initializeScrollAnimations() {
    const elements = document.querySelectorAll(
        ".stat-card, " +
        ".feature-card, " +
        ".resource-card, " +
        ".video-card, " +
        ".quiz-card, " +
        ".admin-stat, " +
        ".detail-card"
    );

    if (!elements.length) {
        return;
    }

    elements.forEach((element) => {
        element.style.opacity = "0";
        element.style.transform = "translateY(22px)";
    });

    const observer = new IntersectionObserver(
        (entries, currentObserver) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) {
                    return;
                }

                entry.target.style.opacity = "1";
                entry.target.style.transform = "translateY(0)";
                entry.target.style.transition =
                    "opacity 0.6s ease, transform 0.6s ease";

                currentObserver.unobserve(entry.target);
            });
        },
        {
            threshold: 0.12
        }
    );

    elements.forEach((element) => {
        observer.observe(element);
    });
}


/* =========================================================
   HIỆU ỨNG ĐẾM SỐ THỐNG KÊ
   ========================================================= */

function initializeCounters() {
    const counters = document.querySelectorAll(
        ".stat-card strong, .admin-stat strong"
    );

    if (!counters.length) {
        return;
    }

    const observer = new IntersectionObserver(
        (entries, currentObserver) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) {
                    return;
                }

                animateCounter(entry.target);
                currentObserver.unobserve(entry.target);
            });
        },
        {
            threshold: 0.5
        }
    );

    counters.forEach((counter) => {
        observer.observe(counter);
    });
}


function animateCounter(element) {
    const rawValue = element.textContent.trim();
    const target = Number.parseInt(
        rawValue.replace(/[^\d]/g, ""),
        10
    );

    if (Number.isNaN(target) || target <= 0) {
        return;
    }

    const duration = 900;
    const startTime = performance.now();

    const updateCounter = (currentTime) => {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);

        const easedProgress =
            1 - Math.pow(1 - progress, 3);

        const currentValue =
            Math.floor(target * easedProgress);

        element.textContent =
            currentValue.toLocaleString("vi-VN");

        if (progress < 1) {
            requestAnimationFrame(updateCounter);
        } else {
            element.textContent =
                target.toLocaleString("vi-VN");
        }
    };

    requestAnimationFrame(updateCounter);
}