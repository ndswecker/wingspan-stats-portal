const rulesSidebar = document.querySelector(".rules-sidebar");
const rulesContents = document.getElementById("rules-contents");
const mobileRules = window.matchMedia("(max-width: 991.98px)");

function closeRulesContents() {
    bootstrap.Collapse.getInstance(rulesContents)?.hide();
}

document.addEventListener("click", (event) => {
    if (!mobileRules.matches || !rulesContents.classList.contains("show")) {
        return;
    }

    if (!rulesSidebar.contains(event.target) || event.target.closest("a.nav-link")) {
        closeRulesContents();
    }
});

rulesSidebar.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && mobileRules.matches && rulesContents.classList.contains("show")) {
        closeRulesContents();
        rulesSidebar.querySelector('[aria-controls="rules-contents"]').focus();
    }
});
