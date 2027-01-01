import { expandFilters, setCollectionSelection } from "./bird_collection.js";
import { createRangeFilter } from "./range_filter.js";
import { createFilterState, filterBirds, preparePayments, rangeBounds } from "./bird_filters.js";

const catalog = JSON.parse(document.getElementById("bird-catalog").textContent);
const template = document.getElementById("bird-mini-card-template");
const grid = document.getElementById("bird-grid");
const miniCards = new Map();

function createMiniCard(bird) {
    const card = template.content.firstElementChild.cloneNode(true);
    card.dataset.power = bird.power_color;
    const ribbon = card.querySelector(".edition-ribbon");
    if (bird.card_set === "core") {
        ribbon.remove();
    } else {
        ribbon.dataset.edition = bird.card_set;
    }

    const link = card.querySelector(".bird-mini-name");
    link.href = template.dataset.profileUrl.replace("__bird_code__", encodeURIComponent(bird.code));
    link.textContent = bird.common_name;
    card.querySelector(".bird-mini-points").textContent = `${bird.victory_points} VP`;
    card.querySelector(".bird-mini-wingspan").textContent =
        bird.wingspan_cm === null ? "*" : `${bird.wingspan_cm} cm`;
    const edition = catalog.editions[bird.card_set];
    const color = catalog.power_colors[bird.power_color].name;
    card.querySelector(".bird-mini-label").textContent = `${edition} · ${color}`;
    return card;
}

const fragment = document.createDocumentFragment();
for (const bird of catalog.birds) {
    bird.payments = preparePayments(bird);
    const card = createMiniCard(bird);
    miniCards.set(bird.code, card);
    fragment.append(card);
}
grid.append(fragment);

// Delegation creates tooltip instances only for cards visitors inspect.
new bootstrap.Tooltip(grid, {
    selector: ".bird-mini-card",
    title() {
        return this.querySelector(".bird-mini-label").textContent;
    },
    container: document.body,
});

grid.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        grid.focus({ preventScroll: true });
        return;
    }
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") {
        return;
    }
    event.preventDefault();
    const forward = event.key === "ArrowRight";
    const sibling = forward ? "nextElementSibling" : "previousElementSibling";
    let card = event.target === grid
        ? (forward ? grid.firstElementChild : grid.lastElementChild)
        : event.target.closest(".bird-mini-card")?.[sibling];
    while (card?.hidden) {
        card = card[sibling];
    }
    card?.querySelector(".bird-mini-name").focus();
});

const filters = createFilterState();
const collectionLimit = catalog.birds.filter(bird => bird.card_set === "core").length;
const optionTemplate = document.getElementById("bird-filter-option");
const activeFilters = document.getElementById("active-bird-filters");
const reset = document.getElementById("reset-bird-filters");
const message = document.getElementById("bird-filter-message");
const options = [];

function addOption(container, group, code, name, timing = "") {
    const button = optionTemplate.content.firstElementChild.cloneNode(true);
    const ribbon = button.querySelector(".edition-ribbon");
    if (group === "editions" && code !== "core") {
        ribbon.dataset.edition = code;
    } else {
        ribbon.remove();
    }
    button.querySelector(".bird-option-name").textContent = name;
    const subtitle = button.querySelector(".bird-option-timing");
    if (group === "powerColors") {
        button.dataset.power = code;
        subtitle.textContent = timing;
    } else {
        subtitle.remove();
    }

    const chip = document.createElement("button");
    chip.type = "button";
    chip.textContent = `${name} ×`;
    chip.setAttribute("aria-label", `Remove ${name} filter`);
    activeFilters.append(chip);
    container.append(button);
    options.push({ group, code, button, chip, count: button.querySelector(".bird-option-count") });

    const selected = filters[group];
    button.addEventListener("click", () => {
        if (selected.has(code)) {
            selected.delete(code);
        } else {
            selected.add(code);
        }
        updateResults();
    });
    chip.addEventListener("click", () => {
        selected.delete(code);
        updateResults();
        focusActiveFilter();
    });
}

function focusActiveFilter() {
    const next = activeFilters.querySelector("button:not([hidden])");
    (next ?? document.querySelector('[aria-controls="bird-filters"]')).focus();
}

const includeWildcards = document.getElementById("include-wildcards");
const onlyWildcards = document.getElementById("only-wildcards");
const rangeControls = [];

function addRange(root) {
    const key = root.dataset.range;
    const bounds = rangeBounds(catalog.birds, key);
    if (!bounds) {
        root.hidden = true;
        return;
    }
    const control = createRangeFilter(root, bounds, updateResults);
    const chip = document.createElement("button");
    chip.type = "button";
    activeFilters.append(chip);
    function clear() {
        control.reset();
        if (key === "wingspan_cm") {
            onlyWildcards.checked = false;
            includeWildcards.checked = false;
        }
    }
    root.querySelector(".range-reset").addEventListener("click", () => {
        clear();
        updateResults();
    });
    chip.addEventListener("click", () => {
        clear();
        updateResults();
        focusActiveFilter();
    });
    const presets = [];
    if (key === "wingspan_cm") {
        for (const button of root.querySelectorAll(".wingspan-presets button")) {
            const low = Math.max(bounds.min, Number(button.dataset.min ?? bounds.min));
            const high = Math.min(bounds.max, Number(button.dataset.max ?? bounds.max));
            presets.push({ button, low, high });
            button.disabled = low > high;
            button.addEventListener("click", () => {
                if (button.getAttribute("aria-pressed") === "true") {
                    clear();
                } else {
                    control.setRange(low, high);
                    // Flightless birds qualify for either size bonus.
                    onlyWildcards.checked = false;
                    includeWildcards.checked = true;
                }
                updateResults();
            });
        }
    }
    rangeControls.push({ key, root, control, chip, clear, presets });
}

function syncRanges() {
    for (const { key, root, control, chip, presets } of rangeControls) {
        const range = control.range;
        filters.ranges[key] = range;
        let label = control.describe();
        if (key === "wingspan_cm") {
            const only = onlyWildcards.checked;
            root.querySelector("fieldset").disabled = only;
            includeWildcards.disabled = only || !range;
            if (!range) includeWildcards.checked = false;
            filters.wildcards = only ? "only" : includeWildcards.checked ? "include" : "auto";
            for (const { button, low, high } of presets) {
                const active = filters.wildcards === "include" &&
                    range?.min === low && range.max === high;
                button.setAttribute("aria-pressed", String(active));
            }
            if (only) label = "Wildcard wingspans only";
            else if (includeWildcards.checked) label += " or *";
            root.querySelector(".range-description").textContent = label;
        }
        chip.hidden = !range && !(key === "wingspan_cm" && onlyWildcards.checked);
        chip.textContent = `${label} ×`;
        chip.setAttribute("aria-label", `Remove ${label} filter`);
    }
}

for (const root of document.querySelectorAll("#bird-filters [data-range]")) {
    addRange(root);
}
includeWildcards.addEventListener("change", updateResults);
onlyWildcards.addEventListener("change", updateResults);

function updateResults() {
    syncRanges();
    const { matches, counts, eligible } = filterBirds(catalog.birds, filters, collectionLimit);
    const codes = new Set(matches.map(bird => bird.code));
    setCollectionSelection(codes, eligible);
    for (const [code, card] of miniCards) {
        const hidden = !codes.has(code);
        if (card.hidden !== hidden) {
            card.hidden = hidden;
        }
    }
    grid.scrollTop = 0;
    for (const { group, code, button, chip, count } of options) {
        const pressed = filters[group].has(code);
        button.setAttribute("aria-pressed", String(pressed));
        chip.hidden = !pressed;
        const available = counts[group].get(code) ?? 0;
        count.textContent = available;
        button.classList.toggle("is-empty", available === 0);
    }

    document.getElementById("bird-count").textContent =
        `${matches.length} of ${catalog.birds.length} birds`;
    document.getElementById("bird-results").hidden = matches.length === 0;
    message.hidden = eligible || (!collectionLimit && matches.length > 0);
    if (!matches.length) {
        message.textContent = "No birds match. Remove a filter or reset all filters.";
    } else if (!eligible && collectionLimit) {
        message.textContent = `Narrow the collection to ${collectionLimit} birds or fewer for detailed viewing.`;
    }
}

// Order known sets deliberately and keep any new catalog entries available.
function orderedCodes(labels, preferred) {
    return [...new Set([...preferred, ...Object.keys(labels)])]
        .filter(code => Object.hasOwn(labels, code));
}

const editions = orderedCodes(catalog.editions, [
    "core", "european", "oceania", "asia", "americas",
    "promoUS", "promoCA", "promoUK", "promoEurope", "promoAsia", "promoNZ",
]);
const expansions = editions.filter(code => code !== "core" && !code.startsWith("promo"));
const promos = editions.filter(code => code.startsWith("promo"));
for (const code of editions) {
    const container = document.getElementById(promos.includes(code) ? "promo-options" : "edition-options");
    addOption(container, "editions", code, catalog.editions[code]);
}
for (const code of orderedCodes(catalog.power_colors, ["brown", "pink", "white", "teal", "yellow"])) {
    const color = catalog.power_colors[code];
    addOption(document.getElementById("power-options"), "powerColors", code, color.name, color.activation_timing);
}

function bindBulkSelection(id, codes) {
    const button = document.getElementById(id);
    button.disabled = codes.length === 0;
    button.addEventListener("click", () => {
        for (const code of codes) {
            filters.editions.add(code);
        }
        updateResults();
    });
}

bindBulkSelection("select-expansions", expansions);
bindBulkSelection("select-promos", promos);
for (const button of document.querySelectorAll("#bird-filters [data-clear]")) {
    button.addEventListener("click", () => {
        filters[button.dataset.clear].clear();
        updateResults();
    });
}
reset.addEventListener("click", () => {
    filters.editions.clear();
    filters.powerColors.clear();
    for (const range of rangeControls) range.clear();
    updateResults();
    expandFilters();
});

updateResults();
document.getElementById("bird-browser").hidden = false;
