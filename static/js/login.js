(function () {
    "use strict";
    var form = document.getElementById("login-form");
    if (!form) return;

    var senha = document.getElementById("id_password");
    var alternar = document.getElementById("alternar-senha");
    if (senha && alternar) {
        alternar.addEventListener("click", function () {
            var mostrar = senha.type === "password";
            senha.type = mostrar ? "text" : "password";
            alternar.setAttribute("aria-pressed", String(mostrar));
            alternar.setAttribute("aria-label", mostrar ? "Ocultar senha" : "Mostrar senha");
            alternar.querySelector(".icone-mostrar").toggleAttribute("hidden", mostrar);
            alternar.querySelector(".icone-ocultar").toggleAttribute("hidden", !mostrar);
        });
    }

    var mensagens = {
        id_username: { valueMissing: "Informe seu e-mail.", typeMismatch: "Informe um e-mail válido." },
        id_password: { valueMissing: "Informe sua senha." }
    };

    function validar(campo) {
        var erros = document.getElementById(campo.getAttribute("aria-describedby"));
        var texto = "";
        if (campo.validity.valueMissing) texto = mensagens[campo.id].valueMissing;
        else if (campo.validity.typeMismatch) texto = mensagens[campo.id].typeMismatch;
        campo.setAttribute("aria-invalid", texto ? "true" : "false");
        if (erros) erros.textContent = texto;
        return !texto;
    }

    var campos = form.querySelectorAll(".field-input");
    campos.forEach(function (campo) {
        campo.addEventListener("blur", function () { if (campo.value) validar(campo); });
    });

    form.addEventListener("submit", function (evento) {
        var ok = true;
        campos.forEach(function (campo) { ok = validar(campo) && ok; });
        if (!ok) evento.preventDefault();
    });
})();
