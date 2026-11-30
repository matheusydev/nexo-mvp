(function () {
    "use strict";
    var form = document.getElementById("form-perfil");
    if (!form) return;

    var MAX_HABILIDADES = 15;
    var MAX_FOTO = 2 * 1024 * 1024;

    // Prévia e validação da foto.
    var foto = document.getElementById("id_photo");
    var previa = document.getElementById("previa-foto");
    var errosFoto = document.getElementById("erros-photo");
    foto.addEventListener("change", function () {
        errosFoto.textContent = "";
        var arquivo = foto.files[0];
        if (!arquivo) return;
        if (!/^image\/(jpeg|png|webp)$/.test(arquivo.type)) {
            errosFoto.textContent = "Use uma imagem JPG, PNG ou WebP.";
            foto.value = "";
            return;
        }
        if (arquivo.size > MAX_FOTO) {
            errosFoto.textContent = "A imagem deve ter até 2 MB.";
            foto.value = "";
            return;
        }
        var img = document.createElement("img");
        img.alt = "";
        img.src = URL.createObjectURL(arquivo);
        previa.textContent = "";
        previa.appendChild(img);
    });

    // Contador de caracteres.
    document.querySelectorAll("[data-contador]").forEach(function (saida) {
        var campo = document.getElementById(saida.dataset.contador);
        function atualizar() { saida.textContent = campo.value.length + " de " + campo.maxLength + " caracteres"; }
        campo.addEventListener("input", atualizar);
        atualizar();
    });

    // Habilidades como chips.
    var campo = document.getElementById("campo-habilidade");
    var oculto = document.getElementById("id_skills");
    var lista = document.getElementById("lista-habilidades");
    var erros = document.getElementById("erros-skills");
    var habilidades = oculto.value.split(",").map(function (h) { return h.trim(); }).filter(Boolean);

    function desenhar() {
        lista.textContent = "";
        habilidades.forEach(function (nome, indice) {
            var item = document.createElement("li");
            item.className = "chip";
            item.textContent = nome;
            var remover = document.createElement("button");
            remover.type = "button";
            remover.className = "chip-remove";
            remover.setAttribute("aria-label", "Remover " + nome);
            remover.textContent = "×";
            remover.addEventListener("click", function () {
                habilidades.splice(indice, 1);
                desenhar();
                campo.focus();
            });
            item.appendChild(remover);
            lista.appendChild(item);
        });
        oculto.value = habilidades.join(", ");
    }

    function adicionar() {
        var nome = campo.value.replace(/,/g, "").trim();
        erros.textContent = "";
        if (!nome) return;
        var repetida = habilidades.some(function (h) { return h.toLocaleLowerCase("pt-BR") === nome.toLocaleLowerCase("pt-BR"); });
        if (repetida) { erros.textContent = "Essa habilidade já foi adicionada."; return; }
        if (habilidades.length >= MAX_HABILIDADES) { erros.textContent = "Limite de " + MAX_HABILIDADES + " habilidades."; return; }
        habilidades.push(nome);
        campo.value = "";
        desenhar();
    }

    campo.addEventListener("keydown", function (evento) {
        if (evento.key === "Enter" || evento.key === ",") {
            evento.preventDefault();
            adicionar();
        } else if (evento.key === "Backspace" && !campo.value && habilidades.length) {
            habilidades.pop();
            desenhar();
        }
    });
    campo.addEventListener("blur", adicionar);

    // Validação básica.
    function mensagem(el) {
        if (el.required && !el.value.trim()) return el.dataset.erroVazio || "Campo obrigatório.";
        if (el.type === "url" && el.value && !el.validity.valid) return "Informe um link válido, começando com https://.";
        return "";
    }

    var validaveis = form.querySelectorAll("input[required], input[type=url]");
    function validar(el) {
        var msg = mensagem(el);
        var saida = document.getElementById("erros-" + el.name);
        el.setAttribute("aria-invalid", msg ? "true" : "false");
        if (saida) saida.textContent = msg;
        return !msg;
    }
    validaveis.forEach(function (el) {
        el.addEventListener("blur", function () { if (el.value || el.getAttribute("aria-invalid") === "true") validar(el); });
    });

    form.addEventListener("submit", function (evento) {
        adicionar();
        var primeiro = null;
        validaveis.forEach(function (el) { if (!validar(el) && !primeiro) primeiro = el; });
        if (primeiro) {
            evento.preventDefault();
            primeiro.focus();
        }
    });

    desenhar();
})();
