# Cobertura integral

Usar só quando o pedido cobre o produto inteiro. O risco é conhecido: a lista de telas sai da memória de quem lista, a prioridade vira escopo, as telas secundárias ficam para depois e o resultado é medido contra a própria lista. O remédio é confrontar a lista com fontes independentes e dar um destino a cada coisa encontrada.

Isto é controle interno. Montar e manter os registros sem pedir aprovação nem relatar o andamento. A pessoa recebe o produto revisado e, no fim, os números. Os arquivos ficam em uma pasta local fora do que é distribuído.

| Pedido integral | Concluído quando |
| --- | --- |
| Implementação | Toda superfície tem decisão verificada, nenhuma descoberta ficou sem destino e não há regressão aberta |
| Prévia | A direção foi demonstrada em uma tarefa difícil e em uma tela secundária, e cada superfície tem decisão planejada |
| Auditoria | Toda superfície tem registro de inspeção. Nada é editado |

## 1. Montar o inventário quase sem digitar

~~~text
python scripts/descobrir.py codigo PASTA --saida descobertas-codigo.json
python scripts/descobrir.py manual NOTAS.txt --tipo navegacao --fonte navegacao --saida descobertas-navegacao.json
python scripts/descobrir.py rascunho descobertas-codigo.json descobertas-navegacao.json --saida inventario.json \
    --evidencias evidencias.json [--dispositivos celular,tablet,desktop] [--perfil "quem usa"]
~~~

- **Duas fontes por caminhos diferentes.** O código (rotas, telas, diálogos, abas, saídas, permissões) e uma fonte que não saiu dele: navegação observada, árvore de acessibilidade, testes de jornada, documentação. Para páginas locais, `navegador.py ENTRADA --seguir 20` grava a navegação sozinho. Nas demais, anotar uma linha por achado: `chave | onde foi visto`. Listagem de rotas, manifesto de build e tipos gerados contam como a mesma fonte que o código.
- **Procurar o que lista de rotas não mostra:** tela sem link no menu, diálogo aberto por estado, aba sem endereço, passo que só aparece depois de salvar, permissão negada, impressão, exportação, vazio, erro, sessão expirada.
- **O rascunho** cria uma linha por tela com entrada, estado e dispositivos preenchidos, e as evidências pendentes de cada par. Resta dizer a `tarefa` de cada tela, o que obriga a saber para que ela serve, e dar destino ao que ele deixou em `pendencias`.
- Guardar uma cópia do primeiro inventário como base (`--base`). Área que não pôde ser descoberta vai em `incertezas`, e enquanto existir o trabalho não é integral.

Cada descoberta termina em um de três lugares: **superfície** (a linha cita a chave em `descobertas`; rota dinâmica é um modelo só, com `entradas_cobertas`), **exclusão** com `motivo` e `prova` (rota de API, redirecionamento) ou **pendência** com `motivo`, que impede a conclusão.

Unidade de revisão é superfície mais dispositivo. `tipo` distingue `tela`, `variante` (aba, diálogo, estado, saída, com `variante_de`) e `jornada` (sequência de `passos`). Dispositivo que não se aplica vai em `inaplicaveis` com motivo. Não multiplicar perfis, temas e idiomas às cegas: incluir só o que muda o que a pessoa vê ou faz.

## 2. Trabalhar e registrar o mínimo

Começar cedo por uma tarefa difícil e por uma área que costuma ser esquecida: é onde a direção falha. Depois de cada lote, atualizar as linhas daqueles pares em `evidencias.json`. Esse arquivo é o registro de retomada: se o contexto acabar, a conferência diz em que par continuar.

| Situação | Campos |
| --- | --- |
| `pendente` ou `bloqueada` | `motivo`. Pendente com `decisao` conta como planejado |
| `verificada` ou `previa` | `decisao`, `destino`, `mudanca`, `teste`, `revisao`, captura `depois` e, salvo em tela nova, `antes` |
| `auditada` | `inspecao` (`renderizada` ou `codigo`) e `achados` ou `sem_achados` |

| Decisão | Acrescentar |
| --- | --- |
| `redesenhada` | `problema` observado |
| `integrada` | `acoes` no inventário e `acoes_destino` dizendo onde cada ação antiga funciona |
| `nova` | `necessidade`, com `nova` igual a true no inventário |
| `mantida` | `justificativa` específica e a `alternativa` concreta que foi considerada. Uma frase cada |

Frases curtas e específicas. Texto vazio, marcador e frase genérica são recusados, e a mesma descrição de mudança em telas diferentes também: trocar o tema global não é revisar tela. Manter uma tela boa é legítimo, mas não esconde defeito: falha conhecida vai em `abertos` e impede o status verificado. As capturas são PNG na pasta das evidências. Nunca reutilizar captura entre dispositivos.

Declarar em `compartilhados` os arquivos de tema, leiaute e tokens, e anotar em cada evidência a revisão vista em `dependencias`. Quando o arquivo muda, as evidências que dependem dele vencem sozinhas e só elas pedem nova inspeção.

## 3. Conferir

~~~text
python scripts/cobertura.py inventario.json evidencias.json --completo \
    --descobertas descobertas-codigo.json descobertas-navegacao.json \
    --base inventario-base.json [--modo implementacao|previa|auditoria] [--json]
~~~

A saída junta os pares pelo mesmo motivo, conta descobertas mapeadas, excluídas, pendentes e sem destino, e termina com `Retomar em ...` enquanto houver trabalho. Código 0: registros consistentes no modo pedido. Código 1: incompleto. Código 2: entrada inválida. Refazer a descoberta ao final, porque o trabalho cria e remove telas.

O código 0 descreve os registros. Não mede qualidade nem prova que os testes foram executados. Ao relatar, dizer de onde veio o denominador. Sem `--completo`, a ferramenta confere apenas o inventário declarado, o que serve a recortes.

## Exemplo

`assets/exemplo-integral` traz um aplicativo fictício de seis páginas, as duas fontes, inventário, base e evidências pendentes. A conferência acima, rodada nessa pasta com `../../scripts/cobertura.py`, dá código 1: doze descobertas conciliadas, uma excluída com prova, dezessete pares aguardando inspeção. Mostra o formato, não é modelo de design.

## Limites

O coletor reconhece rotas por pasta, rotas e telas declaradas e páginas HTML. O restante é heurística e pode trazer candidatas a mais ou a menos. Não vê rotas montadas em tempo de execução, flags remotas, papéis decididos no servidor nem telas nativas fora dos padrões reconhecidos: nesses casos a anotação manual é o caminho. Nenhuma ferramenta daqui executa o produto, autentica ou decide se uma tela está boa.
