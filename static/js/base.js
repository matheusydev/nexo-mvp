/* Comportamentos do cabeçalho e do menu comuns às telas internas. */
(function () {
    "use strict";

    // Menu lateral no mobile.
    var botaoMenu = document.querySelector(".site-header-menu");
    var menu = document.getElementById("menu-principal");
    if (botaoMenu && menu) {
        botaoMenu.addEventListener("click", function () {
            var aberto = botaoMenu.getAttribute("aria-expanded") === "true";
            botaoMenu.setAttribute("aria-expanded", String(!aberto));
            botaoMenu.setAttribute("aria-label", aberto ? "Abrir menu" : "Fechar menu");
            menu.classList.toggle("is-open", !aberto);
        });
    }

    // Menus suspensos (usuário e ações dos cartões).
    function fecharTodos(excecao) {
        document.querySelectorAll('[aria-haspopup="true"][aria-expanded="true"]').forEach(function (b) {
            if (b === excecao) return;
            b.setAttribute("aria-expanded", "false");
            b.nextElementSibling.hidden = true;
        });
    }

    document.addEventListener("click", function (evento) {
        var gatilho = evento.target.closest('[aria-haspopup="true"]');
        if (gatilho) {
            var aberto = gatilho.getAttribute("aria-expanded") === "true";
            fecharTodos(gatilho);
            gatilho.setAttribute("aria-expanded", String(!aberto));
            gatilho.nextElementSibling.hidden = aberto;
            return;
        }
        if (!evento.target.closest(".dropdown")) fecharTodos();
    });

    document.addEventListener("keydown", function (evento) {
        if (evento.key === "Escape") fecharTodos();
        // Atalho "/" para a busca.
        var alvo = evento.target;
        var digitando = alvo.closest("input, textarea, select, [contenteditable]");
        var busca = document.getElementById("busca-global");
        if (evento.key === "/" && !digitando && busca) {
            evento.preventDefault();
            busca.focus();
        }
    });

    // Modais: [data-abrir-modal="id"] abre; [data-fechar-modal] fecha.
    // data-oportunidade preenche o campo oculto "opportunity" do formulário.
    document.addEventListener("click", function (evento) {
        var abrir = evento.target.closest("[data-abrir-modal]");
        if (abrir) {
            var modal = document.getElementById(abrir.dataset.abrirModal);
            if (!modal) return;
            var form = modal.querySelector("form");
            if (form) {
                form.reset();
                // reset() não desfaz valores de campos ocultos preenchidos em aberturas anteriores
                // (ex.: a denúncia de "Suspender autor" vazando para "Suspender" na aba Usuários).
                form.querySelectorAll('input[type="hidden"]').forEach(function (campo) {
                    if (!("padrao" in campo.dataset)) campo.dataset.padrao = campo.value;
                    campo.value = campo.dataset.padrao;
                });
                form.querySelectorAll(".field-errors").forEach(function (e) { e.textContent = ""; });
                form.querySelectorAll("[aria-invalid]").forEach(function (e) { e.removeAttribute("aria-invalid"); });
                if (abrir.dataset.oportunidade && form.elements.opportunity) {
                    form.elements.opportunity.value = abrir.dataset.oportunidade;
                }
                // As abas trocam a URL no cliente; "next" volta para a aba que está aberta agora.
                if (form.elements.next) form.elements.next.value = location.pathname + location.search;
                // data-campo-<nome>="valor" preenche o campo oculto <nome>.
                Object.keys(abrir.dataset).forEach(function (chave) {
                    if (chave.indexOf("campo") !== 0) return;
                    var nome = chave.slice(5).toLowerCase();
                    if (form.elements[nome]) form.elements[nome].value = abrir.dataset[chave];
                });
            }
            // data-campo-nome também preenche textos [data-preencher="nome"] no modal.
            modal.querySelectorAll("[data-preencher]").forEach(function (alvo) {
                var chave = "campo" + alvo.dataset.preencher.charAt(0).toUpperCase() + alvo.dataset.preencher.slice(1);
                alvo.textContent = abrir.dataset[chave] || "";
            });
            fecharTodos();
            modal.showModal();
            var foco = modal.querySelector("textarea, input:not([type=hidden])");
            if (foco) foco.focus();
            return;
        }
        var fechar = evento.target.closest("[data-fechar-modal]");
        if (fechar) fechar.closest("dialog").close();
    });

    // Validação básica: campos com data-erro-vazio não podem ficar vazios.
    document.querySelectorAll("dialog form").forEach(function (form) {
        form.addEventListener("submit", function (evento) {
            form.querySelectorAll("[data-erro-vazio]").forEach(function (campo) {
                if (campo.value.trim()) return;
                evento.preventDefault();
                campo.setAttribute("aria-invalid", "true");
                var erros = document.getElementById(campo.getAttribute("aria-describedby"));
                if (erros) erros.textContent = campo.dataset.erroVazio;
                campo.focus();
            });
        });
    });
})();
