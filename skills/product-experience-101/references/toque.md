# Celular e tablet

Abrir quando o produto é usado com toque. Os princípios gerais de recomposição e de uso do espaço estão em [adaptação](adaptacao.md).

## Celular

A pessoa usa em pé, com uma mão, com pressa e é interrompida. A tela é estreita e alta, e parte dela pertence ao sistema.

- **Alcance.** Ação principal e navegação frequente na metade de baixo. Topo para título e ações raras. Ação destrutiva longe da principal.
- **Essencial de imediato.** A primeira tela responde o que a pessoa veio ver ou fazer. Menos rolagem: cortar moldura e repetição antes de cortar conteúdo.
- **Proporção.** Componentes no tamanho do toque, e não maiores. Título enorme, botão de 100 px de altura e cartão que mostra um número só gastam a tela inteira com pouco. Usar a largura toda: margem lateral curta, sem coluna central.
- **Preenchimento rápido.** Pedir pouco, lembrar o que já se sabe, oferecer padrão e escolha em vez de digitação. Tipo de campo e `inputmode`, `autocomplete` e `enterkeyhint` adequados fazem o teclado certo aparecer. Rótulo sempre visível, erro junto ao campo e sem apagar o que foi digitado.
- **Teclado aberto.** O campo em foco e a ação de continuar ficam visíveis com o teclado ocupando metade da tela.
- **Interrupção.** Voltar do segundo plano, de uma ligação ou de um recarregamento encontra a tarefa onde estava: rascunho salvo, posição de rolagem, filtros, passo atual.
- **Navegação por toque.** Gesto sempre com alternativa visível. Nada depende de passar o ponteiro por cima. Alvos com 24 px no mínimo e área confortável de cerca de 44 px, com espaço entre vizinhos.
- **Altura real e áreas seguras.** As barras do navegador aparecem e somem: usar altura dinâmica e não fixar o conteúdo a `100vh`. Respeitar entalhe, cantos e a barra de gestos. Barra presa embaixo não cobre o último item da lista.
- **Tabelas e gráficos.** Reorganizar em vez de esconder. Coluna que decide continua acessível. Gráfico legível sem pinça, com o valor também em texto.

## Tablet

Categoria própria: tela grande usada com as mãos, em duas orientações, muitas vezes com teclado, ponteiro ou caneta, e em janela dividida. Tratar como celular esticado desperdiça a tela. Tratar como computador supõe mouse e precisão que podem não existir.

- **Orientação.** Retrato e paisagem são composições diferentes da mesma tela. Girar não perde seleção, rolagem nem o que foi digitado.
- **Painéis simultâneos.** Lista e detalhe lado a lado, navegação contextual ao lado do conteúdo, inspetor que abre sem cobrir o objeto. Em retrato, o segundo painel pode virar camada.
- **Formulários.** Grupos curtos lado a lado, linha com campos de tamanho proporcional ao dado. Campo de CEP com 800 px de largura é sinal de coluna de celular esticada.
- **Entrada híbrida.** Alvos de toque mesmo com ponteiro presente, estados de foco e atalhos quando há teclado, realce ao passar o ponteiro como complemento e nunca como único caminho.
- **Janela redimensionável.** Em tela dividida o aplicativo pode ter a largura de um celular: o leiaute segue o espaço disponível, e não o nome do aparelho.
- **Caneta**, quando o produto envolve anotar, desenhar ou assinar: precisão maior, palma apoiada na tela e ação equivalente por toque.

## Conferir

~~~text
python scripts/navegador.py PAGINA --saida PASTA --tamanhos celular,tablet --varrer
~~~

A emulação mede geometria com toque ativado. Não reproduz teclado virtual, entalhe, barras do navegador nem o alcance da mão: dizer que foi emulação e, havendo aparelho ou simulador, conferir neles o preenchimento com teclado aberto, a rotação e o retorno do segundo plano.
