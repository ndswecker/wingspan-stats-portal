// The catalog stays in its original order, even when a restriction is removed.
export function createFilterState() {
    return {
        query: "",
        editions: new Set(),
        powerColors: new Set(),
        powerCategories: new Set(),
        categoryMode: "any",
        habitats: new Set(),
        foods: new Set(),
        beaks: new Set(),
        nests: new Set(),
        // Missing means neutral. A stored boolean is the required catalog value.
        designations: new Map(),
        exact: { beaks: false, foods: false, habitats: false },
        ranges: {},
        wildcards: "auto",
    };
}

export function cycleDesignation(designations, code) {
    if (!designations.has(code)) designations.set(code, true);
    else if (designations.get(code)) designations.set(code, false);
    else designations.delete(code);
}

// Both directions and Neither already describe exact matches.
export function canSelectOnly(filters, group) {
    if (!(group in filters.exact)) return false;
    return group !== "beaks" || (filters.beaks.size === 1 && !filters.beaks.has("neither"));
}

// Only applies to the entire selected set. Editing that set returns it to Include.
export function cycleAttribute(filters, group, code) {
    const selected = filters[group];
    if (!selected.has(code)) {
        if (group === "beaks") {
            if (code === "neither") selected.clear();
            else selected.delete("neither");
        }
        selected.add(code);
        filters.exact[group] = false;
    } else if (!filters.exact[group] && canSelectOnly(filters, group)) {
        filters.exact[group] = true;
    } else {
        removeAttribute(filters, group, code);
    }
}

export function removeAttribute(filters, group, code) {
    filters[group].delete(code);
    if (group in filters.exact) filters.exact[group] = false;
}

const foodTypes = ["invertebrate", "seed", "fruit", "fish", "rodent", "nectar", "wild"];

export function preparePayments(bird) {
    // Food symbols belong to the bird across all alternatives. Resource totals
    // remain separate so a one-resource replacement can match a printed food.
    const foods = new Set();
    const totals = new Set();
    let noFood = false;
    for (const ingredients of bird.payable_costs) {
        const symbols = foodTypes.filter(type => ingredients[type] > 0);
        if (!symbols.length) noFood = true;
        for (const type of symbols) foods.add(type);
        totals.add(Object.values(ingredients).reduce((sum, quantity) => sum + quantity, 0));
    }
    return { foods, noFood, totals: [...totals] };
}

export function rangeBounds(birds, key) {
    const values = key === "resource_cost"
        ? birds.flatMap(bird => bird.payments.totals)
        : birds.map(bird => bird[key]).filter(value => value !== null);
    if (!values.length) return null;
    return { min: Math.min(...values), max: Math.max(...values) };
}

function within(value, range) {
    return value >= range.min && value <= range.max;
}

function matchesRanges(bird, { ranges, wildcards }) {
    if (ranges.victory_points && !within(bird.victory_points, ranges.victory_points)) return false;
    if (ranges.egg_capacity && !within(bird.egg_capacity, ranges.egg_capacity)) return false;
    if (ranges.resource_cost && !bird.payments.totals.some(total => within(total, ranges.resource_cost))) {
        return false;
    }
    if (wildcards === "only") return bird.wingspan_cm === null;
    if (!ranges.wingspan_cm) return true;
    if (bird.wingspan_cm === null) return wildcards === "include";
    return within(bird.wingspan_cm, ranges.wingspan_cm);
}

export function filterBirds(birds, filters, collectionLimit) {
    const matches = [];
    const editions = new Map();
    const powerColors = new Map();
    const powerCategories = new Map();
    const requiredDesignations = [...filters.designations];
    const selectedCategories = [...filters.powerCategories];
    const matchAll = filters.categoryMode === "all";
    const foods = new Map();
    const habitats = new Map();
    const nests = new Map();
    const beaks = new Map([["right", 0], ["left", 0], ["neither", 0]]);
    const requireLeft = filters.beaks.has("left");
    const requireRight = filters.beaks.has("right");
    const requireNeither = filters.beaks.has("neither");
    // None requires a food-free payment, but is never a printed food symbol.
    const requireNoFood = filters.foods.has("none");
    const selectedFoods = [...filters.foods].filter(type => type !== "none");
    const selectedHabitats = [...filters.habitats];

    for (const bird of birds) {
        if (filters.query && !bird.searchFields.some(field => field.includes(filters.query))) continue;
        if (!matchesRanges(bird, filters)) continue;
        if (!requiredDesignations.every(([field, required]) => bird[field] === required)) continue;
        const { foods: symbols, noFood } = bird.payments;
        if (requireNoFood && !noFood) continue;
        if (!selectedFoods.every(type => symbols.has(type))) continue;
        if (!selectedHabitats.every(type => bird.habitats.includes(type))) continue;

        // Containment has already been checked, so equal size means equal sets.
        const foodMatches = !filters.exact.foods || symbols.size === selectedFoods.length;
        const habitatMatches = !filters.exact.habitats || bird.habitats.length === selectedHabitats.length;
        const nest = bird.nest_type === null ? "none" : bird.nest_type;
        const nestMatches = !filters.nests.size || filters.nests.has(nest);
        const edition = bird.card_set;
        const color = bird.power_color;
        const editionMatches = !filters.editions.size || filters.editions.has(edition);
        const colorMatches = !filters.powerColors.size || filters.powerColors.has(color);
        const categories = bird.power_categories;
        const categoryMatches = !selectedCategories.length || (matchAll
            ? selectedCategories.every(code => categories.includes(code))
            : selectedCategories.some(code => categories.includes(code)));
        const { beak_left: left, beak_right: right } = bird;
        const neither = !left && !right;
        // Neither replaces the directions. Adding the opposite direction
        // replaces Only and requires both flags.
        const otherGroupsMatch = editionMatches && colorMatches && foodMatches && habitatMatches;
        if (categoryMatches && nestMatches && otherGroupsMatch) {
            if (neither) beaks.set("neither", beaks.get("neither") + 1);
            if (right && (!requireLeft || left)) beaks.set("right", beaks.get("right") + 1);
            if (left && (!requireRight || right)) beaks.set("left", beaks.get("left") + 1);
        }
        if (requireNeither && !neither) continue;
        if ((requireLeft && !left) || (requireRight && !right)) continue;
        if (filters.exact.beaks && left && right) continue;

        // Any shows each category's membership. All previews the narrower
        // intersection when another category is added.
        if (otherGroupsMatch && nestMatches && (!matchAll || categoryMatches)) {
            for (const code of categories) {
                powerCategories.set(code, (powerCategories.get(code) ?? 0) + 1);
            }
        }
        if (!categoryMatches) continue;

        // Count each printed type independently of the current nest selection.
        if (otherGroupsMatch) nests.set(nest, (nests.get(nest) ?? 0) + 1);
        if (!nestMatches) continue;

        // Adding an icon relaxes Only in its own group. Count those candidates
        // even if the current exact selection excludes them.
        if (editionMatches && colorMatches && habitatMatches) {
            for (const type of symbols) {
                foods.set(type, (foods.get(type) ?? 0) + 1);
            }
            if (noFood) foods.set("none", (foods.get("none") ?? 0) + 1);
        }
        if (editionMatches && colorMatches && foodMatches) {
            for (const type of bird.habitats) {
                habitats.set(type, (habitats.get(type) ?? 0) + 1);
            }
        }
        if (!foodMatches || !habitatMatches) continue;
        if (colorMatches) {
            editions.set(edition, (editions.get(edition) ?? 0) + 1);
        }
        if (editionMatches) {
            powerColors.set(color, (powerColors.get(color) ?? 0) + 1);
        }
        if (editionMatches && colorMatches) matches.push(bird);
    }

    // Active icons describe the current result rather than an additional choice.
    for (const type of filters.foods) foods.set(type, matches.length);
    for (const type of filters.beaks) beaks.set(type, matches.length);
    for (const type of filters.habitats) habitats.set(type, matches.length);

    return {
        matches,
        counts: { editions, powerColors, powerCategories, habitats, foods, beaks, nests },
        eligible: matches.length > 0 && matches.length <= collectionLimit,
    };
}
