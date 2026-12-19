/* script.js : small helpers for the Recipe Book */
document.addEventListener("DOMContentLoaded", function () {

    /* Show / hide password */
    document.querySelectorAll("[data-toggle-pass]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            var input = document.getElementById(btn.getAttribute("data-toggle-pass"));
            if (!input) return;
            var show = input.type === "password";
            input.type = show ? "text" : "password";
            btn.textContent = show ? "Hide" : "Show";
            btn.setAttribute("aria-pressed", show ? "true" : "false");
        });
    });

    /* Show chosen PDF file name */
    document.querySelectorAll("[data-file-input]").forEach(function (input) {
        var label = document.querySelector('[data-file-name="' + input.id + '"]');
        var preview = input.getAttribute("data-preview")
            ? document.getElementById(input.getAttribute("data-preview")) : null;
        input.addEventListener("change", function () {
            if (label) {
                label.textContent = input.files.length ? input.files[0].name : "No file chosen";
            }
            if (preview) {
                if (input.files.length && input.files[0].type.indexOf("image/") === 0) {
                    preview.src = URL.createObjectURL(input.files[0]);
                    preview.hidden = false;
                } else {
                    preview.hidden = true;
                }
            }
        });
    });

    /* Ask before risky actions (delete) */
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!window.confirm(form.getAttribute("data-confirm"))) {
                event.preventDefault();
            }
        });
    });

    /* Stop double submits and show progress */
    document.querySelectorAll("form[data-busy]").forEach(function (form) {
        form.addEventListener("submit", function () {
            var btn = form.querySelector("button[type=submit]");
            if (btn) {
                btn.disabled = true;
                btn.textContent = form.getAttribute("data-busy");
            }
        });
    });

    /* Login: switch text between User and Admin without reloading */
    var roleRadios = document.querySelectorAll("[data-role-radio]");
    if (roleRadios.length) {
        var applyRole = function () {
            var role = document.querySelector("[data-role-radio]:checked").value;
            document.querySelectorAll("[data-text-user]").forEach(function (el) {
                el.textContent = el.getAttribute("data-text-" + role);
            });
            document.querySelectorAll("[data-user-only]").forEach(function (el) {
                el.hidden = role !== "user";
            });
        };
        roleRadios.forEach(function (r) { r.addEventListener("change", applyRole); });
    }
});
