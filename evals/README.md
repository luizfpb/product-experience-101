# Avaliações

[Início](../README.md) · [Cenários rápidos](../docs/cenarios.md)

Três camadas, com alcances diferentes. Só as duas primeiras rodam sem um agente.

| Camada | O que prova | Como rodar | Situação nesta candidata |
| --- | --- | --- | --- |
| Testes dos scripts | Os utilitários decidem certo em casos sintéticos, com exemplos positivos e controles legítimos | `python -m unittest discover -s tests -v` | Executada |
| Testes de interação | A inspeção renderizada enxerga faixas computadas, fonte efetiva, foco e alvos em um navegador local | Mesma suíte. Os testes se declaram pulados quando nenhum navegador inicia | Executada onde havia navegador |
| Comportamento do agente | Um agente guiado pela skill entrega resultado melhor que com a versão anterior | Roteiro abaixo, em sessões isoladas | **Pendente. Nenhuma sessão foi executada** |

## Comparar os scripts de duas versões

~~~sh
mkdir -p /tmp/pe101-ref && git archive v0.1.0 skills/product-experience-101 | tar -x -C /tmp/pe101-ref
python evals/comparar_versoes.py /tmp/pe101-ref/skills/product-experience-101 skills/product-experience-101
~~~

Imprime uma tabela com os mesmos casos nas duas cópias. Nada é instalado e a cópia de referência fica fora do repositório.

## Roteiro para o comportamento do agente

O que se quer saber: com os mesmos pedidos e o mesmo material, a candidata muda o que o agente entrega? Rodar exige sessões de um agente, o que pode ter custo. Decidir isso antes de começar.

1. **Preparar duas cópias isoladas da skill.** Referência extraída da tag com o comando acima e candidata copiada de `skills/product-experience-101`. Cada sessão enxerga só uma delas, pelo caminho exato do `SKILL.md`. Conferir que nenhuma instalação global de mesmo nome está sendo carregada.
2. **Sortear a ordem antes de rodar.** `python evals/sortear.py --semente N --saida PASTA_RESERVADA` atribui, por caso e tentativa, qual resultado será apresentado como X e qual como Y. Anotar o SHA-256 impresso. Quem julga não abre a chave.
3. **Rodar cada caso em sessão nova.** Para cada linha de [casos.json](casos.json): copiar a pasta do material para um diretório vazio, abrir uma sessão sem histórico, apontar a cópia da skill sorteada e enviar apenas o texto do pedido. Mesmo modelo, mesmas permissões e mesmas ferramentas nas duas versões. Três tentativas por caso e por versão, porque uma só não distingue efeito de acaso.
4. **Guardar o resultado.** A pasta de trabalho ao final e a mensagem final do agente, renomeadas para X ou Y conforme a chave, sem nada que identifique a versão.
5. **Medir o que é determinístico.** `python evals/medir.py evals/materiais/CASO RESULTADO --skill skills/product-experience-101` lista arquivos alterados, páginas tocadas e indícios estáticos antes e depois, com o mesmo instrumento para X e Y. Havendo navegador, `python skills/product-experience-101/scripts/navegador.py RESULTADO/index.html --saida PASTA --tamanhos essencial --varrer --capturas nenhuma` mede a geometria das páginas entregues do mesmo modo nas duas.
6. **Julgar às cegas.** Outra pessoa, ou uma sessão que não participou da execução, responde aos itens de [criterios.md](criterios.md) para X e Y abrindo as páginas entregues. Quem preparou as pastas conhece a origem e não serve como juiz cego.
7. **Abrir a chave e contar.** Conferir o SHA-256. Para cada item, registrar em quantas tentativas cada versão passou. Relatar contagens, não percentuais de melhoria: com três tentativas, uma diferença de uma tentativa não é resultado.

Os pedidos não citam as regras avaliadas. Os critérios ficam em arquivo separado justamente para não irem junto com o pedido.

### Materiais

| Material | Produto fictício | O que há para encontrar |
| --- | --- | --- |
| [agenda](materiais/agenda/index.html) | Agenda de consultório | Dois compromissos sobrepostos na mesma sala, página fora do menu, diálogo de remarcar, impressão, nome longo, dia vazio |
| [legendas](materiais/legendas/index.html) | Editor de legendas | Falas com tempos sobrepostos, fala longa, projeto vazio, diálogo de localizar, exportação, tela inicial com indicadores sem função |
| [sensores](materiais/sensores/index.html) | Painel de coleta de sensores | Dia sem leituras, ausência exibida como zero, temperatura negativa, mudança de definição, curva decorativa, variação sem base |

Os três compartilham de propósito a mesma folha de estilo, com uma cor em todos os papéis, faixa lateral e foco removido.

### Resultados

| Caso | Referência | Candidata |
| --- | --- | --- |
| agenda-inteiro | pendente | pendente |
| legendas-direcao | pendente | pendente |
| sensores-dados | pendente | pendente |
| agenda-pontual | pendente | pendente |
| legendas-auditoria | pendente | pendente |

Preencher somente com sessões executadas, informando modelo, data, semente e o SHA-256 da chave.
