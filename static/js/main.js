function fillQuery(queryText) {
    const queryBox = document.getElementById("queryBox");
    if (queryBox) {
        queryBox.value = queryText;
        queryBox.focus();
    }
}

function showExplanationTab(tabName, buttonElement) {
    const allTabs = document.querySelectorAll(".tab-content");
    const allButtons = document.querySelectorAll(".tab-btn");

    allTabs.forEach(tab => tab.classList.remove("active"));
    allButtons.forEach(btn => btn.classList.remove("active"));

    const activeTab = document.getElementById(`tab-${tabName}`);
    if (activeTab) {
        activeTab.classList.add("active");
    }

    if (buttonElement) {
        buttonElement.classList.add("active");
    }
}

function toggleTheme() {
    document.body.classList.toggle("dark-mode");

    const toggleButton = document.querySelector(".theme-toggle");
    if (document.body.classList.contains("dark-mode")) {
        localStorage.setItem("theme", "dark");
        if (toggleButton) {
            toggleButton.textContent = "☀️ Light Mode";
        }
    } else {
        localStorage.setItem("theme", "light");
        if (toggleButton) {
            toggleButton.textContent = "🌙 Dark Mode";
        }
    }
}

window.addEventListener("DOMContentLoaded", function () {
    const savedTheme = localStorage.getItem("theme");
    const toggleButton = document.querySelector(".theme-toggle");

    if (savedTheme === "dark") {
        document.body.classList.add("dark-mode");
        if (toggleButton) {
            toggleButton.textContent = "☀️ Light Mode";
        }
    }
});