# Verificar o trabalho de ponta a ponta

## Inventário reprodutível

1. Comparar o registro de rotas com menus, links diretos, atalhos, componentes condicionais, papéis, planos e fluxos observados em uma sessão de teste. Verificar abas, modais, gavetas, assistentes, impressão e saídas de erro. Incluir estados que mudam o que alguém pode fazer ou entender. Agrupar repetições idênticas e listar onde aparecem. Não contar cada identificador dinâmico como tela nova.
2. Copiar o formato de assets/inventario.json para a pasta local de trabalho do projeto. Substituir o exemplo pelas superfícies descobertas. Registrar como ponto de partida cada combinação significativa de entrada, tarefa, perfil e estado. Usar identificadores estáveis e atribuir os dispositivos aplicáveis. Justificar exceções de dispositivo. Usar `celular`, `tablet`, `desktop` e `impressao` quando aplicáveis. Para outros formatos, usar um identificador descritivo estável como tv ou relogio.
3. Preservar a primeira versão e registrar inclusões, fusões e transferências de função. Reconciliar os totais com a navegação real ao fim de cada etapa. Não excluir uma linha porque foi incorporada a outra tela ou porque falta acesso. Adicionar superfícies inéditas com nova igual a true. Se o escopo for parcial, calcular a fração do recorte e nomeá-lo.
4. Manter evidências locais sintéticas por ID e dispositivo, seguindo assets/evidencias.json. Não incluir nomes reais, URLs com tokens, credenciais, contatos ou dados pessoais nos registros. Guardar capturas PNG sob a pasta das evidências com caminhos relativos, sem subir arquivos sensíveis ao controle de versão. Para impressão, incluir captura da página renderizada e conferir também o PDF.
5. Nas alternativas, separar evidências de cada direção. Nunca usar uma captura de proposta como resultado implementado. Manter os mesmos dados, contexto, tamanho de viewport e posição de rolagem nas imagens antes/depois, com justificativa para mudanças de percurso. Para fluxo novo, registrar a origem da necessidade.

## Formato de evidências

- Usar status pendente ou bloqueada com motivo concreto. Em previa registrar a demonstração. Em verificada registrar a experiência integrada e testada. Usar apenas um registro vigente por par em cada conjunto.
- Em previa e verificada indicar decisao, destino, antes, depois, mudanca, teste e revisao. Explicar na mudança o que ficou diferente para quem usa. Anotar o cenário, a ação, o resultado observado e quais controles de acessibilidade foram testados. Documentar a crítica visual, os ajustes e riscos restantes. Não marcar como verificada se ainda houver um defeito impeditivo.
- Decisões válidas são redesenhada, integrada, mantida e nova. Em integrada, registrar a nova localização. Em mantida, informar justificativa específica e evidências, sem contar como tela redesenhada. Apenas nova dispensa captura anterior. Se a mesma captura final ilustrar duas funções legítimas, registrar reuso na ocorrência seguinte e verificar manualmente ambas. Nunca copiar evidência de um dispositivo para outro.
- Executar com Python 3.10 ou superior a partir da pasta da skill, ajustando caminhos. No Windows usar py -3 se for o comando disponível. Os utilitários são opcionais se o ambiente não suportar Python. Reproduzir a verificação manualmente nesse caso, registrando as limitações.

~~~text
python scripts/sinais.py CAMINHO_DAS_FONTES_DE_INTERFACE
python scripts/cobertura.py CAMINHO_DO_INVENTARIO_JSON CAMINHO_DAS_EVIDENCIAS_JSON
~~~

O primeiro script lê fontes locais selecionadas de até 2 MiB. Examinar as linhas retornadas no contexto do componente e os estilos efetivos no ambiente renderizado. Ele não analisa imagens nem toda combinação de estilos. Pode encontrar uma grade útil ou uma fonte justificada. O segundo cruza pares e verifica arquivos PNG, campos, duplicatas e evidências ausentes. Retorna 0 para registros estruturalmente completos, 1 para trabalho parcial e 2 para erro. Uma prévia parcial é esperada na etapa de propostas. O código 0 não certifica inventário exaustivo, funcionamento nem qualidade.

## Testes para a experiência

- Selecionar larguras reais do produto. Para interfaces web, um ponto de partida em CSS px — 360, 390, 768, 1024, 1366 e 1920. Conferir também entre breakpoints, tablet girado, altura útil com teclado móvel e zoom de 200%. Não prometer teste em dispositivo físico se houve emulação.
- Testar ordem do foco, atalho de retorno, Escape, teclado, toque, contraste, movimento reduzido, leitura sem hover, tema disponível, rolagem, caminhos de navegação e impressão. Verificar se cabeçalhos ou botões fixos encobrem o último campo e se voltar preserva contexto. Não remover o foco visível.
- Forçar vazio, carregamento, erro recuperável, perda de rede, dado longo, ação dupla, permissão limitada e volume extremo quando pertinentes. Conferir operações originais, inclusive as raras. Rodar lint, testes e build disponíveis no projeto. Separar falhas preexistentes das introduzidas.
- Comparar as mesmas tarefas antes/depois por ações, idas e voltas, correções, campos redigitados e ambiguidades observáveis. Medir tempo somente com condições comparáveis. Cliques automatizados não medem satisfação. Em teste com pessoas, registrar onde procuraram, onde hesitaram e o que entenderam, sem antecipar a resposta.
- Entregar um quadro por fluxo com total previsto, redesenhado, integrado, mantido, novo, em prévia e bloqueado, sem somar eixos diferentes. Distinguir sempre superfícies de combinações com dispositivo. Identificar telas não acessadas e motivos, mesmo que o sistema esteja compilando.
