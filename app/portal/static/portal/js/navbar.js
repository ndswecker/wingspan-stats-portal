const navbar = document.querySelector(".site-navbar");
const root = document.documentElement;
const threshold = 40;
let turningPoint = window.scrollY;
let hidden = false;

function showNavbar() {
    hidden = false;
    turningPoint = window.scrollY;
    navbar.classList.remove("is-hidden");
}

function updateNavbar() {
    // Ignore elastic overscroll at either end of the page.
    const bottom = root.scrollHeight - root.clientHeight;
    const position = Math.max(0, Math.min(window.scrollY, bottom));

    if (position <= navbar.offsetHeight ||
        navbar.querySelector(".show, .collapsing, :focus-visible")) {
        showNavbar();
        return;
    }

    // Track the highest or lowest position reached since the last toggle.
    if (hidden) {
        turningPoint = Math.max(turningPoint, position);
        if (turningPoint - position >= threshold) {
            showNavbar();
        }
    } else {
        turningPoint = Math.min(turningPoint, position);
        if (position - turningPoint >= threshold) {
            hidden = true;
            turningPoint = position;
            navbar.classList.add("is-hidden");
        }
    }
}

// Keep the original scrolling navbar until the behavior is ready.
navbar.classList.add("is-sticky");
new ResizeObserver(() => {
    root.style.setProperty("--navbar-height", `${navbar.offsetHeight}px`);
}).observe(navbar);

navbar.addEventListener("focusin", showNavbar);
navbar.addEventListener("show.bs.collapse", showNavbar);
navbar.addEventListener("show.bs.dropdown", showNavbar);
window.addEventListener("scroll", updateNavbar, {passive: true});
window.addEventListener("pageshow", showNavbar);
