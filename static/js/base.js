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
})();
