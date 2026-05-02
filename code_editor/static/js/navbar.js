document.addEventListener("DOMContentLoaded", function () {
    const themeSelect = document.getElementById("theme-select");
    const body = document.body;

    const savedTheme = localStorage.getItem("theme");
    if (savedTheme) {
        body.setAttribute("data-theme", savedTheme);
        if (themeSelect) themeSelect.value = savedTheme;
    }

    if (themeSelect) {
        themeSelect.addEventListener("change", function () {
            const selectedTheme = themeSelect.value;
            body.setAttribute("data-theme", selectedTheme);
            localStorage.setItem("theme", selectedTheme);
        });
    }
});