(function () {
    "use strict";

    // Busca de conversas no cliente.
    var busca = document.getElementById("busca-conversas");
    var lista = document.getElementById("lista-conversas");
    if (busca && lista) {
        var itens = lista.querySelectorAll("li[data-busca]");
        var vazio = lista.querySelector("[data-vazio-busca]");
        busca.addEventListener("input", function () {
            var termo = busca.value.trim().toLocaleLowerCase("pt-BR");
            var visiveis = 0;
            itens.forEach(function (item) {
                var mostra = !termo || item.dataset.busca.indexOf(termo) !== -1;
                item.hidden = !mostra;
                if (mostra) visiveis++;
            });
            vazio.hidden = !itens.length || visiveis > 0;
        });
    }

    // Rola até a última mensagem.
    var mensagens = document.getElementById("mensagens");
    function rolarAoFim() { if (mensagens) mensagens.scrollTop = mensagens.scrollHeight; }
    rolarAoFim();

    // Campo de mensagem: Enter envia, Shift+Enter quebra linha, cresce até 5 linhas.
    var form = document.getElementById("form-mensagem");
    if (form) {
        var campo = form.querySelector("textarea");
        var enviar = form.querySelector('button[type="submit"]');

        function ajustar() {
            campo.style.height = "auto";
            campo.style.height = Math.min(campo.scrollHeight, 140) + "px";
            enviar.disabled = !campo.value.trim();
        }

        campo.addEventListener("input", ajustar);
        campo.addEventListener("keydown", function (evento) {
            if (evento.key === "Enter" && !evento.shiftKey && !evento.isComposing) {
                evento.preventDefault();
                if (campo.value.trim()) form.requestSubmit();
            }
        });
        form.addEventListener("submit", function (evento) {
            if (!campo.value.trim()) evento.preventDefault();
            else enviar.setAttribute("aria-busy", "true");
        });
        ajustar();
    }

    // Consulta periódica (fetch). Desligada até o backend informar a URL.
    var script = document.currentScript || document.querySelector("script[data-atualizar-url]");
    var url = script && script.dataset.atualizarUrl;
    if (url && mensagens) {
        setInterval(function () {
            if (document.hidden) return;
            fetch(url, { headers: { "X-Requested-With": "fetch" }, credentials: "same-origin" })
                .then(function (resposta) { return resposta.ok ? resposta.text() : null; })
                .then(function (html) {
                    if (!html) return;
                    var perto = mensagens.scrollHeight - mensagens.scrollTop - mensagens.clientHeight < 80;
                    mensagens.innerHTML = html;
                    if (perto) rolarAoFim();
                })
                .catch(function () {});
        }, 5000);
    }
})();
