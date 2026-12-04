# Contexto do projeto Monitor ANEEL

## Objetivo geral

O Monitor ANEEL será um monitor regulatório da Agência Nacional de Energia
Elétrica (ANEEL), com atenção especial à Light e ao setor de distribuição de
energia. Seu valor principal é funcionar como um radar regulatório para
identificar:

- Processos que mencionem a Light;
- temas regulatórios que possam impactar distribuidoras de energia;
- Consultas Públicas (CP);
- Audiências Públicas (AP);
- Tomadas de Subsídios (TS);
- outros temas regulatórios relevantes.

A visão final é reunir processos e documentos disponíveis, armazená-los
localmente, extrair seu conteúdo, analisá-los com IA por meio do Databricks e
gerar um relatório executivo. O relatório continua sendo o produto final; a
coleta, o armazenamento e a análise são etapas para produzir esse resultado,
enquanto o valor principal do sistema é atuar como radar regulatório.

## Problema que o aplicativo resolve

Encontrar, reunir e acompanhar documentos regulatórios relevantes pode exigir
consultas repetidas a fontes diferentes e leitura de muitos documentos. O
aplicativo pretende organizar esse fluxo e destacar, em um relatório verificável,
os assuntos prioritários para o usuário.

## Público e finalidade

O público previsto são pessoas que acompanham processos regulatórios da ANEEL,
com atenção especial aos impactos para a Light e para o setor de distribuição de
energia. O relatório deve apoiar a leitura e o acompanhamento dos processos; não
substitui os documentos oficiais nem a avaliação profissional de seus impactos.

## Escopo funcional previsto

1. Receber um período de pesquisa.
2. Obter ou importar processos e documentos disponíveis por uma fonte e um
   método de acesso apropriados.
3. Guardar metadados e documentos localmente.
4. Extrair o texto dos formatos de documento definidos para o projeto e registrar
   falhas de leitura.
5. Encaminhar conteúdo selecionado ao serviço de IA Databricks, com configuração
   segura e sem chamadas reais até autorização do usuário.
6. Identificar relevância, temas, prazos, decisões e pontos de atenção.
7. Gerar um relatório executivo com referências aos processos e documentos de
   origem.
8. Oferecer uma interface desktop simples para iniciar o fluxo e acompanhar
   progresso e erros.

Esses itens descrevem o produto pretendido. Atualmente há importação manual por
CSV e parsing offline de HTML; o módulo de captura assistida existe, mas sua
execução completa na versão atual ainda não foi revalidada. Armazenamento,
download de documentos, análise e relatório ainda não estão implementados.

## Prioridades de análise

Um processo pode se enquadrar em mais de uma prioridade. O relatório deverá
mostrar a classificação e as evidências encontradas, sem tratar a classificação
da IA como decisão definitiva.

### Prioridade 1 — Impactos para a Light

- Menções a Light e à Light Serviços de Eletricidade;
- concessões e distribuição de energia;
- assuntos regulatórios diretamente relacionados à empresa.

### Prioridade 2 — Impactos para o setor de distribuição

- Regulação, tarifas e fiscalização;
- qualidade do fornecimento e mercado de energia;
- geração distribuída e MMGD;
- investimentos, operação e obrigações das distribuidoras.

### Prioridade 3 — Participação pública

- Consultas e audiências públicas;
- tomadas de subsídios e outras aberturas de participação;
- prazos para envio de contribuições.

O relatório executivo deverá apresentar identificação e resumo do processo,
principais decisões e argumentos, prazos relevantes, impactos para a Light,
impactos para o setor, pontos de atenção e classificação de prioridade.

## Tecnologias utilizadas e previstas

### Utilizadas no protótipo

- Python;
- biblioteca padrão `csv`, `dataclasses`, `datetime`, `pathlib` e `urllib.parse`;
- BeautifulSoup4 para parsing de HTML;
- Selenium para integração de navegador;
- `unittest` para os testes existentes.

O navegador atual usa `webdriver.Chrome()` padrão; o Selenium Manager gerencia
automaticamente o driver quando necessário. Não há alteração de sinais do
navegador nem resolução automática de CAPTCHA.

### Consideradas para etapas futuras, ainda não implementadas

- SQLite, usando o suporte padrão `sqlite3` do Python, para persistência local;
- integração com Databricks, após definir configuração segura, formato de entrada
  e formato de resposta;
- uma interface desktop compatível com Windows. Tkinter foi utilizado em
  versões anteriores; CustomTkinter e PySide6 foram avaliados. PySide6 é a
  principal candidata atual, mas nenhuma decisão definitiva foi tomada.

## Restrições do projeto

- Desenvolver gradualmente, uma etapa por vez, com revisão e aprovação do usuário
  antes de avançar.
- Preferir uma solução simples e compatível com Windows.
- Priorizar APIs e fontes oficiais. A coleta deve usar apenas métodos de acesso
  apropriados e expressamente autorizados.
- Não contornar Cloudflare, Kaptcha/CAPTCHA ou outras proteções de acesso; não
  mascarar automação nem copiar ou reutilizar cookies de sessão para esse fim.
- Se não houver uma fonte automatizada autorizada, propor uma alternativa de
  importação de arquivos e metadados fornecidos pelo usuário.
- Não enviar conteúdo ao Databricks sem autorização explícita para chamadas
  reais.
- Não gravar credenciais, tokens ou senhas no código, nem registrar informações
  sensíveis em logs.
- Relatórios de IA devem permitir conferir as conclusões nos documentos de
  origem e não devem apresentar inferências como fatos sem suporte.

## Estado atual do desenvolvimento

### Implementado

- Estrutura inicial Python com o pacote `aneel_monitor`;
- importação manual de um CSV por `read_manifest`;
- parser independente de Selenium para páginas de resultados e detalhes do SEI;
- módulo `sei_browser.py` para abrir a Pesquisa Pública, aguardar a ação do
  usuário, capturar o HTML renderizado, salvar o arquivo de resultados e chamar
  o parser;
- `ProcessDetailCollector` para abrir, no mesmo navegador, até os cinco
  primeiros processos, salvar o HTML e chamar o parser de detalhes existente;
- `ProcessoRepository` para persistir HTMLs em `data/processos/` e JSONs
  estruturados em `data/json/`;
- representação dos registros como `CollectionItem`;
- validação de colunas e campos obrigatórios, datas ISO e URLs HTTP/HTTPS;
- resolução de caminhos relativos ao CSV e verificação de que os documentos
  locais existem;
- quatro testes automatizados para importação válida, data inválida, documento
  ausente e URL não HTTP(S);
- CSV e documento de exemplo fictícios.

### Validações concluídas e limites da evidência

- Os testes automatizados do parser passaram usando fixtures HTML locais.
- Em uma execução de parsing sobre o fragmento renderizado real fornecido pelo
  usuário, foram extraídos 50 processos e suas URLs.
- O parser de detalhes foi validado com uma fixture baseada na página de detalhe
  fornecida: foram extraídos os campos disponíveis, protocolos e andamentos.
- O salvamento do HTML e o encadeamento com o parser têm testes com navegador
  simulado; isso não comprova, por si só, uma execução real bem-sucedida da
  versão atual do navegador.
- A coleta dos detalhes foi validada com testes usando navegador simulado e
  fixture local: limita o lote aos cinco primeiros, usa as URLs recebidas,
  salva HTML/JSON e valida os campos estruturados. A navegação real dos detalhes
  ainda não foi executada nesta etapa.
- O usuário relatou que executou a Pesquisa Pública, gerou
  `data/resultados_renderizados.html` e conseguiu abrir URLs individuais dos
  processos fora da aba original e em janela anônima. Esses relatos não foram
  reproduzidos nesta atualização e não constituem autorização para automatizar
  acessos ou contornar controles do portal.
- Uma execução anterior com uma implementação de navegador já substituída
  falhou durante a consulta HTTPS da dependência de driver, por erro de
  validação de certificado. Isso é histórico, não uma validação do navegador
  atual.
- A interação com o CAPTCHA permanece manual; não existe resolução automática.

O código atual está em `src/aneel_monitor/collection.py`; os testes estão em
`tests/test_collection.py`; o exemplo de manifesto está em
`examples/processos.csv`. O [README.md](README.md) contém os comandos atuais de
demonstração e teste.

### Ainda não implementado

- download de processos e documentos;
- banco de dados SQLite;
- extração de texto dos documentos;
- integração com Databricks;
- classificação por IA;
- geração do relatório executivo;
- interface desktop;
- executável final.

Uma tentativa anterior de acesso automatizado à Pesquisa Pública do SEI retornou
HTTP 403. O portal também utiliza Kaptcha. A pesquisa, quando realizada, é uma
ação manual do usuário. Nenhum mecanismo de resolução automática ou contorno de
proteções faz parte do escopo autorizado do projeto.

## Decisões já tomadas

- O produto final será um aplicativo desktop Python para Windows.
- O objetivo central é monitorar assuntos regulatórios da ANEEL relevantes para
  a Light e para o setor, incluindo CP, AP e TS; o relatório executivo é o
  resultado final.
- O período de pesquisa será informado pelo usuário.
- O resultado central será um relatório executivo com prioridades para a Light,
  o setor de distribuição e a participação pública.
- A coleta deve permanecer desacoplada das etapas de análise para permitir
  diferentes fontes de entrada no futuro.
- A coleta existente inclui importação manual por CSV, parsers independentes
  para HTML de resultados e detalhes, e um módulo de navegador cuja execução
  completa deve ser revalidada.
- O CAPTCHA deve ser resolvido pelo usuário; não automatizar nem contornar
  proteções.
- SQLite, Databricks, extração, relatório, interface e executável permanecem como
  trabalho futuro e não devem ser tratados como funcionalidades existentes.

## Funcionalidades futuras

### Fase 3 implementada — coleta de detalhes dos processos

O fluxo implementado:

1. Obter as URLs dos processos a partir dos resultados já capturados.
2. Abrir até os cinco primeiros processos no mesmo navegador usado na pesquisa.
3. Salvar o HTML individual do processo.
4. Processar o HTML com o parser de detalhes existente.
5. Produzir JSON estruturado.

Os testes locais usam navegador simulado e não confirmam o acesso ao vivo. O
CAPTCHA continua sendo uma ação manual e nenhuma proteção é contornada. SQLite,
download de PDFs, OCR, IA, Databricks, relatórios e interface gráfica não fazem
parte desta fase.

### Outras funcionalidades futuras

1. Avaliar melhorias do coletor assistido, como pesquisa por período e
   paginação, antes de implementá-las.
2. Desenhar o modelo SQLite e persistir processos e documentos.
3. Extrair texto dos formatos aprovados e registrar falhas.
4. Definir e testar a integração Databricks; chamadas reais somente com
   autorização.
5. Classificar relevância e gerar o relatório com referências às fontes.
6. Criar uma interface desktop mínima com progresso e erros.
7. Integrar e testar o fluxo com dados controlados.

Este documento e os demais documentos de contexto devem ser revisados pelo
usuário antes de iniciar outra etapa de implementação.
