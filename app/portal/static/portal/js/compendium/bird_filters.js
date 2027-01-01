// The catalog stays in its original order, even when a restriction is removed.
export function createFilterState() {
    return { editions: new Set(), powerColors: new Set(), ranges: {}, wildcards: "auto" };
}

export function preparePayments(bird) {
    return bird.payable_costs.map(ingredients => ({
        ingredients,
        total: Object.values(ingredients).reduce((sum, quantity) => sum + quantity, 0),
    }));
}

export function rangeBounds(birds, key) {
    const values = key === "resource_cost"
        ? birds.flatMap(bird => bird.payments.map(payment => payment.total))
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
    if (ranges.resource_cost && !bird.payments.some(p => within(p.total, ranges.resource_cost))) {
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

    for (const bird of birds) {
        if (!matchesRanges(bird, filters)) continue;
        const edition = bird.card_set;
        const color = bird.power_color;
        const editionMatches = !filters.editions.size || filters.editions.has(edition);
        const colorMatches = !filters.powerColors.size || filters.powerColors.has(color);

        // Each option count ignores selections in its own group.
        if (colorMatches) {
            editions.set(edition, (editions.get(edition) ?? 0) + 1);
        }
        if (editionMatches) {
            powerColors.set(color, (powerColors.get(color) ?? 0) + 1);
        }
        if (editionMatches && colorMatches) {
            matches.push(bird);
        }
    }

    return {
        matches,
        counts: { editions, powerColors },
        eligible: matches.length > 0 && matches.length <= collectionLimit,
    };
}
