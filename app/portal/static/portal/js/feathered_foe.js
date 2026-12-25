const presets = document.getElementById("date-presets");

for (const button of presets.querySelectorAll("button")) {
    button.addEventListener("click", () => {
        button.form.elements.start_date.value = button.dataset.start;
        button.form.elements.end_date.value = button.dataset.end;
    });
}

presets.hidden = false;
