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

## Registro de revisão

Para cada cenário, anotar a versão e o modelo, o pedido literal, o comportamento observado, a evidência, o que melhorou, o que piorou e o que permanece incerto. Quando possível, ocultar qual é a versão candidata durante a comparação. Repetir resultados ambíguos antes de alterar regras permanentes.

Exemplo de conclusão útil — “A candidata preservou o foco após desfazer, mas exigiu inventário global na correção pontual. Ajustar a regra de escopo e repetir os dois cenários.”
