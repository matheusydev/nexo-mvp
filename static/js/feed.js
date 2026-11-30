(function () {
    "use strict";

    // Busca no cliente: filtra os cartões enquanto digita.
    var busca = document.getElementById("busca-global");
    var cartoes = document.querySelectorAll("#lista-oportunidades .opportunity-card");
    var vazio = document.getElementById("vazio-busca");
    if (busca && cartoes.length) {
        busca.addEventListener("input", function () {
            var termo = busca.value.trim().toLocaleLowerCase("pt-BR");
            var visiveis = 0;
            cartoes.forEach(function (cartao) {
                var mostra = !termo || cartao.dataset.busca.indexOf(termo) !== -1;
                cartao.hidden = !mostra;
                if (mostra) visiveis++;
            });
            vazio.hidden = visiveis > 0;
        });
    }

    // Filtro por categoria.
    var filtro = document.getElementById("filtro-categoria");
    if (filtro) {
        filtro.addEventListener("change", function () { filtro.form.submit(); });
    }

    // Modal de denúncia.
    var modal = document.getElementById("modal-denuncia");
    if (!modal) return;
    var form = modal.querySelector("form");
    var motivo = modal.querySelector("#id_reason");
    var erros = modal.querySelector("#erros-reason");

    document.addEventListener("click", function (evento) {
        var abrir = evento.target.closest('[data-abrir-modal="modal-denuncia"]');
        if (abrir) {
            form.reset();
            erros.textContent = "";
            motivo.removeAttribute("aria-invalid");
            form.elements.opportunity.value = abrir.dataset.oportunidade;
            modal.showModal();
            motivo.focus();
        }
        if (evento.target.closest("[data-fechar-modal]")) modal.close();
    });

    form.addEventListener("submit", function (evento) {
        if (!motivo.value.trim()) {
            evento.preventDefault();
            motivo.setAttribute("aria-invalid", "true");
            erros.textContent = "Descreva o motivo da denúncia.";
            motivo.focus();
        }
    });
})();
