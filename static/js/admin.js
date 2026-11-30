(function () {
    "use strict";

    // Abas: troca no cliente e mantém ?aba= na URL.
    var abas = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));

    function ativar(aba, focar) {
        abas.forEach(function (outra) {
            var ativa = outra === aba;
            outra.setAttribute("aria-selected", String(ativa));
            outra.tabIndex = ativa ? 0 : -1;
            document.getElementById(outra.getAttribute("aria-controls")).hidden = !ativa;
        });
        if (focar) aba.focus();
        var url = new URL(window.location.href);
        url.search = "?aba=" + aba.id.replace("aba-", "");
        history.replaceState(null, "", url);
    }

    abas.forEach(function (aba, indice) {
        aba.tabIndex = aba.getAttribute("aria-selected") === "true" ? 0 : -1;
        aba.addEventListener("click", function (evento) {
            evento.preventDefault();
            ativar(aba, false);
        });
        aba.addEventListener("keydown", function (evento) {
            var destino = null;
            if (evento.key === "ArrowRight") destino = abas[(indice + 1) % abas.length];
            if (evento.key === "ArrowLeft") destino = abas[(indice - 1 + abas.length) % abas.length];
            if (evento.key === "Home") destino = abas[0];
            if (evento.key === "End") destino = abas[abas.length - 1];
            if (destino) {
                evento.preventDefault();
                ativar(destino, true);
            }
        });
    });

    // Busca no cliente dentro de cada aba.
    document.querySelectorAll("[data-filtra]").forEach(function (campo) {
        var lista = document.querySelector(campo.dataset.filtra);
        var linhas = lista.querySelectorAll(".data-row");
        var vazio = lista.querySelector("[data-vazio-busca]");
        campo.form.addEventListener("submit", function (evento) { evento.preventDefault(); });
        campo.addEventListener("input", function () {
            var termo = campo.value.trim().toLocaleLowerCase("pt-BR");
            var visiveis = 0;
            linhas.forEach(function (linha) {
                var mostra = !termo || linha.dataset.busca.indexOf(termo) !== -1;
                linha.hidden = !mostra;
                if (mostra) visiveis++;
            });
            vazio.hidden = !linhas.length || visiveis > 0;
        });
    });

    // Filtro de status envia ao mudar.
    document.querySelectorAll("[data-auto-envio]").forEach(function (select) {
        select.addEventListener("change", function () { select.form.submit(); });
    });
})();
