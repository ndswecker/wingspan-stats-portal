// A short press uses the normal click, including keyboard activation.
function bindStep(button, step) {
    let timer;
    let repeated = false;
    function stop() {
        clearTimeout(timer);
    }
    button.addEventListener("pointerdown", event => {
        if (!event.isPrimary || event.button !== 0) return;
        button.setPointerCapture(event.pointerId);
        repeated = false;
        let delay = 140;
        function repeat() {
            if (button.matches(":disabled") || !button.hasPointerCapture(event.pointerId)) return;
            repeated = true;
            step();
            delay = Math.max(35, delay - 10);
            timer = setTimeout(repeat, delay);
        }
        timer = setTimeout(repeat, 400);
    });
    button.addEventListener("lostpointercapture", stop);
    button.addEventListener("blur", stop);
    button.addEventListener("click", event => {
        if (!repeated || event.detail === 0) step();
    });
}

export function createRangeFilter(root, bounds, onChange) {
    const track = root.querySelector(".range-track");
    const sliders = track.querySelectorAll("input");
    const fields = root.querySelectorAll('input[type="number"]');
    const steppers = root.querySelectorAll(".range-stepper");
    const description = root.querySelector(".range-description");
    const error = root.querySelector(".range-error");
    const unit = root.dataset.unit;
    const { min, max } = bounds;
    let values = [min, max];

    function describe() {
        const [low, high] = values;
        const value = low === high ? low : low === min ? high : low;
        const suffix = value === 1 && unit.endsWith("s") ? unit.slice(0, -1) : unit;
        if (low === min && high === max) return `Any · ${min}–${max} ${unit}`;
        if (low === high) return `Exactly ${low} ${suffix}`;
        if (high === max) return `At least ${low} ${suffix}`;
        if (low === min) return `Up to ${high} ${suffix}`;
        return `${low}–${high} ${unit}`;
    }

    function render(editing = null) {
        error.textContent = "";
        fields.forEach((field, i) => {
            field.min = i === 0 ? min : values[0];
            field.max = i === 0 ? values[1] : max;
            field.removeAttribute("aria-invalid");
            if (field !== editing) field.value = values[i];
            sliders[i].value = values[i];
            sliders[i].setAttribute("aria-valuetext", `${values[i]} ${unit}`);
            steppers[i].querySelector('[data-step="1"]').disabled = values[i] >= Number(field.max);
            steppers[i].querySelector('[data-step="-1"]').disabled = values[i] <= Number(field.min);
            const percent = 100 * (values[i] - min) / (max - min || 1);
            track.style.setProperty(i === 0 ? "--low" : "--high", `${percent}%`);
        });
        description.textContent = describe();
    }

    function change(i, value, editing = null) {
        const next = Math.max(Number(fields[i].min), Math.min(Number(fields[i].max), value));
        const changed = values[i] !== next;
        values[i] = next;
        render(editing);
        if (changed) onChange();
    }

    fields.forEach((field, i) => {
        const slider = sliders[i];
        slider.min = min;
        slider.max = max;
        slider.addEventListener("input", () => change(i, slider.valueAsNumber));
        field.addEventListener("input", () => {
            if (!field.validity.valid || !Number.isInteger(field.valueAsNumber)) {
                field.setAttribute("aria-invalid", "true");
                error.textContent = `Enter a whole number from ${field.min} to ${field.max}.`;
                return;
            }
            change(i, field.valueAsNumber, field);
        });
        field.addEventListener("blur", () => render());
        field.addEventListener("keydown", event => {
            if (event.key === "Enter" || event.key === "Escape") field.blur();
        });
        for (const button of steppers[i].querySelectorAll("button")) {
            bindStep(button, () => change(i, values[i] + Number(button.dataset.step)));
        }
    });

    // Keep native keyboard sliders. Handle pointer input on their shared track
    // so dragging a coincident pair left or right selects the correct endpoint.
    let endpoint;
    let offset;
    function pointerValue(event) {
        const rect = track.getBoundingClientRect();
        return min + (event.clientX - rect.left) / rect.width * (max - min);
    }

    function drag(event) {
        const value = Math.round(pointerValue(event) - offset);
        if (endpoint === undefined) {
            if (value === values[0]) return;
            endpoint = value < values[0] ? 0 : 1;
        }
        if (document.activeElement !== sliders[endpoint]) {
            sliders[endpoint].focus({ preventScroll: true });
        }
        change(endpoint, value);
    }
    track.addEventListener("pointerdown", event => {
        if (!event.isPrimary || event.button !== 0 || sliders[0].matches(":disabled")) return;
        event.preventDefault();
        track.setPointerCapture(event.pointerId);
        const value = pointerValue(event);
        const nearest = value <= (values[0] + values[1]) / 2 ? 0 : 1;
        // Grabbing the edge of a thumb should not change the value until it moves.
        const thumbRadius = (sliders[0].offsetWidth - track.offsetWidth) / 2;
        const delta = value - values[nearest];
        const onThumb = Math.abs(delta) * track.offsetWidth <= thumbRadius * (max - min);
        offset = onThumb ? delta : 0;
        endpoint = values[0] === values[1] ? undefined : nearest;
        drag(event);
    });
    track.addEventListener("pointermove", event => {
        if (track.hasPointerCapture(event.pointerId)) drag(event);
    });

    function reset() {
        values = [min, max];
        render();
    }
    render();
    return {
        reset,
        setRange(low, high) {
            if (!Number.isInteger(low) || !Number.isInteger(high) ||
                low < min || high > max || low > high) {
                throw new RangeError("Invalid range endpoints");
            }
            values = [low, high];
            render();
        },
        describe,
        get range() {
            const [low, high] = values;
            return low === min && high === max ? null : { min: low, max: high };
        },
    };
}
