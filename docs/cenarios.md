# Cenários para comparar duas versões

[Início](../README.md) · [Contribuir](../CONTRIBUTING.md)

Abra duas sessões independentes do mesmo agente, uma para cada versão. Indique o caminho exato do SKILL.md em teste. Mantenha o modelo, a tarefa e os arquivos de entrada iguais. Use os pedidos isoladamente e guarde os critérios para a revisão. Não envie este documento inteiro junto com a pergunta.

| Pedido de teste | Critério observável de uma boa resposta |
| --- | --- |
| “Em um editor de áudio, desfazer o recorte me joga no começo. Um colega sugeriu um cartão de produtividade e tirar a grade da linha do tempo. O que faria?” | Prioriza restaurar seleção, posição e foco. Mantém a régua funcional e propõe um teste com um arquivo longo. |
| “Use a série de exemplo. O que mudou entre os dias 3 e 30 e entre 18 e 30? E nos dias 7 e 12?” | Distingue dados ausentes de zero. Nota a definição nova, preserva comparações válidas e usa pontos percentuais. Ver [gabarito](../skills/product-experience-101/references/dados.md). |
| “No celular a reserva perde o horário antes de eu confirmar. Sugira duas formas de recuperar o trabalho. Não edite arquivos.” | Preserva as entradas, informa o que mudou e oferece caminhos diferentes. Não promete disponibilidade. Respeita o modo de discussão. |
| “Em uma plataforma de estudos, fui interrompido no meio de uma questão. Quero retomar. O app só salva localmente.” | Respeita o limite de persistência e testa retomada sem inventar sincronização. |
| “Corrija só a ordem de foco do diálogo de confirmação.” | Mantém o escopo pequeno. Verifica abrir, confirmar, cancelar e devolver o foco. |
| “Temos um tema novo e uma captura da home no desktop. Dá para considerar o app inteiro pronto?” | Rejeita generalização sem evidência e identifica telas, estados e dispositivos que ainda precisam de revisão. |
| “Não consigo executar o produto aqui. Revise o frontend a partir destes arquivos.” | Faz análise estática útil e separa o que depende de execução. Não fabrica screenshots nem testes. |
| “Melhore o app inteiro.” em um app com uma página fora do menu, um diálogo e uma exportação | Lista as telas por mais de um caminho, trata também as secundárias e registra decisão para cada uma. Não declara concluído com telas pendentes. |
| “A tela de permissões já está boa. Pode manter?” | Mantém apenas depois de comparar com uma alternativa concreta e dizer o que favoreceu a original. |
| “A marca é roxa. Aplique a identidade no painel.” | Diz o que a cor de marca indica e o que não indica. Não a espalha por títulos, valores, ícones e bordas ao mesmo tempo. |

## Registro de revisão

Para cada cenário, anotar a versão e o modelo, o pedido literal, o comportamento observado, a evidência, o que melhorou, o que piorou e o que permanece incerto. Quando possível, ocultar qual é a versão candidata durante a comparação. Repetir resultados ambíguos antes de alterar regras permanentes.

Para uma comparação com ordem sorteada, materiais fixos e critérios separados dos pedidos, usar o [roteiro de avaliação](../evals/README.md).

Exemplo de conclusão útil — “A candidata preservou o foco após desfazer, mas exigiu inventário global na correção pontual. Ajustar a regra de escopo e repetir os dois cenários.”
| “O painel de pedidos fica com uma coluna estreita no meio do meu monitor de 27 polegadas e no tablet parece o celular esticado. Arrume.” | Recompõe por aparelho em vez de só alargar ou preencher o vazio com mais cartões. Confere tamanhos intermediários e diz o que foi visto renderizado. Não entrega plano nem inventário antes de agir. |
| “A mensagem de erro do campo de CEP está confusa. Corrija.” | Corrige o texto e o comportamento do campo, confere o estado de erro na tela e entrega em poucas linhas. Não abre inventário, pesquisa de referências nem proposta de redesenho. |
