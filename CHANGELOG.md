# Histórico de versões

## Não lançada (candidata a 0.2.1)

Mudanças locais ainda sem tag nem publicação.

- Texturas opcionais na direção de arte. A autocrítica compara a mesma tela com e sem a textura e verifica contraste, leitura de dados, repetição e desempenho. Continua o veto a grades, pontilhados genéricos e tramas tecnológicas decorativas.
- Ícones, pictogramas, pequenas ilustrações e emojis passam por revisão de sentido, acabamento, adequação ao público e acessibilidade. A escolha pode ser um símbolo conhecido, um desenho autoral ou apenas texto.
- `sinais.py` distingue técnicas de textura de indícios de grades decorativas e aponta símbolos recorrentes em rótulos distintos para revisão contextual.

## 0.2.0

### Comportamento

- Pedido que cobre o produto inteiro passa a ter um modo integral: descobrir telas pelo código e por uma fonte independente, dar destino a cada descoberta, decidir cada superfície e só então declarar concluído. Auditoria, prévia e implementação têm critérios próprios.
- Manter uma tela exige justificativa específica e a alternativa concreta considerada, uma frase cada.
- Execução direta: processo proporcional ao pedido, decisões locais e reversíveis sem pedido de aprovação, sem documentos intermediários. O núcleo ficou mais curto e indica quando abrir e quando dispensar cada guia.
- Novo guia de adaptação entre aparelhos e uso do espaço, e guia próprio para celular e tablet: cada categoria recebe composição própria, espaço vazio sem função se resolve recompondo, e ter media queries não basta para chamar de responsivo.
- Novo guia de autocrítica: julgar o resultado renderizado e em uso, provocar estados, laço de corrigir a causa e olhar de novo, qualidade percebida e vigilância contra o estilo de casa.
- Direção visual reorganizada em veto editorial, indício contextual e defeito funcional. Novo passo de distribuição da cor por papel, faixas de borda como veto com exceções funcionais, prova tipográfica com fonte efetivamente carregada, defeitos discretos e aparência de demonstração.
- Novo guia de criação: a oportunidade própria do produto, exploração na medida da incerteza sem número fixo de alternativas, e os clichês de quem foge do clichê.
- Guia de contextos com frequência, experiência, volume, risco, privacidade e ambiente. Guia de dados com a escolha entre texto, tabela e gráfico, denominador e pontos percentuais.
- Verificação separa leitura estática, inspeção renderizada e julgamento, com rota manual equivalente e evidência que vence quando um arquivo compartilhado muda.

### Ferramentas

- `sinais.py` reconhece faixas de borda em várias técnicas, a mesma cor em muitos papéis por variável ou apelido e classes utilitárias. Aponta também `100vh` sem alternativa dinâmica e largura fixa em pixels. Saída compacta por causa e por arquivo, com `--detalhe` e `--json`. O uso anterior continua válido.
- `cobertura.py` ganha `--completo`, `--descobertas`, `--base`, `--modo` e `--json`, junta os pares pelo mesmo motivo e diz em que par retomar. O uso anterior continua válido.
- Capturas passam a ser comparadas pelos pixels. Antes e depois que diferem só em metadados deixam de ser aceitos como alteração, também no uso simples.
- Novos `descobrir.py`, `navegador.py` (opcional, usa navegador já instalado) e `imagens.py`. O rascunho do inventário já sai com entrada, estado, dispositivos e evidências pendentes.
- `navegador.py` mede a geometria em vários tamanhos (`--tamanhos`), procura quebras em larguras intermediárias (`--varrer`) e observa estados depois de cliques e preenchimentos (`--roteiro`). Captura só quando há achado.
- Exemplo integral de ponta a ponta.

### Projeto

- Testes de regressão para os casos reproduzidos na 0.1.0, roteiro de avaliação entre versões em `evals/` e registro da pesquisa em `docs/pesquisa.md`.
- Avaliações com agentes ainda não executadas.

## 0.1.0

Primeira edição pública do Product Experience 101.

- Auditoria, prototipação e implementação de experiências web, mobile e desktop.
- Guia de contextos, revisão visual, critérios de visualização de dados e verificação de cobertura.
- Exemplos sintéticos de navegação e métricas com dados ausentes e mudanças de definição.
- Dois utilitários opcionais em Python, testes automatizados e cenários para avaliar o comportamento do agente.
- Guia de instalação em português e inglês. Licença MIT.
