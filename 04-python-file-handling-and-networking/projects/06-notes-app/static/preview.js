const editor = document.querySelector("#body");
const preview = document.querySelector("#preview");
const convert = document.querySelector("[name=convert][type=checkbox]");
let timer;
let revision = 0;

function updatePreview() {
    clearTimeout(timer);
    const current = ++revision;
    const body = editor.value;
    preview.classList.toggle("plain", Boolean(convert && !convert.checked));
    if (convert && !convert.checked) {
        preview.textContent = body;
        return;
    }
    timer = setTimeout(async () => {
        try {
            const response = await fetch("/preview", {
                method: "POST",
                body: new URLSearchParams({body})
            });
            if (!response.ok) throw new Error();
            const html = await response.text();
            if (current === revision) preview.innerHTML = html;
        } catch {
            if (current === revision) preview.textContent = "Preview unavailable. Check Flask is running.";
        }
    }, 180);
}

editor.addEventListener("input", updatePreview);
convert?.addEventListener("change", updatePreview);
updatePreview();
