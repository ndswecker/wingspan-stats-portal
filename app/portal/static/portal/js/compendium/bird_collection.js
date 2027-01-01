import { initializeBirdPhotos } from "./bird_photo.js";

const form = document.getElementById("bird-collection-form");
const submit = form.querySelector("button");
const collection = document.getElementById("bird-collection");
const feedback = document.getElementById("collection-feedback");
const status = document.getElementById("collection-status");
const retry = document.getElementById("collection-retry");
const filters = document.getElementById("bird-filters");
const matches = document.getElementById("matching-birds");

let codes = [];
let pending = null;
let retryRequest = null;

// Bootstrap ignores requests made during an accordion transition.
async function setExpanded(panel, expanded, signal) {
    const control = document.querySelector(`[aria-controls="${panel.id}"]`);
    while (panel.classList.contains("collapsing")) {
        const event = control.getAttribute("aria-expanded") === "true"
            ? "shown.bs.collapse" : "hidden.bs.collapse";
        await new Promise(resolve => panel.addEventListener(event, resolve, { once: true }));
        if (signal?.aborted) return;
    }
    if (panel.classList.contains("show") === expanded) return;
    const collapse = bootstrap.Collapse.getOrCreateInstance(panel, { toggle: false });
    const event = expanded ? "shown.bs.collapse" : "hidden.bs.collapse";
    const finished = new Promise(resolve => panel.addEventListener(event, resolve, { once: true }));
    if (expanded) {
        collapse.show();
    } else {
        collapse.hide();
    }
    await finished;
}

export function expandFilters() {
    return setExpanded(filters, true);
}

export function setCollectionSelection(selectedCodes, eligible) {
    codes = eligible ? [...selectedCodes] : [];
    submit.disabled = !eligible;
    if (pending || !collection.hidden || retryRequest) {
        pending?.abort();
        pending = null;
        retryRequest = null;
        feedback.hidden = true;
        collection.hidden = true;
        collection.replaceChildren();
        collection.removeAttribute("aria-busy");
        setExpanded(matches, true);
    }
}

async function loadPage(page, collapsePanels) {
    if (!codes.length) return;
    pending?.abort();
    const request = new AbortController();
    pending = request;
    retryRequest = null;
    retry.hidden = true;
    feedback.hidden = false;
    status.textContent = "Loading bird cards…";
    submit.disabled = true;
    collection.setAttribute("aria-busy", "true");

    const data = new FormData(form);
    data.set("page", page);
    for (const code of codes) {
        data.append("codes", code);
    }

    try {
        const response = await fetch(form.action, {
            method: "POST",
            body: data,
            signal: request.signal,
            redirect: "error",
        });
        if (!response.ok) throw new Error("Collection unavailable");
        const html = await response.text();
        if (pending !== request) return;

        collection.innerHTML = html;
        initializeBirdPhotos(collection);
        feedback.hidden = true;
        collection.hidden = false;
        if (collapsePanels) {
            await Promise.all([
                setExpanded(filters, false, request.signal),
                setExpanded(matches, false, request.signal),
            ]);
            if (pending !== request) return;
        }
        const heading = collection.querySelector("#collection-heading");
        heading.focus({ preventScroll: true });
        heading.scrollIntoView({ block: "start" });
    } catch (error) {
        if (pending !== request) return;
        retryRequest = { page, collapsePanels };
        status.textContent = "Could not load these cards. Retry or refresh the catalog.";
        retry.hidden = false;
        retry.focus();
    } finally {
        if (pending === request) {
            pending = null;
            submit.disabled = false;
            collection.removeAttribute("aria-busy");
        }
    }
}

form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadPage(1, true);
});
collection.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-page]");
    if (button) loadPage(button.dataset.page, false);
});
retry.addEventListener("click", () => {
    if (retryRequest) loadPage(retryRequest.page, retryRequest.collapsePanels);
});
