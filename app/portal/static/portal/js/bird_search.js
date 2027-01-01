const input = document.getElementById("bird-search");
const code = input.form.elements.namedItem("bird");
const suggestions = document.getElementById("bird-suggestions");
const status = document.getElementById("bird-search-status");
const birds = JSON.parse(document.getElementById("bird-options").textContent).map((bird) => ({
    ...bird,
    searchName: normalizeSearchText(bird.common_name),
    searchCode: normalizeSearchText(bird.code),
}));
let activeIndex = -1;

function normalizeSearchText(value) {
    return value
        .toLowerCase()
        .normalize("NFD")
        .replace(/\p{M}/gu, "")
        .replace(/['’]/g, "")
        .replace(/[-\s]+/g, " ")
        .trim();
}

function closeSuggestions() {
    activeIndex = -1;
    input.removeAttribute("aria-activedescendant");
    input.setAttribute("aria-expanded", "false");
    suggestions.hidden = true;
    suggestions.replaceChildren();
    status.textContent = "";
}

function selectBird(bird) {
    input.value = bird.common_name;
    code.value = bird.code;
    closeSuggestions();
    input.focus();
}

function showSuggestions() {
    closeSuggestions();
    const query = normalizeSearchText(input.value);
    if (!query) return;

    const matches = birds.filter((bird) =>
        bird.searchName.includes(query) || bird.searchCode.includes(query)
    );
    if (!matches.length) {
        status.textContent = "No birds found. Try another name.";
        return;
    }

    matches.forEach((bird, index) => {
        const option = document.createElement("li");
        option.id = `bird-option-${index}`;
        option.className = "list-group-item list-group-item-action";
        option.setAttribute("role", "option");
        option.setAttribute("aria-selected", "false");
        option.textContent = bird.common_name;
        option.addEventListener("click", () => selectBird(bird));
        suggestions.append(option);
    });
    suggestions.hidden = false;
    suggestions.scrollTop = 0;
    input.setAttribute("aria-expanded", "true");
}

input.addEventListener("input", () => {
    code.value = "";
    input.classList.remove("is-invalid");
    input.removeAttribute("aria-invalid");
    input.removeAttribute("aria-describedby");
    showSuggestions();
});

input.addEventListener("keydown", (event) => {
    if (event.isComposing) return;

    if (event.key === "Escape") {
        closeSuggestions();
    } else if (event.key === "Enter" && activeIndex >= 0) {
        event.preventDefault();
        suggestions.children[activeIndex].click();
    } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        if (suggestions.hidden) showSuggestions();
        const options = suggestions.children;
        if (!options.length) return;

        event.preventDefault();
        const down = event.key === "ArrowDown";
        if (activeIndex >= 0) {
            options[activeIndex].classList.remove("active");
            options[activeIndex].setAttribute("aria-selected", "false");
            activeIndex = (activeIndex + (down ? 1 : -1) + options.length) % options.length;
        } else {
            activeIndex = down ? 0 : options.length - 1;
        }

        const active = options[activeIndex];
        active.classList.add("active");
        active.setAttribute("aria-selected", "true");
        input.setAttribute("aria-activedescendant", active.id);
        active.scrollIntoView({block: "nearest"});
    }
});

// Keep focus on the combobox until the option's click handler runs.
suggestions.addEventListener("mousedown", (event) => event.preventDefault());
input.addEventListener("blur", closeSuggestions);
input.addEventListener("focus", () => {
    if (!code.value) showSuggestions();
});
