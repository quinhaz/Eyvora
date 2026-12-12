document.addEventListener("click", (event) => {
    if (!(event.target instanceof Element)) {
        return;
    }

    const historyBack = event.target.closest("[data-history-back]");
    if (historyBack instanceof HTMLAnchorElement && window.history.length > 1) {
        event.preventDefault();
        window.history.back();
        return;
    }

    const settingControl = event.target.closest("[data-setting]");
    if (settingControl instanceof HTMLAnchorElement) {
        const { setting, value } = settingControl.dataset;
        if (setting && value) {
            sessionStorage.setItem(`eyvora.session.${setting}`, value);
        }
    }

    if (event.target.closest("[data-save-preferences]")) {
        for (let index = 0; index < sessionStorage.length; index += 1) {
            const key = sessionStorage.key(index);
            if (key?.startsWith("eyvora.session.")) {
                const value = sessionStorage.getItem(key);
                if (value !== null) {
                    localStorage.setItem(`eyvora.${key.slice("eyvora.session.".length)}`, value);
                }
            }
        }
        localStorage.setItem("eyvora.preferencesSaved", "true");
        clearSessionPreferences();
    }

    if (event.target.closest("[data-skip-preferences]")) {
        clearSessionPreferences();
    }

    if (event.target.closest("[data-pause]")) {
        document.querySelector("#pause-dialog")?.showModal();
    }

    if (event.target.closest("[data-resume]")) {
        document.querySelector("#pause-dialog")?.close();
    }
});

function clearSessionPreferences() {
    const sessionPreferenceKeys = [];
    for (let index = 0; index < sessionStorage.length; index += 1) {
        const key = sessionStorage.key(index);
        if (key?.startsWith("eyvora.session.")) {
            sessionPreferenceKeys.push(key);
        }
    }
    sessionPreferenceKeys.forEach((key) => sessionStorage.removeItem(key));
}

const pauseDialog = document.querySelector("#pause-dialog");
if (pauseDialog instanceof HTMLDialogElement) {
    fetch("pause_menu.html")
        .then((response) => {
            if (!response.ok) {
                throw new Error(`Pause menu request failed: ${response.status}`);
            }
            return response.text();
        })
        .then((html) => {
            const pauseMenuDocument = new DOMParser().parseFromString(html, "text/html");
            const pauseMenu = pauseMenuDocument.querySelector("#pause-dialog");
            if (!(pauseMenu instanceof HTMLDialogElement)) {
                throw new Error("Pause menu does not contain #pause-dialog");
            }
            pauseDialog.replaceChildren(...Array.from(pauseMenu.childNodes, (node) => document.importNode(node, true)));
        })
        .catch((error) => {
            console.error("Unable to load the session pause menu.", error);
        });
}

const startLink = document.querySelector("[data-start-session]");
if (startLink instanceof HTMLAnchorElement) {
    const selectedEnvironment = sessionStorage.getItem("eyvora.session.environment")
        || localStorage.getItem("eyvora.environment");
    startLink.href = selectedEnvironment === "levada"
        ? "sand.html"
        : "beach.html";
}
