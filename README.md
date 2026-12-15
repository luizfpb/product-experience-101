# Product Experience 101

[English](README.en.md) · [Como funciona](docs/como-funciona.md) · [Exemplos de uso](docs/prompts.md) · [Contribuir](CONTRIBUTING.md) · [MIT](LICENSE)

**Uma skill para ajudar agentes de programação a revisar e redesenhar aplicativos a partir das tarefas que as pessoas precisam concluir.** Funciona com projetos web, mobile e desktop. O ponto de partida pode ser uma falha específica, uma jornada inteira ou o produto completo.

Imagine que você aplica três filtros, abre um resultado e volta. O aplicativo perde os filtros e te joga no início da lista. A skill orienta o agente a reproduzir o problema, comparar formas de preservar a seleção, implementar a opção autorizada e testar a volta pelo teclado e pelo toque. A mesma lógica serve para um rascunho perdido, uma compra interrompida ou um gráfico que compara períodos incompatíveis.

## Instalação

Na pasta do projeto onde quer usar a skill, com Git e uma versão de Node.js compatível com o [CLI skills](https://github.com/vercel-labs/skills), execute o comando abaixo. Escolha seu agente e o escopo de instalação quando solicitado.

~~~sh
npx skills add luizfpb/product-experience-101 --skill product-experience-101
~~~

Para conferir o conteúdo disponível antes de instalar, use `npx skills add luizfpb/product-experience-101 --list`. Para instalar globalmente, acrescente `-g` ao comando de instalação. Confira se já há uma versão com o mesmo nome antes de aceitar uma substituição.

### Instalação manual

Baixe uma [versão publicada](https://github.com/luizfpb/product-experience-101/releases) ou use **Code → Download ZIP**. Extraia e copie **apenas** a pasta [skills/product-experience-101](skills/product-experience-101) com seu conteúdo para um dos diretórios abaixo, na raiz do projeto de destino. Crie o diretório pai se ele não existir.

| Agente | Caminho final do arquivo de entrada no projeto |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/product-experience-101/SKILL.md` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/product-experience-101/SKILL.md` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/product-experience-101/SKILL.md` |

Codex e Antigravity podem usar a mesma cópia no projeto. A instalação manual dispensa o CLI de distribuição. Se seu agente ainda não reconhecer a skill, peça que ele leia o arquivo de entrada pelo caminho acima e siga as referências locais.

## Primeiro uso

Abra o projeto em seu agente e experimente este pedido.

> Use product-experience-101 em modo auditoria. Siga a tarefa mais comum do aplicativo, incluindo uma interrupção e a recuperação de um erro. Apresente três problemas prioritários com evidências, consequências e formas de testar a correção. Diferencie o observado das hipóteses. Não altere arquivos.

| Pedido | O que o agente deve entregar |
| --- | --- |
| Auditoria | Problemas localizados no fluxo, evidências disponíveis, impacto e plano de verificação |
| Prévia | Demonstração navegável com dados fictícios, alternativas quando pertinentes e indicação do que foi simulado |
| Implementação | Mudanças autorizadas, testes, cobertura, comparativos e limitações |
| Ajuste localizado | Correção delimitada, com verificação das dependências e das regressões prováveis |

## O que a skill examina

- **Arquitetura e navegação.** Descobre entradas, saídas, papéis, menus e ações que podem desaparecer ao reorganizar uma tela.
- **Uso cotidiano.** Verifica formulários, interrupções, salvamento, estados vazios, desfazer e recuperação de falhas.
- **Direção visual.** Confronta composição, tipografia, cor, densidade, movimento e tom de voz com a função da interface. Uma grade útil em um editor continua útil.
- **Visualização de dados.** Confere unidades, períodos, denominadores, escalas, lacunas e mudanças de definição. Ajuda a conectar resumo, detalhe e exportação.
- **Acessibilidade.** Orienta testes de foco, teclado, toque, ampliação, movimento reduzido e alternativas a cor ou movimento.
- **Cobertura.** Registra quais telas e estados foram efetivamente revisados em cada dispositivo, incluindo itens bloqueados.

A [descrição detalhada](docs/como-funciona.md) mostra decisões, exemplos de saída, limites e os dois utilitários opcionais.

## Requisitos e limites

A skill é um conjunto de instruções, referências e exemplos que seu agente lê sob demanda. Não depende de framework de UI. Os dois utilitários locais usam apenas a biblioteca padrão do Python 3.10 ou superior. A execução do app e os testes interativos dependem das ferramentas e permissões do ambiente.

Nenhum verificador determina se uma interface foi feita por IA, se está acessível em todos os cenários ou se será bem recebida por pessoas reais. A qualidade da análise depende da evidência disponível. Use contas de teste e dados fictícios.

## Desenvolvimento

Na raiz deste repositório, rode `python -m unittest discover -s tests -v`. No Windows, também é possível usar `py -3 -m unittest discover -s tests -v`.

Consulte o [histórico](CHANGELOG.md) e os [cenários de avaliação](docs/cenarios.md). Sugestões são especialmente úteis quando incluem a tarefa, o comportamento atual e um exemplo reproduzível.

## Licença

Copyright (c) 2026 [@luizfpb](https://github.com/luizfpb). Distribuído sob a [licença MIT](LICENSE). Mantenha o aviso de autoria e a licença ao redistribuir cópias ou partes substanciais da skill.
