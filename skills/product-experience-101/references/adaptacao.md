# Adaptação entre aparelhos e uso do espaço

Cada contexto de uso recebe uma composição pensada para ele. Responsivo não é o desktop que encolhe, empilha e esconde, nem três leiautes fixos: a interface precisa funcionar em qualquer largura entre a menor e a maior, com janela redimensionada, zoom e orientação trocada. Para o que é específico de toque, ver [celular e tablet](toque.md).

## Recompor, não encolher

Em cada categoria de aparelho, reconsiderar o que a pessoa faz ali e decidir de novo: arquitetura da informação, navegação, hierarquia, distribuição no espaço, densidade, uso de largura e altura, número de colunas, menus e painéis, formulários, tabelas e gráficos, modo de entrada, lugar das ações principais e a continuidade da tarefa quando o tamanho muda.

| | Celular | Tablet | Computador |
| --- | --- | --- | --- |
| Navegação | Poucos destinos sempre à mão, o resto a um toque | Trilho ou painel lateral que respeita a orientação | Estável e visível, com atalhos, sem tomar a área de trabalho |
| Lista e detalhe | Um de cada vez, e a volta preserva posição e filtros | Lado a lado | Lado a lado, com painel de contexto quando ajuda |
| Tabela | Os campos que decidem em cada registro, o resto no detalhe | Colunas prioritárias, rolagem dentro da tabela com a primeira coluna fixa | Tabela inteira, cabeçalho fixo, muitas linhas por tela |
| Formulário | Um assunto por vez, teclado certo, pouco a digitar | Grupos relacionados lado a lado | Grupos em colunas, resumo e consequência ao lado |
| Ações principais | Na zona de alcance do polegar | Perto do conteúdo que afetam, alcançáveis nas duas orientações | Junto ao objeto, também por teclado |
| Dados | Um número ou uma série por vez, com o valor em texto | Gráfico e sua tabela juntos | Vistas relacionadas ao mesmo tempo, comparação lado a lado |

A tabela mostra o tipo de decisão, não um gabarito. O desenho certo sai da tarefa. O que não pode acontecer: informação ou ação que some em um tamanho sem outro caminho para chegar a ela, tablet que repete a coluna do celular esticada, computador que mostra a versão de celular centralizada, e estado da tarefa perdido quando a janela muda de tamanho ou o aparelho gira.

## Inteligência espacial

Olhar a tela renderizada em cada tamanho e procurar espaço que não trabalha:

- vazios grandes sem função, áreas ociosas ao lado de conteúdo que rola, composição desequilibrada;
- aplicativo operacional preso a uma faixa central estreita em monitor grande;
- colunas estreitas demais, quebras de linha evitáveis, componentes esticados ou comprimidos;
- cartões gigantes com pouco conteúdo, gráficos pequenos cercados de espaço sem uso;
- listas e tabelas que mostram poucos registros por tela;
- cabeçalho e navegação que consomem demais, margens e preenchimentos desproporcionais;
- formulários artificialmente longos, modais maiores ou menores do que a tela pede;
- rolagem horizontal acidental, conteúdo cortado ou encoberto;
- o que importa empurrado para fora da primeira vista.

**Espaço negativo intencional** separa grupos, dá ritmo, protege a leitura ou destaca uma única coisa. Texto corrido em coluna de 45 a 90 caracteres com margens largas é escolha, não desperdício. **Desperdício** é o vazio que sobra porque a composição foi pensada para outro tamanho, enquanto o conteúdo útil rola ou espera fora da tela.

Nunca preencher o vazio com componentes, métricas ou decoração a mais. Recompor: alargar a área útil, trocar a pilha por colunas, pôr lista e detalhe lado a lado, trazer para a primeira vista o que estava abaixo, reduzir a moldura, ajustar a densidade, dar ao cartão o tamanho do seu conteúdo.

## Computador e monitores grandes

Tela grande serve para ver junto o que no celular se vê em sequência: informações relacionadas ao mesmo tempo, comparação lado a lado, painéis de contexto, tabelas longas com mais linhas e colunas, menos rolagem e menos idas e voltas. Navegar e operar por teclado. Suportar várias janelas e janela estreita ao lado de outra. A barra lateral precisa justificar a largura que ocupa e poder recolher.

Em 2560 ou 3440 px, a área de trabalho cresce com a janela e ganha colunas ou painéis. O que tem limite é a medida do texto corrido, e não o aplicativo. Conteúdo que não se beneficia de mais largura fica como está, e a largura extra vai para o que está relacionado a ele.

## Técnica

Preferir o que deixa o leiaute decorrer do conteúdo e do espaço. Não impor tecnologia: em plataformas nativas e outros frameworks, usar o equivalente (classes de tamanho de janela, restrições, leiautes adaptativos).

- **Grade e flex fluidos.** `grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr))`, `minmax(0, 1fr)` para colunas que podem encolher, `flex-wrap` com bases reais. Dimensão intrínseca com `min-content`, `max-content`, `fit-content`, `min()`, `max()` e `clamp()`.
- **Componente responde ao próprio espaço.** `container-type: inline-size` e `@container` para o que vive em painéis de larguras diferentes. Media queries ficam para a estrutura da página e para capacidades.
- **Quebras pelo conteúdo.** Alargar e estreitar até a composição quebrar ou desperdiçar e pôr a quebra ali. Nomes de aparelhos não definem quebras.
- **Tipo e espaçamento adaptativos** com `clamp()` entre limites em `rem`. Texto que depende só de `vw` não acompanha o zoom.
- **Altura de tela real.** `dvh`, `svh` e `lvh` no lugar de `100vh`, e `env(safe-area-inset-*)` para as áreas seguras.
- **Capacidade, não largura.** `@media (hover: hover)` e `(pointer: coarse)` dizem como a pessoa aponta. Tela estreita não prova toque, e tela larga não prova mouse.
- **Uma árvore só.** Mesmos componentes e mesma lógica, com leiaute diferente. Não duplicar telas inteiras por aparelho. Quando a estrutura precisa mudar, trocar só a casca de navegação.
- **Tabela larga** rola dentro do próprio contêiner. A página não ganha rolagem horizontal.

São recursos correntes da plataforma web. Confirmar o suporte nos navegadores que o projeto atende antes de depender de um deles.

## Conferir

Tamanhos representativos, para escolher conforme o produto e não para percorrer sempre:

| Categoria | Largura × altura em px de CSS |
| --- | --- |
| Celular | 320×568, 375×812, 390×844, 430×932 |
| Tablet | 768×1024, 820×1180, 1024×768, 1024×1366 |
| Computador | 1280×720, 1366×768, 1440×900, 1920×1080, 2560×1440, 3440×1440 |

~~~text
python scripts/navegador.py PAGINA --saida PASTA --tamanhos essencial --varrer
~~~

`essencial` mede seis tamanhos, do celular pequeno ao monitor largo. `celular`, `tablet`, `desktop` e `repertorio` selecionam outros conjuntos, e pares `LARGURAxALTURA` também valem. `--varrer` redimensiona de 320 a 1920 px e aponta quebras entre os tamanhos escolhidos. A saída tem uma linha por causa: rolagem horizontal, conteúdo fora da tela, encoberto, sobreposto ou cortado, coluna estreita, largura ociosa, caixa pouco preenchida, controle esticado, componente grande no celular, barras altas, tablet igual ao celular, coluna de tabela ou ação que desaparece.

A medição é barata e serve para todas as telas afetadas. O olhar é caro e vai para onde a composição muda, onde houve achado e onde há risco: capturar e abrir só esses casos. Um achado é um lugar para olhar, e a ausência de achados não diz que a composição é boa. Sem navegador, arrastar a largura da janela devagar do menor ao maior tamanho, com o zoom em 200% em uma das passagens, e procurar os itens da lista acima.
