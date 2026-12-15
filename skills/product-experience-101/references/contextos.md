# Adaptar o trabalho ao produto

Usar este guia para descobrir o comportamento que a interface deve facilitar. As linhas são hipóteses de trabalho. Validá-las com o pedido, o código, o conteúdo e a plataforma. Combinar contextos quando fizer sentido.

## Seis perguntas antes de desenhar

1. Quem está usando o produto agora e o que precisa estar pronto quando sair?
2. Qual informação muda a próxima ação? O que pode ser consultado depois?
3. O que acontece se houver uma interrupção, uma falha ou uma ação repetida?
4. Qual erro é reversível? Qual merece uma confirmação com o efeito e o objeto explícitos?
5. Quais ações são frequentes, quais são raras e quais dependem de permissão?
6. Que evidência mostraria que a tarefa ficou mais clara ou menos trabalhosa?

## Famílias de tarefas

| Contexto | Algo a observar | Interação para experimentar | Caso difícil |
| --- | --- | --- | --- |
| Pesquisa e catálogos | Retorno do detalhe para uma lista extensa | Manter consulta, filtros, posição e seleção | Zero resultados ou item removido |
| Compras e reservas | Momento em que total e condições aparecem | Resumo editável sem repetir preenchimento | Disponibilidade mudou durante a confirmação |
| Educação e leitura | Retomada de uma atividade | Marcar a posição e preservar resposta parcial | Interrupção antes da correção |
| Criação e edição | Relação entre seleção, ferramenta e resultado | Ajuste reversível com prévia no próprio objeto | Desfazer após trocar de ferramenta |
| Comunicação | Diferença entre rascunho, envio e entrega | Estado de envio próximo da mensagem | Reconexão após envio incerto |
| Produtividade e colaboração | Propriedade de uma alteração | Mostrar autoria e oferecer resolução de conflito | Edições simultâneas |
| Operações de campo | Uso com uma mão, pressa e conectividade | Fluxo curto com unidade e retorno visíveis | Gravação local aguardando sincronização |
| Finanças e gestão | Origem do valor e efeito de confirmar | Abrir lançamentos mantendo o período | Duplicidade, arredondamento, acesso parcial |
| Administração e permissões | Quem será afetado por uma alteração | Prévia do alcance e revisão de mudanças | Perder acesso próprio ou alterar escopo indevido |
| Mídia e entretenimento | Continuidade entre exploração e consumo | Controles que reaparecem sem pular conteúdo | Perda de conexão ou uso sem som |
| Pesquisa e análise | Comparabilidade e rastreabilidade | Alinhar seleção, dados de origem e exportação | Métrica mudou de definição no período |
| Utilitário de uma tela | Tempo entre abrir e concluir | Campo ativo adequado, resultado copiável e desfazer | Entrada inválida ou conteúdo muito longo |

Em outro domínio, construir uma linha nova baseada em uma situação observada. Em sistemas de alto impacto, manter decisões e regras do domínio fora de mudanças cosméticas. Não inferir novos poderes, consentimento ou estados de persistência.

## Ajustar à plataforma

- **Web** — verificar URL compartilhável quando apropriado, voltar e avançar, recarregamento, teclado e foco. Não incluir informações sensíveis no endereço.
- **Celular** — considerar alcance de uma mão, teclado aberto, áreas seguras, leitor de tela e retorno do segundo plano. Não depender exclusivamente de gestos ocultos.
- **Tablet** — testar rotação, painel dividido e alternância entre toque e teclado. Não servir sempre uma cópia do desktop.
- **Desktop** — considerar redimensionamento, múltiplas janelas, atalhos existentes, arquivos locais e ações em lote. Expor alternativas aos atalhos.
- **Outros dispositivos** — descobrir método de entrada, distância de leitura, limites de processamento e retorno de foco. Em interfaces de voz, usar confirmação audível e repetição quando necessário. Não exigir um navegador para avaliar o que é nativo.

## Exemplo de transformação

Uma pessoa aplica três filtros, abre um item, verifica um detalhe e volta. Os filtros desaparecem. A hipótese é que manter o contexto evita refazer a busca.

- Alternativa A — preservar consulta, posição e foco na navegação entre lista e detalhe. Boa candidata para largura limitada.
- Alternativa B — manter a seleção em lista e abrir um painel de inspeção que também permita seguir ao próximo item. Boa candidata para revisão em sequência.
- Teste — usar o mesmo conjunto fictício, escolher um item no meio da lista, voltar e selecionar o seguinte com teclado ou toque. Observar quais ações precisaram ser repetidas. Repetir após remoção do item e em uma lista vazia.
- Critério — reconhecer o contexto de volta, encontrar o próximo item e poder remover os filtros sem procurar uma saída. Verificar se o caso de uma única consulta também continua simples.

Só relatar economia de ações depois de executar os dois caminhos. Uma hipótese de projeto não é um resultado de pesquisa.
