# Direção visual

Este guia converte crítica em decisão. Vale para todas as áreas, inclusive menus, estados transitórios, telas de erro, impressão e exportação. As regras descrevem escolhas que enfraquecem a leitura e como refazê-las, e não detectam quem fez uma interface. Nenhuma estética é a certa de antemão: ver [criação](criacao.md) para a direção e [autocrítica](critica.md) para julgar o resultado.

## Três naturezas de achado

| Natureza | O que é | O que fazer |
| --- | --- | --- |
| Veto editorial | Escolha que esta skill rejeita por padrão porque enfeita sem informar | Refazer na origem, salvo a exceção descrita em cada item |
| Indício contextual | Sinal que pode ser problema ou escolha válida, conforme o produto | Olhar a tela renderizada e decidir com a tarefa em mãos |
| Defeito funcional | Algo que impede ou dificulta o uso, como foco invisível ou alvo minúsculo | Corrigir. Preferência de estilo não justifica manter |

Para cada achado, registrar a razão, a correção e quando preservar. Tratar marca aprovada como dado do projeto: propor uso disciplinado, não substituição.

## Distribuir a cor por função

O problema mais comum não é a cor escolhida. É a mesma cor em navegação, títulos, valores, ícones, etiquetas e bordas, até não indicar mais nada.

1. Listar os papéis que pedem distinção neste produto: marca, ação principal, foco, seleção, navegação, categorias, estados de retorno, séries de dados.
2. Dar a cada papel um tratamento e escrever o que a cor de marca **não** faz. Seleção, link e foco pedem sinais distintos entre si. Uma cor não deve significar duas coisas na mesma tela.
3. Conferir apelidos de variável, transparências, tons vizinhos, temas e estados: `--destaque`, `--link` e um roxo a 12% de opacidade são a mesma família.
4. Decidir a presença da cor pela tarefa e pela identidade: contida, reservada a um ou dois papéis, ou expressiva, em áreas maiores e intencionais. As duas são legítimas. Na dúvida, compor as duas na mesma tela e comparar.
5. Tirar a cor. Em cinza, ação, contexto, valor e unidade precisam continuar legíveis por posição, peso, tamanho e texto. Reintroduzir os destaques um a um.

Não existe proporção correta de neutro e destaque, e nenhuma cor é proibida pelo nome. Trocar o matiz e manter a distribuição não resolve. Contar seletores que usam uma variável é um sinal estático útil para saber onde olhar, nunca uma medida de área visível. Cores de estado acompanham ícone e texto, e a direção de um número não decide se ele é bom.

## Faixas e marcas de borda

**Veto.** Faixa colorida na lateral ou no topo de cartões, painéis e avisos, usada para dar acabamento. Aparece como borda física ou lógica, em qualquer lado e em leiautes da direita para a esquerda, como pseudo-elemento, sombra interna sem desfoque, filho posicionado, coluna estreita de grade, degradê de parada dura ou retângulo em SVG.

**Correção.** Refazer a hierarquia com alinhamento, proximidade, contraste tipográfico e conteúdo. Mover a faixa para outra borda é o mesmo problema.

**Preservar** quando a marca informa e não depende só da cor: indicador de foco, cursor de texto, item selecionado com outro sinal além da cor, série ou eixo de gráfico, citação, linha do tempo, erro com ícone e texto.

## Fundos e superfícies

- **Veto.** Padrões decorativos de fundo: quadriculado, pontilhado, malha em perspectiva, trama técnica, halos e degradês de ambiente, inclusive sutis, no tema escuro, em SVG, pseudo-elemento ou canvas. **Preservar** linhas de referência de gráfico, grade de editor e guias de tabela na área em que ajudam a ler, dizendo o que cada uma ajuda a ler.
- **Indício.** Brilho, vidro fosco, sombra dupla, o mesmo raio em tudo, ícone dentro de quadrado dentro de cartão, cartão dentro de cartão, tudo em cápsulas, divisor em toda linha. Cada um pode servir a um produto. Juntos e repetidos, produzem telas que não distinguem o que importa. Perguntar o que cada camada separa. Se a resposta for nada, remover.
- Derivar superfícies da função: o que é contínuo fica contínuo, o que é objeto manipulável ganha contorno, o que flutua sobre o conteúdo ganha elevação.

## Tipografia

**Indício.** Fonte escolhida por hábito. Inter, Geist, Poppins, Manrope e Space Grotesk são boas fontes e aparecem em toda parte porque são o primeiro resultado. O mesmo vale para a fórmula de fundo creme, serifa editorial em itálico, legendas minúsculas em monoespaçada e numeração artificial de seções. A presença de uma delas é um lembrete para conferir se houve escolha, não um defeito. Uma família já existente e bem ajustada pode vencer.

Quando a escolha não for óbvia, comparar alternativas licenciadas e disponíveis no tamanho e na largura reais:

- A fonte declarada carregou de fato? Conferir a fonte efetiva e o fallback, e se o leiaute salta quando ela chega.
- Peso, ritmo e largura em texto corrido, rótulo e número. Recursos numéricos como algarismos tabulares e zero cortado costumam vir desligados e precisam ser ativados.
- Ampliação de 200%, quebras de linha, truncamento e idiomas com palavras longas.
- Distinção entre 0 e O, entre I, l e 1. Acentos, moedas, negativos, separador decimal e alinhamento de colunas numéricas.

Adaptar a prova ao idioma e à formatação regional do produto:

- Configurações de compartilhamento e colaboração
- 98,7% · 1.024,0 ms · −0,8 p.p. · R$ −1.250,00 · 03/09/2026
- Arquivo 01 · Objeto O1 · Linha Il1

Evitar microtexto em caixa alta espaçada, título gigante e fino e monoespaçada como enfeite. Não há fonte melhor para todos, e a preferida de quem escolhe pode não ser a que se lê mais depressa. Não baixar nem trocar a fonte da marca por gosto.

## Tirar a aparência de demonstração

Sinais de que a tela foi montada para parecer cheia e não para ser usada: quatro métricas simétricas sem relação com a tarefa, setas verdes automáticas, séries artificialmente suaves, gráfico decorativo, números redondos demais, atalhos de teclado que não existem, animação de entrada a cada visita, texto promocional em área operacional.

Testar com o que o uso real traz: lista longa, nome extremo, valor negativo, falha parcial, rede lenta, acesso restrito, primeiro uso e centésimo uso. Respeitar a preferência por movimento reduzido. Preservar o detalhe expressivo que ajuda: o movimento que mostra de onde algo veio, a ilustração que explica um estado vazio, a cor que identifica uma série.

| Se aparecer | Reconstruir a partir de |
| --- | --- |
| Saudação enorme e quatro indicadores iguais | Próxima ação, contextos recentes, fila real e uma exceção verificável |
| Cartão dentro de cartão, borda e sombra em toda seção | Alinhamento, ritmo, superfície contínua e separação pela função |
| Gráfico para ocupar espaço, anel sem referência | Pergunta, valor, unidade, referência e evolução documentada |
| Barra lateral enorme, títulos redundantes | Caminho de retorno, objeto atual e ação contextual |
| Campos no centro de uma área vazia com texto motivacional | Sequência operacional, foco correto e ajuda no ponto de dúvida |

## Cortesia sem propaganda

Escrever como uma pessoa da equipe ajudaria no atendimento. Usar o vocabulário do produto, com o mesmo nome para a mesma ação em todas as telas. Não presumir gênero, intenção, familiaridade ou sucesso. Evitar superlativos, ícones de brilho, falsa intimidade e exclamações automáticas.

- **Retomada.** "Faltam duas etapas para concluir." Ação "Continuar preenchimento".
- **Erro.** "A conexão caiu. Tentar novamente." Acrescentar "Rascunho salvo neste dispositivo" apenas após confirmação local.
- **Comparação.** "O método mudou em outubro. Para comparar, escolha datas com o mesmo método."
- **Primeiro registro.** Exibir o resultado e a data de referência. Dispensar gráfico de tendência vazio e promessas.
- **Conclusão.** "Relatório pronto para revisar." Ação "Ver prévia".
