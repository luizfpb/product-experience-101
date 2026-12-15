# Pesquisa que orientou a skill

[Início](../README.md) · [Como funciona](como-funciona.md) · [Avaliações](../evals/README.md)

Registro do que foi consultado e do que cada leitura mudou na skill. As páginas foram lidas por uma ferramenta que resume o conteúdo, portanto o que está aqui é paráfrase e não citação. Acessos em 14 e 15 de dezembro de 2026. Fontes que não puderam ser lidas estão listadas ao final e não sustentam nenhuma regra.

Três tipos de apoio aparecem abaixo e não valem o mesmo:

- **Evidência empírica.** Estudo com método descrito. Quase todos são com pessoas ou com conjuntos pequenos. Aplicar o resultado ao comportamento de um agente é hipótese.
- **Diretriz.** Recomendação de norma ou sistema de design. Diz o que uma organização adota, não o que foi medido.
- **Preferência editorial.** Escolha desta skill ou de um autor. Pode ser contrariada com boa razão.

## Refinamentos da candidata 0.2.1

- **Texturas.** A [técnica F83 do W3C](https://www.w3.org/WAI/WCAG22/Techniques/failures/F83) orienta verificar o contraste onde o fundo mais se aproxima da cor das letras. A [referência de padrões SVG](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/pattern) e o [guia de texturas](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/visually-texture-content) mostram usos distintos da repetição. Por isso, a técnica isolada pede inspeção. O veto a grades decorativas é editorial.
- **Ícones.** As orientações sobre [imagens funcionais](https://www.w3.org/WAI/tutorials/images/functional/), [ambiguidade](https://design-system.service.gov.uk/styles/images/#icons), [escala junto ao texto](https://carbondesignsystem.com/elements/icons/usage/) e [contexto cultural](https://fluent2.microsoft.design/iconography) motivaram a revisão no tamanho de uso e a conferência do nome acessível da ação.
- **Critério editorial.** A [galeria de clichês visuais](https://impeccable.style/slop/) chama atenção para molduras repetidas acima de títulos e ilustrações SVG improvisadas. Investigar se símbolos são intercambiáveis é uma escolha desta skill. A repetição no código não comprova defeito nem autoria.

## Achados que mudaram decisões na 0.2.0

### Convergência visual de interfaces geradas

- **Mecanismo.** Ferramentas diferentes produzem estruturas e composições parecidas para o mesmo pedido. Em um estudo com 5 ferramentas e 24 tarefas (120 interfaces), leiaute e tratamento visual convergiram mais que a cor, e cerca de um quarto dos elementos descritos nas justificativas não estava implementado, proporção maior para elementos funcionais.
- **Onde a regra antiga falhava.** Vetar cores e fontes pelo nome ataca o sintoma menos convergente. E aceitar o relato do agente como prova deixa passar o que não foi feito.
- **Correção.** Variar a operação central e não o tema ([criação](../skills/product-experience-101/references/criacao.md)). Conferir cada promessa do relato contra a tela ([verificação](../skills/product-experience-101/references/verificacao.md)).
- **Exceção.** Convenções de plataforma e padrões universais devem convergir.
- **Como verificar.** Cobrir a marca e perguntar se a tela serviria a outro produto. Abrir cada ação citada no relato.
- **Apoio.** Evidência empírica, um estudo, pré-publicação. <https://arxiv.org/abs/2607.22928> e <https://arxiv.org/html/2607.22928> (v2, 31 jul. 2026, lido em parte). Resumo de trabalho relacionado em <https://www.microsoft.com/en-us/research/publication/interrogating-design-homogenization-in-web-vibe-coding/> (só o resumo).

### Nenhum indicador classifica autoria

- **Mecanismo.** Levantamento em larga escala não encontrou aumento de roxo em sites no período analisado e afirma que seus indicadores não devem ser usados para classificar um caso individual como gerado por IA.
- **Correção.** Nenhuma regra da skill ou do leitor estático fala em autoria. Roxo deixou de ser sinal por si. O que se observa é a distribuição: uma cor em muitos papéis, em qualquer matiz.
- **Como verificar.** Trocar o matiz do exemplo e conferir que o achado permanece (há teste para isso).
- **Apoio.** Evidência empírica observacional. <https://almanac.httparchive.org/en/2025/generative-ai> (publicado em 15 jan. 2026) e <https://almanac.httparchive.org/en/2025/fonts>.

### Cor por papel

- **Mecanismo.** Sistemas de design separam os papéis: marca, seleção, link e foco têm tratamentos próprios, e uma cor não deve significar coisas diferentes na mesma interface. Estados acompanham ícone e texto, não só cor.
- **Onde a regra antiga falhava.** A 0.1.0 pedia paleta derivada da marca e não tinha passo que dissesse o que a cor de marca não faz.
- **Correção.** Passo de distribuição por função em [direção visual](../skills/product-experience-101/references/direcao.md), com opção contida e opção expressiva.
- **Exceção.** Produto com marca aprovada em áreas grandes: manter, com papéis declarados.
- **O que não existe.** Nenhuma fonte consultada dá uma proporção de neutro e destaque. A skill não inventa uma.
- **Apoio.** Diretriz. <https://atlassian.design/foundations/color>, <https://carbondesignsystem.com/elements/color/usage/>, <https://carbondesignsystem.com/components/notification/usage/>, <https://developer.apple.com/tutorials/data/design/human-interface-guidelines/color.json> (lido em parte). Para gráficos: <https://www.datawrapper.de/blog/10-ways-to-use-fewer-colors-in-your-data-visualizations> (preferência editorial), <https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-colours-in-charts/> e <https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/> (diretriz).

### Faixa lateral

- **Mecanismo.** Borda grossa de um lado só é usada por sistemas de design com função definida, como citação ou texto suplementar, e listada por críticos como enfeite recorrente em cartões.
- **Correção.** Veto quando decora, preservação quando informa com outro sinal além da cor. O leitor estático procura o mecanismo em várias técnicas e classifica a ocorrência como funcional provável, decorativa provável ou indeterminada.
- **Apoio.** Diretriz: <https://design-system.service.gov.uk/components/inset-text/>. Preferência editorial: <https://impeccable.style/slop/>, usada como material de análise, sem copiar listas.

### Tipografia

- **Mecanismo.** Em estudo de leitura com pessoas, não houve fonte melhor para todos e a fonte preferida não previu a mais rápida. Recursos numéricos de uma fonte, como algarismos tabulares e zero cortado, vêm desligados por padrão.
- **Onde a regra antiga falhava.** Uma declaração isolada de fonte gerava achado sem dizer se a composição funcionava.
- **Correção.** A fonte comum virou lembrete. A prova pede fonte efetivamente carregada, fallback e recursos numéricos, e a inspeção renderizada compara a fonte declarada com a usada.
- **Apoio.** Evidência empírica com pessoas: <https://jeffhuang.com/papers/Readability_TOCHI22.pdf>. Documentação do autor da fonte: <https://rsms.me/inter/> (lido em parte).

### Comparar alternativas e usar exemplos

- **Mecanismo.** Em um experimento com 33 pessoas iniciantes criando anúncios, prototipar alternativas em paralelo antes de receber crítica deu resultados melhores que iterar uma só. Ver exemplos cedo e de novo melhorou o resultado e também aumentou a semelhança com eles. Interfaces mais bonitas são percebidas como mais usáveis mesmo quando não são.
- **Correção.** Explorar alternativas quando há incerteza criativa real, referências anotadas como operações, e teste de tarefa separado da impressão visual. A primeira versão desta regra fixava o número de caminhos e de protótipos. Ela foi retirada na segunda rodada: o estudo compara duas condições com pessoas iniciantes e não sustenta um número universal, e a regra fixa virava rito em pedidos com direção já clara.
- **Limite.** Todos são estudos com pessoas. Valer para agentes é hipótese e está marcado assim no guia.
- **Apoio.** Evidência empírica: <https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-submitted.pdf>, <https://www.cs.cmu.edu/~spdow/files/RepeatedExamplesCogSci2012.pdf>, <https://www.ise.bgu.ac.il/faculty/noam/research/aesthetics.html> (página do autor, não o artigo).

### Descoberta de telas

- **Mecanismo.** Em frameworks com rotas por pasta, a listagem de rotas, o manifesto de build e os tipos gerados derivam da mesma árvore de arquivos. Nenhum deles vê diálogos e abas abertos por estado, rotas protegidas decididas em execução, redirecionamentos e telas nativas registradas em código.
- **Onde a regra antiga falhava.** O inventário era declarado por quem fazia o trabalho e conferido contra si mesmo.
- **Correção.** Duas famílias de fonte no modo integral, com código, build e tipos contando como uma só. Coletor com convenções reconhecidas e entrada manual portátil. Limites descritos no arquivo gerado.
- **Apoio.** Documentação oficial, lida em 14 dez. 2026: convenções de arquivos e rotas do Next.js (<https://nextjs.org/docs/app/getting-started/project-structure>, páginas de `page`, `route`, grupos, rotas dinâmicas, paralelas e interceptadas), React Router (<https://reactrouter.com/start/framework/routing>, <https://reactrouter.com/how-to/file-route-conventions>), SvelteKit (<https://svelte.dev/docs/kit/routing>, <https://svelte.dev/docs/kit/advanced-routing>), Expo Router (<https://docs.expo.dev/router/basics/notation/>, <https://docs.expo.dev/router/reference/sitemap/>), React Navigation (<https://reactnavigation.org/docs/static-configuration>, <https://reactnavigation.org/docs/modal>), go_router e Flutter (<https://pub.dev/documentation/go_router/latest/topics/Configuration-topic.html>, <https://docs.flutter.dev/ui/navigation>), Android Navigation (<https://developer.android.com/guide/navigation/design>, <https://developer.android.com/guide/navigation/navigation-3/basics>), Storybook (<https://storybook.js.org/docs/api/main-config/main-config-stories>) e árvore de acessibilidade (<https://playwright.dev/docs/aria-snapshots>). Documentação de frameworks de desktop não foi revisada.

### Acessibilidade verificável

- **Correção.** Os números do guia de verificação vêm da norma: contraste 4,5:1 e 3:1, ampliação a 200%, 320 px de largura, alvo de 24 por 24 px no nível AA (44 px é nível AAA), foco que só reprova no nível AA quando fica totalmente encoberto, alternativa a arrastar.
- **Limite.** A aplicação da norma a software que não é web é nota informativa, não norma.
- **Apoio.** Norma: <https://www.w3.org/TR/WCAG22/>, <https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html>, <https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html>, <https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html>, <https://www.w3.org/TR/wcag2ict-22/>.

### Capturas comparáveis

- **Mecanismo.** Capturas só são comparáveis no mesmo ambiente: sistema, navegador, fontes e configuração mudam os pixels. Ferramentas de teste fixam relógio, fuso, idioma, tema e tamanho, e repetem a captura até duas consecutivas coincidirem.
- **Correção.** A inspeção opcional fixa essas condições, tira duas capturas e informa se coincidiram. A conferência compara pixels e não bytes.
- **Apoio.** Documentação: <https://playwright.dev/docs/test-snapshots>, <https://playwright.dev/docs/clock>, <https://playwright.dev/docs/emulation>, <https://developer.chrome.com/docs/chromium/headless>, <https://nodejs.org/api/globals.html>.

### Formato da skill e avaliação

- **Correção.** Entrada curta com campos opcionais do formato, referências a um nível de distância, descrição com gatilhos em dois idiomas. Avaliação com casos equilibrados, várias tentativas, sessões isoladas, julgamento do resultado e não do caminho, e versão anterior como referência.
- **Apoio.** Especificação e guias: <https://agentskills.io/specification>, <https://agentskills.io/skill-creation/best-practices>, <https://agentskills.io/skill-creation/optimizing-descriptions>, <https://agentskills.io/skill-creation/evaluating-skills>, <https://agentskills.io/skill-creation/using-scripts>. Artigo de engenharia: <https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents>.

## Segunda rodada: o que não veio de pesquisa

Nenhuma fonte nova foi consultada na segunda rodada. Três partes dela são decisões de projeto, e não achados:

- **Limiares geométricos** do `navegador.py` (fração de largura usada, preenchimento de caixas, altura de barras, largura de controles). São heurísticas ajustadas em páginas sintéticas para apontar onde olhar. Podem errar para os dois lados em produtos reais.
- **Recomendações de CSS** do guia de adaptação (grade fluida, container queries, unidades dinâmicas de viewport, consultas de capacidade de ponteiro). São recursos correntes da plataforma web, descritos a partir de conhecimento geral e não reconferidos na documentação nesta rodada. O guia pede confirmar o suporte no alvo do projeto.
- **Tamanhos representativos.** O repertório de larguras e alturas é uma seleção prática, sem dado de participação de mercado por trás.

## Não consultado

Estas fontes foram procuradas e não lidas. Nada na skill se apoia nelas.

- Páginas do Material Design 3 sobre papéis de cor e navegação (conteúdo não carregou na leitura).
- Referência do protocolo de depuração do Chrome. A ferramenta de inspeção foi validada por teste em navegador local, não pela documentação.
- Página de porcentagens do manual de estilo do serviço de estatística britânico. A distinção entre pontos percentuais e variação relativa no guia de dados é aritmética e não depende dela.
- Jansson e Smith (1991) sobre fixação em design, o artigo completo de Tractinsky e colaboradores (2000) e o artigo de pré-publicação relacionado ao resumo da Microsoft Research.
- Partes finais de páginas longas, onde indicado como lido em parte.

Algumas páginas de documentação trazem texto dirigido a agentes de IA. Esse texto foi tratado como conteúdo da página, sem efeito sobre o trabalho.
