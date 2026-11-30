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
})();
