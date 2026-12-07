document.addEventListener("click", (event) => {
    if (!(event.target instanceof Element)) {
        return;
    }

    const settingControl = event.target.closest("[data-setting]");
    if (settingControl instanceof HTMLAnchorElement) {
        const { setting, value } = settingControl.dataset;
        if (setting && value) {
            localStorage.setItem(`eyvora.${setting}`, value);
        }
    }

    if (event.target.closest("[data-pause]")) {
        document.querySelector("#pause-dialog")?.showModal();
    }

    if (event.target.closest("[data-resume]")) {
        document.querySelector("#pause-dialog")?.close();
    }
});

const startLink = document.querySelector("[data-start-session]");
if (startLink instanceof HTMLAnchorElement) {
    startLink.href = localStorage.getItem("eyvora.environment") === "levada"
        ? "sand.html"
        : "beach.html";
}
