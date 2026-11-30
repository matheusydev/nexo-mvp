(function () {
    "use strict";
    var form = document.getElementById("form-oportunidade");
    if (!form) return;

    var MAX_HABILIDADES = 10;
    var previa = function (nome) { return document.querySelector('[data-previa="' + nome + '"]'); };

    function modalidade() {
        return form.querySelector('input[name="modality"]:checked').value;
    }

    // Mostra só os campos da modalidade escolhida.
    function aplicarModalidade() {
        var atual = modalidade();
        document.querySelectorAll("[data-so]").forEach(function (el) {
            var visivel = el.dataset.so === atual;
            el.hidden = !visivel;
            el.querySelectorAll("input, select, textarea").forEach(function (campo) { campo.disabled = !visivel; });
        });
        atualizarPrevia();
    }

    form.querySelectorAll('input[name="modality"]').forEach(function (radio) {
        radio.addEventListener("change", aplicarModalidade);
    });

    // Vagas: botões − e +.
    var vagas = document.getElementById("id_slots");
    form.querySelectorAll("[data-passo]").forEach(function (botao) {
        botao.addEventListener("click", function () {
            var valor = (parseInt(vagas.value, 10) || 0) + parseInt(botao.dataset.passo, 10);
            vagas.value = Math.min(parseInt(vagas.max, 10), Math.max(parseInt(vagas.min, 10), valor));
            vagas.dispatchEvent(new Event("input", { bubbles: true }));
        });
    });

    // Habilidades como chips.
    var campoHabilidade = document.getElementById("campo-habilidade");
    var oculto = document.getElementById("id_skills");
    var lista = document.getElementById("lista-habilidades");
    var errosHabilidades = document.getElementById("erros-skills");
    var habilidades = oculto.value.split(",").map(function (h) { return h.trim(); }).filter(Boolean);

    function desenharHabilidades() {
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
                desenharHabilidades();
                campoHabilidade.focus();
            });
            item.appendChild(remover);
            lista.appendChild(item);
        });
        oculto.value = habilidades.join(", ");
        atualizarPrevia();
    }

    function adicionarHabilidade() {
        var nome = campoHabilidade.value.replace(/,/g, "").trim();
        errosHabilidades.textContent = "";
        if (!nome) return;
        var repetida = habilidades.some(function (h) { return h.toLocaleLowerCase("pt-BR") === nome.toLocaleLowerCase("pt-BR"); });
        if (repetida) { errosHabilidades.textContent = "Essa habilidade já foi adicionada."; return; }
        if (habilidades.length >= MAX_HABILIDADES) { errosHabilidades.textContent = "Limite de " + MAX_HABILIDADES + " habilidades."; return; }
        habilidades.push(nome);
        campoHabilidade.value = "";
        desenharHabilidades();
    }

    campoHabilidade.addEventListener("keydown", function (evento) {
        if (evento.key === "Enter" || evento.key === ",") {
            evento.preventDefault();
            adicionarHabilidade();
        } else if (evento.key === "Backspace" && !campoHabilidade.value && habilidades.length) {
            habilidades.pop();
            desenharHabilidades();
        }
    });
    campoHabilidade.addEventListener("blur", adicionarHabilidade);

    // Prévia do cartão.
    var titulo = document.getElementById("id_title");
    var descricao = document.getElementById("id_description");
    var categoria = document.getElementById("id_category");
    var prazo = document.getElementById("id_deadline");
    var icones = document.getElementById("icones-categoria");

    function texto(el, valor) {
        el.textContent = valor || el.dataset.vazio;
        el.classList.toggle("is-placeholder", !valor);
    }

    function atualizarPrevia() {
        texto(previa("titulo"), titulo.value.trim());
        var desc = descricao.value.trim();
        texto(previa("descricao"), desc.length > 160 ? desc.slice(0, 157) + "..." : desc);

        var chips = previa("chips");
        chips.textContent = "";
        var opcao = categoria.selectedOptions[0];
        if (opcao && opcao.value) {
            var chip = document.createElement("li");
            chip.className = "chip chip--categoria";
            var icone = icones.content.querySelector('[data-slug="' + opcao.value + '"] svg');
            if (icone) chip.appendChild(icone.cloneNode(true));
            chip.appendChild(document.createTextNode(opcao.textContent));
            chips.appendChild(chip);
        }
        habilidades.slice(0, 3).forEach(function (nome) {
            var li = document.createElement("li");
            li.className = "chip";
            li.textContent = nome;
            chips.appendChild(li);
        });
        if (habilidades.length > 3) {
            var mais = document.createElement("li");
            mais.className = "chip";
            mais.textContent = "+" + (habilidades.length - 3);
            chips.appendChild(mais);
        }

        var n = parseInt(vagas.value, 10) || 0;
        previa("vagas").textContent = n + (n === 1 ? " vaga aberta" : " vagas abertas");

        if (prazo.value) {
            var data = new Date(prazo.value + "T00:00:00");
            previa("prazo").textContent = "Inscrições até " + data.toLocaleDateString("pt-BR", { day: "numeric", month: "short" });
        } else {
            previa("prazo").textContent = "Inscrições até —";
        }
    }

    form.addEventListener("input", atualizarPrevia);
    form.addEventListener("change", atualizarPrevia);

    // Validação básica no envio.
    function mensagem(campo) {
        if (campo.disabled) return "";
        var obrigatorio = campo.required || campo.dataset.obrigatorioEm === modalidade();
        if (obrigatorio && !campo.value.trim()) return campo.dataset.erroVazio;
        if (campo.type === "url" && campo.value && !campo.validity.valid) return "Informe um link válido, começando com https://.";
        if (campo.type === "number" && campo.value && !campo.validity.valid) return "Informe um número entre " + campo.min + " e " + campo.max + ".";
        return "";
    }

    function validar(campo) {
        var msg = mensagem(campo);
        var erros = document.getElementById(campo.getAttribute("aria-describedby").split(" ").pop());
        campo.setAttribute("aria-invalid", msg ? "true" : "false");
        if (erros) erros.textContent = msg;
        return !msg;
    }

    var validaveis = form.querySelectorAll("[data-erro-vazio]");
    validaveis.forEach(function (campo) {
        campo.addEventListener("blur", function () { if (campo.getAttribute("aria-invalid") === "true" || campo.value) validar(campo); });
    });

    form.addEventListener("submit", function (evento) {
        adicionarHabilidade();
        var primeiro = null;
        validaveis.forEach(function (campo) {
            if (!validar(campo) && !primeiro) primeiro = campo;
        });
        if (primeiro) {
            evento.preventDefault();
            primeiro.focus();
        }
    });

    desenharHabilidades();
    aplicarModalidade();
})();
