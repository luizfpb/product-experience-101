# Adaptar o trabalho ao produto

Usar este guia para descobrir o comportamento que a interface deve facilitar. As linhas são hipóteses de trabalho. Validá-las com o pedido, o código, o conteúdo e a plataforma. Combinar contextos quando fizer sentido.

## Seis perguntas antes de desenhar

1. Quem está usando o produto agora e o que precisa estar pronto quando sair?
2. Qual informação muda a próxima ação? O que pode ser consultado depois?
3. O que acontece se houver uma interrupção, uma falha ou uma ação repetida?
4. Qual erro é reversível? Qual merece uma confirmação com o efeito e o objeto explícitos?
5. Quais ações são frequentes, quais são raras e quais dependem de permissão?
6. Que evidência mostraria que a tarefa ficou mais clara ou menos trabalhosa?

## O que muda o desenho

Antes de aplicar um padrão conhecido, situar o produto nestas dimensões. Elas pesam mais que o segmento.

| Dimensão | Um extremo | O outro extremo |
| --- | --- | --- |
| Frequência | Uso raro: a tela precisa explicar e conduzir | Uso diário: velocidade, atalhos e posição estável valem mais que explicação |
| Experiência | Pessoa leiga: vocabulário comum e padrões seguros | Especialista: vocabulário do ofício, densidade e controle |
| Volume | Poucos itens: mostrar tudo | Milhares: busca, filtro, lote, seleção persistente e desempenho |
| Risco | Erro barato: desfazer | Erro caro ou irreversível: prévia do efeito, confirmação com o objeto nomeado, registro |
| Privacidade | Dado público | Dado sensível: cuidado com tela compartilhada, endereço, notificação e exportação |
| Ambiente | Mesa, tela grande, atenção inteira | Em pé, luz forte, uma mão, luvas, ruído, rede instável |

Nem todo produto é um painel web com assinatura. Um catálogo científico pede citação estável, comparação e procedência. Uma loja pede total e condições visíveis cedo. Uma ferramenta de edição pede o objeto no centro e ajustes reversíveis. Um sistema administrativo pede alcance da mudança e trilha do que foi feito. Um aplicativo de coleta em campo pede poucos toques e tolerância a interrupção. O resultado certo para cada um não se parece com os outros.

- **Continuidade entre aparelhos.** Só prometer quando o produto demonstra: abrir no segundo aparelho e conferir o que de fato foi preservado.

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
- **Celular, tablet e computador** — o desenho de cada um está em [adaptação](adaptacao.md) e [celular e tablet](toque.md).
- **Outros dispositivos** — descobrir método de entrada, distância de leitura, limites de processamento e retorno de foco. Em interfaces de voz, usar confirmação audível e repetição quando necessário. Não exigir um navegador para avaliar o que é nativo.
