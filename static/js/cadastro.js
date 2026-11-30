(function () {
    "use strict";
    var form = document.getElementById("cadastro-form");
    if (!form) return;

    form.querySelectorAll(".field-action[aria-controls]").forEach(function (botao) {
        var campo = document.getElementById(botao.getAttribute("aria-controls"));
        botao.addEventListener("click", function () {
            var mostrar = campo.type === "password";
            campo.type = mostrar ? "text" : "password";
            botao.setAttribute("aria-pressed", String(mostrar));
            botao.setAttribute("aria-label", mostrar ? "Ocultar senha" : "Mostrar senha");
            botao.querySelector(".icone-mostrar").toggleAttribute("hidden", mostrar);
            botao.querySelector(".icone-ocultar").toggleAttribute("hidden", !mostrar);
        });
    });

    var senha = document.getElementById("id_password1");
    var confirmacao = document.getElementById("id_password2");

    function mensagem(campo) {
        var v = campo.validity;
        if (v.valueMissing) {
            return {
                id_full_name: "Informe seu nome completo.",
                id_email: "Informe seu e-mail.",
                id_password1: "Crie uma senha.",
                id_password2: "Confirme sua senha."
            }[campo.id];
        }
        if (v.typeMismatch) return "Informe um e-mail válido.";
        if (v.tooShort) return "A senha precisa ter pelo menos 8 caracteres.";
        if (campo === confirmacao && confirmacao.value !== senha.value) return "As senhas não coincidem.";
        return "";
    }

    function validar(campo) {
        var texto = mensagem(campo);
        var erros = document.getElementById(campo.getAttribute("aria-describedby"));
        campo.setAttribute("aria-invalid", texto ? "true" : "false");
        if (erros) erros.textContent = texto;
        return !texto;
    }

    var campos = form.querySelectorAll(".field-input");
    campos.forEach(function (campo) {
        campo.addEventListener("blur", function () { if (campo.value) validar(campo); });
    });
    senha.addEventListener("input", function () { if (confirmacao.value) validar(confirmacao); });

    form.addEventListener("submit", function (evento) {
        var ok = true;
        campos.forEach(function (campo) { ok = validar(campo) && ok; });
        if (!ok) evento.preventDefault();
    });
})();
