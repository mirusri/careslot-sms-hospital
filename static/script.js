document.addEventListener("DOMContentLoaded", function () {

    // Cursor glow effect
    const glow = document.querySelector(".cursor-glow");

    if (glow && window.matchMedia("(pointer: fine)").matches) {
        document.addEventListener("mousemove", function (event) {
            glow.style.left = event.clientX + "px";
            glow.style.top = event.clientY + "px";
        });
    }

    // Reveal elements smoothly when scrolling
    const revealElements = document.querySelectorAll(".reveal");

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.08
        });

        revealElements.forEach(function (element) {
            observer.observe(element);
        });
    }

    // Subtle hover movement for cards
    const cards = document.querySelectorAll(".hover-card");

    cards.forEach(function (card) {
        card.addEventListener("mouseenter", function () {
            card.style.transition = "transform 0.3s ease, border-color 0.3s ease";
        });
    });

    // Prevent accidental double submission of forms
    document.querySelectorAll("form").forEach(function (form) {
        form.addEventListener("submit", function () {
            const button = form.querySelector('button[type="submit"]');

            if (button && !button.classList.contains("mini")) {
                button.style.opacity = "0.75";
            }
        });
    });

});