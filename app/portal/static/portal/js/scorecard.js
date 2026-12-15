const scorecardForm = document.querySelector("[data-scorecard-form]");

function clearScorecard(row) {
    row.querySelectorAll("[data-score-category]").forEach((field) => {
        field.value = "";
    });
}

function updateScorecard(row) {
    const participant = row.querySelector('select[name$="-participant"]');
    const overall = row.querySelector('input[name$="-score"]').value;
    const categories = [...row.querySelectorAll("[data-score-category]")].map((field) => {
        const value = field.value.trim();
        const points = Number(value);
        const valid = /^[+-]?\d+(?:\.0+)?$/.test(value) && points >= 0 && points <= 32767;
        return {field, value, points, valid};
    });
    const hasBreakdown = categories.some((category) => category.value !== "");
    const validCategories = categories.filter((category) => category.valid);
    const sum = validCategories.reduce((total, category) => total + category.points, 0);
    const isComplete = validCategories.length === categories.length;
    const totalsDiffer = isComplete && overall !== "" && sum !== Number(overall);

    row.querySelectorAll("[data-scorecard-mismatch]").forEach((message) => {
        if (!totalsDiffer) {
            message.hidden = true;
        } else if (!message.hidden) {
            message.textContent = "The breakdown adds up to " + sum + ". The overall score is " + overall + ".";
        }
    });

    let hasVisibleErrors = false;
    for (const {field, valid} of categories) {
        const errors = field.parentElement.querySelector("[data-scorecard-field-errors]");
        if (errors) {
            const showErrors = hasBreakdown && !valid;
            errors.hidden = !showErrors;
            field.setAttribute("aria-invalid", String(showErrors));
            hasVisibleErrors ||= showErrors;
        }
    }
    const fieldWarning = row.querySelector("[data-scorecard-field-warning]");
    if (fieldWarning) {
        fieldWarning.hidden = !hasVisibleErrors;
    }

    let summary = "";
    if (hasBreakdown) {
        summary = "Breakdown incomplete";
        if (isComplete) {
            summary = "Breakdown · " + sum + " points";
            if (totalsDiffer && scorecardForm.dataset.scorecardForm !== "add") {
                summary += " · Check overall score";
            }
        }
    }

    row.querySelector("[data-scorecard-title]").textContent = participant.value
        ? participant.selectedOptions[0].textContent.trim() + " score breakdown"
        : "Score breakdown";
    row.querySelector("[data-scorecard-summary]").textContent = summary;
    row.querySelector("[data-scorecard-sum]").textContent = sum;
    row.querySelector("[data-scorecard-overall]").textContent = overall || "—";
}

if (scorecardForm) {
    function updateScorecards() {
        scorecardForm.querySelectorAll("[data-scorecard-row]").forEach(updateScorecard);
    }

    function updateChangedScorecard(event) {
        const row = event.target.closest("[data-scorecard-row]");
        if (row) {
            const scorecardParticipant = row.querySelector("[data-scorecard-participant]");
            if (
                scorecardParticipant
                && event.target.matches('select[name$="-participant"]')
                && scorecardParticipant.value !== event.target.value
            ) {
                clearScorecard(row);
                scorecardParticipant.value = event.target.value;
            }
            updateScorecard(row);
        }
    }

    scorecardForm.addEventListener("input", updateChangedScorecard);
    scorecardForm.addEventListener("change", updateChangedScorecard);
    scorecardForm.addEventListener("htmx:afterSwap", updateScorecards);

    scorecardForm.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && event.target.matches("[data-score-category]")) {
            event.preventDefault();
        }
    });

    scorecardForm.addEventListener("click", (event) => {
        const clearButton = event.target.closest("[data-scorecard-clear]");
        if (!clearButton) {
            return;
        }
        const row = clearButton.closest("[data-scorecard-row]");
        clearScorecard(row);
        const scorecardParticipant = row.querySelector("[data-scorecard-participant]");
        if (scorecardParticipant) {
            scorecardParticipant.value = row.querySelector('select[name$="-participant"]').value;
        }
        updateScorecard(row);
    });

    updateScorecards();
}
