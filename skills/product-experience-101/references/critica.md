# Autocrítica do resultado

Julgar o que foi renderizado e o que acontece em uso, e não o código nem a intenção. As perguntas abaixo são instrumentos de olhar. Não responder por escrito a cada uma: usar as que o caso pede e agir sobre o que encontrar.

## Laço de refinamento

1. Abrir o resultado e operar a tarefa. Notar o que incomoda antes de procurar a regra que explica.
2. Achar a **causa**, que raramente é o elemento onde o problema aparece: hierarquia, composição, componente compartilhado, dado.
3. Corrigir na origem e olhar de novo.
4. Conferir os outros contextos que dependem da mesma causa: outros tamanhos, outros usos do componente, tema.
5. Continuar enquanto houver melhoria material. Parar quando as mudanças passam a ser troca de gosto, quando voltam a um estado anterior ou quando o que resta está fora do escopo.

Não caçar defeito para parecer rigoroso, não mudar por mudar, não atribuir nota. Sem alerta das ferramentas, o trabalho ainda não foi julgado: elas não veem composição.

## Ver

- O olho pousa primeiro no que mais importa para a tarefa? Há um segundo e um terceiro nível claros, ou tudo grita igual?
- Esta tela poderia ser de qualquer produto? O que nela é deste domínio?
- O espaço trabalha, em cada tamanho? Há vazio sem função, área espremida, algo importante fora da primeira vista?
- Alinhamentos, espaçamentos e raios seguem uma lógica ou variam por acidente? Números alinham?
- Ao ocultar a textura na própria tela, o que se perde? Se nada, dispensar. Nos aparelhos, resoluções e temas relevantes, procurar emendas, repetição cansativa e o pior contraste sob texto, dados e foco. Ajustar ou retirar se atrapalhar a leitura, o carregamento ou a fluidez ao rolar.
- Dá para distinguir as ações de relance? Se os ícones forem intercambiáveis, testar só o texto. No menor tamanho, conferir legibilidade, proporção, escala, espessura, preenchimento, peso e alinhamento óptico junto à tipografia.
- A cor diz alguma coisa em cada lugar em que aparece? Sem cor a hierarquia se sustenta?
- A densidade serve a quem usa: quem opera todo dia vê o bastante, quem chega agora não se perde?
- O texto diz o fato e a ação com as palavras do produto? Há frase que só enfeita?
- Há elemento que pode sair sem que nada se perca?
- O conjunto parece feito por uma mão só, inclusive em telas secundárias, erro, vazio e impressão?
- Movimento explica uma mudança de estado ou só decora?

## Operar

Fazer a tarefa do começo ao fim e contar o que ela custa.

- Quantas ações e quantas telas? Algum passo existe por causa do sistema e não da pessoa?
- Algo precisa ser digitado duas vezes? Um padrão sensato evitaria a escolha?
- O contexto sobrevive: filtros, seleção, posição, rascunho, ao abrir um detalhe, voltar, errar, recarregar?
- A ação seguinte está onde a atenção já está? Alguma ação frequente está escondida?
- O sistema responde na hora, mesmo quando o trabalho demora? Dá para continuar enquanto espera?
- Errar custa pouco? A mensagem diz o que houve e como sair, sem apagar o que foi feito?
- A consequência de uma ação está clara antes de confirmar e pode ser desfeita depois?
- Quem usa todo dia tem atalho, e quem usa pela primeira vez entende sem ele?
- Teclado, leitor de tela e zoom chegam a tudo? O nome acessível anuncia a ação uma só vez, mesmo em botão só com ícone? Ocultar da leitura apenas o desenho redundante ou decorativo.
- A mesma tarefa se comporta de modo coerente no celular, no tablet e no computador?
- Alguma coisa que funcionava deixou de funcionar?

## Provocar os estados

O estado inicial com dados médios é o que menos falha. Escolher, entre estes, os que a mudança toca:

inicial, intermediário, vazio, carregando, erro, sucesso, falha parcial · formulário preenchido, campo inválido, envio repetido · menu, modal, gaveta, lista suspensa, dica e popover abertos · seleção, filtro, paginação e ordenação aplicados · gráfico com interação · transição e animação · rolagem longa · teclado · troca de tamanho e de orientação · conteúdo extremo (nome longo, zero, milhares, valor negativo, dado ausente) · perfis e permissões diferentes · tema claro e escuro.

Um percurso reproduzível evita refazer cliques a cada correção. Ver o roteiro do `navegador.py` em [verificação](verificacao.md).

## Olhar o conjunto

Em trabalho de várias telas, antes de entregar:

- **Mosaico.** Miniaturas de todas as famílias de telas lado a lado mostram repetição mecânica e áreas menos cuidadas.
- **Passagem inversa.** Começar pelo erro, pela exportação, pelo detalhe e pela configuração.
- **Sem marca e sem cor.** Cobrir o logo e tirar a cor para ver se a hierarquia se sustenta.
- **Promessa contra produto.** Reler o que vai ser relatado e conferir cada ação citada funcionando na tela.

## Qualidade percebida

O que separa uma interface correta de uma bem acabada costuma estar aqui, e raramente é pedido:

- **Continuidade.** Nada se perde ao navegar, errar ou ser interrompido.
- **Rapidez sentida.** Retorno imediato ao toque, estado otimista quando seguro, esqueleto com a forma do conteúdo, nada que salte depois de carregar.
- **Menos esforço.** Padrões inteligentes, preenchimento eficiente, detalhe revelado quando é preciso.
- **Recuperação elegante.** Desfazer no lugar de confirmar, erro explicado junto à causa.
- **Texto no contexto.** Rótulos, vazios e erros com o vocabulário do produto e a próxima ação.
- **Precisão.** Geometria exata, ícones coerentes, ritmo regular, comportamento igual para coisas iguais, transição com sentido.
- **Bordas.** Dado incompleto ou inesperado, exportação e impressão com o mesmo cuidado da tela.

Resolver por conta própria o que estiver dentro do escopo. O que pede regra de negócio, serviço ou infraestrutura novos vira sugestão curta na entrega.

## Contra o estilo de casa

Depois de várias telas, perguntar se o resultado tem a cara do produto ou a cara de quem o fez. Sinais de repetição própria: a mesma estrutura de navegação em produtos diferentes, o mesmo painel reorganizado, a mesma paleta contida, a mesma fonte com serifa nos títulos. Se a tela anterior fosse de outro domínio e continuasse servindo, a direção ainda é genérica. Ver [criação](criacao.md).
