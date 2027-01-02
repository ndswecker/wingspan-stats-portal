import { expandFilters, setCollectionSelection } from "./bird_collection.js";
import { normalizeSearchText } from "./search_text.js";
import { createRangeFilter } from "./range_filter.js";
import {
    canSelectOnly, createFilterState, cycleAttribute, cycleDesignation, filterBirds,
    preparePayments, rangeBounds, removeAttribute,
} from "./bird_filters.js";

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
    // Index fields separately so phrases cannot span a name and its power.
    bird.searchFields = [
        bird.common_name, bird.scientific_name, bird.code, bird.power_text,
        bird.power_text.replace(/\[([a-z_]+)\]/g, (_, token) => token.replaceAll("_", " ")),
    ].map(normalizeSearchText);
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
const search = document.getElementById("bird-browse-search");
const clearSearch = document.getElementById("clear-bird-search");
const searchChip = document.getElementById("bird-search-chip");
const searchLabel = searchChip.querySelector(".text-truncate");
let searchTimer;

function syncSearchBox() {
    clearSearch.hidden = !search.value;
    search.closest(".bird-search-box").classList.toggle("is-active", Boolean(search.value.trim()));
}

function removeSearch() {
    search.value = "";
    updateResults();
}

clearSearch.addEventListener("click", () => {
    removeSearch();
    search.focus();
});
searchChip.addEventListener("click", () => {
    removeSearch();
    focusActiveFilter();
});

search.addEventListener("input", () => {
    syncSearchBox();
    clearTimeout(searchTimer);
    if (!search.value.trim()) {
        updateResults();
        return;
    }
    // Prevent a detail request for the previous query during the typing pause.
    setCollectionSelection([], false);
    searchTimer = setTimeout(updateResults, 150);
});

function addOption(container, group, code, name, timing = "") {
    const button = optionTemplate.content.firstElementChild.cloneNode(true);
    const ribbon = button.querySelector(".edition-ribbon");
    if (group === "editions" && code !== "core") {
        ribbon.dataset.edition = code;
    } else {
        ribbon.remove();
    }
    const isPower = group === "powerColors";
    const label = group === "editions" ? editionLabels[code] ?? name : name;
    const optionName = button.querySelector(".bird-option-name");
    optionName.textContent = label;
    if (group === "editions" && shortEditionLabels[code]) {
        const shortName = optionName.cloneNode(false);
        shortName.classList.add("edition-short");
        shortName.textContent = shortEditionLabels[code];
        optionName.classList.add("edition-long");
        optionName.after(shortName);
    }
    if (isPower) button.dataset.power = code;
    const detail = isPower ? timing : name;
    button.title = detail;
    button.querySelector(".bird-option-detail").textContent = detail === label ? "" : detail;

    container.append(button);
    bindOption(button, group, code, name);
}

function bindOption(button, group, code, name) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.textContent = `${name} ×`;
    chip.setAttribute("aria-label", `Remove ${name} filter`);
    activeFilters.append(chip);
    options.push({ group, code, name, button, chip, count: button.querySelector(".bird-option-count") });

    const selected = filters[group];
    button.addEventListener("click", () => {
        if (group === "designations") {
            cycleDesignation(selected, code);
        } else if (group in filters.exact) {
            cycleAttribute(filters, group, code);
        } else if (selected.has(code)) {
            selected.delete(code);
        } else {
            selected.add(code);
        }
        updateResults();
    });
    chip.addEventListener("click", () => {
        removeAttribute(filters, group, code);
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

function updateDesignation(button, chip, code, name, matches) {
    const required = filters.designations.get(code);
    const excluded = required === false;
    const state = excluded ? "Excluded" : required ? "Included" : "Neutral";
    const action = excluded ? "clear" : required ? "exclude" : "include";
    // Neutral icons preview inclusion. Active rules already constrain every match.
    const count = required === undefined ? matches.filter(bird => bird[code]).length : matches.length;
    const label = `${name} · ${state} · ${count} ${count === 1 ? "bird" : "birds"} · Select to ${action}`;
    button.title = label;
    button.setAttribute("aria-label", label);
    button.classList.toggle("is-excluded", excluded);
    chip.classList.toggle("is-excluded", excluded);
    chip.textContent = `${excluded ? "Exclude " : ""}${name} ×`;
    chip.setAttribute("aria-label", `Remove ${name} ${excluded ? "exclusion" : "filter"}`);
}

function updateGroupCounts() {
    const attributes = filters.powerColors.size + filters.habitats.size + filters.foods.size
        + filters.beaks.size + filters.nests.size + filters.designations.size;
    // Each visible range chip represents one restriction, including wildcards only.
    const ranges = rangeControls.filter(({ chip }) => !chip.hidden).length;
    for (const [id, count] of [
        ["edition-selection", filters.editions.size],
        ["attribute-selection", attributes],
        ["category-selection", filters.powerCategories.size],
        ["range-selection", ranges],
    ]) {
        const label = id === "range-selection" ? "active" : "selected";
        document.getElementById(id).textContent = count ? `${count} ${label}` : "";
    }
}

function updateResults() {
    clearTimeout(searchTimer);
    syncSearchBox();
    const term = search.value.trim();
    filters.query = normalizeSearchText(term);
    searchChip.hidden = !filters.query;
    searchLabel.textContent = `Search: ${term}`;
    searchChip.title = searchLabel.textContent;
    searchChip.setAttribute("aria-label", `Remove search: ${term}`);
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
    for (const { group, code, name, button, chip, count } of options) {
        const pressed = filters[group].has(code);
        button.setAttribute("aria-pressed", String(pressed));
        chip.hidden = !pressed;
        if (group === "designations") {
            updateDesignation(button, chip, code, name, matches);
            continue;
        }
        const available = counts[group].get(code) ?? 0;
        if (!count) {
            const exact = pressed && filters.exact[group] === true;
            button.classList.toggle("is-exact", exact);
            const removeNext = exact || !canSelectOnly(filters, group);
            const action = !pressed ? "Select to include" : removeNext ? "Select to remove" : "Select for exact set";
            const state = exact ? "Only selected set" : pressed ? "Included" : "Unselected";
            const label = `${name} · ${state} · ${available} ${available === 1 ? "bird" : "birds"} · ${action}`;
            chip.textContent = `${name}${exact ? " · ONLY" : ""} ×`;
            chip.setAttribute("aria-label", `Remove ${name} filter${exact ? " from exact set" : ""}`);
            button.title = label;
            button.setAttribute("aria-label", label);
        } else {
            count.textContent = available;
        }
        button.classList.toggle("is-empty", available === 0);
    }

    updateGroupCounts();
    const countLabel = `${matches.length} of ${catalog.birds.length} birds`;
    document.getElementById("bird-count").textContent = countLabel;
    document.getElementById("bird-filter-count").textContent = `(${countLabel})`;
    document.getElementById("bird-results").hidden = matches.length === 0;
    message.hidden = eligible || (!collectionLimit && matches.length > 0);
    if (!matches.length) {
        message.textContent = "No birds match. Try a different search or reset all filters.";
    } else if (!eligible && collectionLimit) {
        message.textContent = `Narrow the collection to ${collectionLimit} birds or fewer for detailed viewing.`;
    }
}

// Order known sets deliberately and keep any new catalog entries available.
function orderedCodes(labels, preferred) {
    return [...new Set([...preferred, ...Object.keys(labels)])]
        .filter(code => Object.hasOwn(labels, code));
}

// Keep full catalog names for the active chips and accessible descriptions.
const editionLabels = {
    core: "Base",
    european: "Europe",
    oceania: "Oceania",
    asia: "Asia",
    americas: "Americas",
    promoUS: "USA",
    promoCA: "Canada",
    promoUK: "Britain",
    promoEurope: "Europe",
    promoAsia: "Asia",
    promoNZ: "NZ",
};
const shortEditionLabels = {
    european: "EUR",
    oceania: "OCE",
    americas: "AM",
    promoCA: "CAN",
    promoUK: "GBR",
    promoEurope: "EUR",
    promoAsia: "ASI",
};
const editions = orderedCodes(catalog.editions, Object.keys(editionLabels));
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

const categoryOptions = document.getElementById("category-options");
const categoryOrder = [
    "tucking", "caching", "drawing_cards", "laying_eggs", "gaining_food", "drawing_bonus_cards",
    "playing_birds", "moving_birds", "moving_eggs", "repeating_powers", "modifying_scoring",
    "alternative_payment", "additional_actions", "special_placement",
];
for (const code of orderedCodes(catalog.power_categories, categoryOrder)) {
    if (code === "hummingbird_interaction") continue;
    addOption(categoryOptions, "powerCategories", code, catalog.power_categories[code]);
}
const categoryModes = document.querySelectorAll('input[name="category-mode"]');
for (const mode of categoryModes) {
    mode.addEventListener("change", () => {
        filters.categoryMode = mode.value;
        updateResults();
    });
}

for (const button of document.querySelectorAll("#habitat-options button")) {
    bindOption(button, "habitats", button.dataset.habitat, button.querySelector("img").alt);
}

for (const button of document.querySelectorAll("#food-options button")) {
    bindOption(button, "foods", button.dataset.food, button.querySelector("img").alt);
}

for (const button of document.querySelectorAll("#beak-options button")) {
    bindOption(button, "beaks", button.dataset.beak, button.querySelector("img").alt);
}

for (const button of document.querySelectorAll("#nest-options button")) {
    bindOption(button, "nests", button.dataset.nest, button.querySelector("img").alt);
}

for (const button of document.querySelectorAll("#designation-options button")) {
    bindOption(button, "designations", button.dataset.designation, button.querySelector("img").alt);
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
reset.addEventListener("click", () => {
    search.value = "";
    filters.editions.clear();
    filters.powerColors.clear();
    filters.powerCategories.clear();
    filters.categoryMode = "any";
    for (const mode of categoryModes) mode.checked = mode.value === filters.categoryMode;
    filters.beaks.clear();
    filters.nests.clear();
    filters.designations.clear();
    filters.exact.beaks = false;
    filters.foods.clear();
    filters.habitats.clear();
    filters.exact.foods = false;
    filters.exact.habitats = false;
    for (const range of rangeControls) range.clear();
    updateResults();
    expandFilters();
});

updateResults();
document.getElementById("bird-browser").hidden = false;

// Read the container layout once after revealing the panel. Resizing and
// resetting filters must preserve the visitor's disclosure choices.
const upperGroups = document.querySelector(".bird-filter-top");
if (getComputedStyle(upperGroups).display === "grid") {
    document.getElementById("edition-selection").closest("details").open = true;
}
