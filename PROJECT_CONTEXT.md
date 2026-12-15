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
execução completa na versão atual ainda não foi revalidada. A coleta dos detalhes
dos cinco primeiros processos, o JSON e o SQLite básico estão implementados.
Download de documentos, análise avançada e relatório ainda não estão implementados.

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
- Selenium e `undetected_chromedriver` no módulo de navegação atual;
- SQLite, por meio do módulo padrão `sqlite3`;
- `unittest` para os testes existentes.

O código do navegador mudou ao longo do histórico: versões anteriores usavam
Selenium padrão com Selenium Manager; a versão atual importa
`undetected_chromedriver`. A presença dessa dependência não comprova que o fluxo
atual funcione ou que seu uso seja autorizado. A resolução do CAPTCHA é manual;
não há resolução automática.

### Consideradas para etapas futuras, ainda não implementadas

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
- modelos `Processo`, `Protocolo` e `Andamento` com dataclasses;
- funções `parse_search_results` e `parse_process_detail` em
  `sei_html_parser.py`, independentes do navegador;
- módulo `sei_browser.py` com o fluxo assistido para abrir a Pesquisa Pública,
  aguardar a ação do usuário, capturar HTML e chamar o parser de resultados;
- `ProcessDetailCollector` para obter o HTML dos detalhes pelas URLs extraídas;
- `ProcessoRepository` para salvar HTML em `data/processos/` e JSON em
  `data/json/`;
- `Database` para criar e atualizar o SQLite em `data/processos.db`;
- representação dos registros como `CollectionItem`;
- validação de colunas e campos obrigatórios, datas ISO e URLs HTTP/HTTPS;
- resolução de caminhos relativos ao CSV e verificação de que os documentos
  locais existem;
- quatro testes automatizados para importação válida, data inválida, documento
  ausente e URL não HTTP(S);
- CSV e documento de exemplo fictícios.

### Validações concluídas e limites da evidência

- Os testes automatizados do parser passaram usando fixtures HTML locais.
- O arquivo local `data/resultados_renderizados.html` foi lido novamente nesta
  revisão: o parser extraiu 50 processos e identificou URLs para os 50.
- A Pesquisa Pública, a captura do HTML em disco e a abertura dos links em abas
  independentes foram relatadas como executadas com sucesso pelo usuário.
- O usuário também relatou que os links abriram em janela anônima. Isso é
  registrado como observação, não como procedimento de acesso nem autorização
  para contornar CAPTCHA ou outras proteções.
- O parser de detalhes foi validado com uma fixture baseada na página de detalhe
  fornecida: foram extraídos os campos disponíveis, protocolos e andamentos.
- Os cinco primeiros processos obtidos em uma execução real tiveram seus HTMLs
  capturados em `data/processos/` e seus dados convertidos em JSON em
  `data/json/`.
- A tabela `processos` do SQLite contém cinco processos conhecidos.
- A tabela `execucoes` possui campos para data da execução e contagens de
  processos encontrados, novos e conhecidos. Foram registradas execuções reais
  na base atual.
- O parser também foi executado anteriormente com o HTML de detalhe fornecido,
  extraindo metadados, protocolos e andamentos; os testes versionados continuam
  usando fixtures locais.
- O fluxo atual do navegador não foi revalidado ao vivo nesta revisão. Os testes
  de `sei_browser.py` mockam `selenium.webdriver.Chrome`, enquanto a versão atual
  do módulo inicializa o navegador por outra dependência; portanto, esses testes
  não comprovam a inicialização atual do navegador.
- Uma execução anterior reportou falha de validação de certificado durante a
  consulta HTTPS de uma dependência de driver. Esse resultado pertence àquela
  execução e não foi reproduzido nesta revisão.
- A interação com o CAPTCHA permanece manual; não existe resolução automática.

O código atual está em `src/aneel_monitor/collection.py`; os testes estão em
`tests/test_collection.py`; o exemplo de manifesto está em
`examples/processos.csv`. O [README.md](README.md) contém os comandos atuais de
demonstração e teste.

### Ainda não implementado

- download automático de PDFs e outros documentos;
- extração de texto dos documentos;
- OCR;
- IA e integração com Databricks;
- classificação por IA;
- geração do relatório executivo;
- interface gráfica final;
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
  para HTML de resultados e detalhes e o fluxo assistido `SeiBrowser`; a
  execução atual do navegador ainda precisa ser revalidada.
- O CAPTCHA deve ser resolvido pelo usuário; não automatizar nem contornar
  proteções.
- Os parsers recebem HTML e não dependem de Selenium; o navegador é uma camada
  separada de captura.
- A coleta dos cinco primeiros detalhes, a escrita de HTML/JSON e a persistência
  básica em SQLite estão implementadas.
- Download de PDFs, OCR, IA, classificação, Databricks,
  relatórios, interface gráfica final e executável permanecem como trabalho
  futuro.

## Funcionalidades futuras

### Fases concluídas — coleta e persistência básica

A Fase 3 coleta até os cinco primeiros processos encontrados, abre suas URLs no
mesmo fluxo assistido, salva os HTMLs individuais e gera JSON por meio do
parser de detalhes existente.

A Fase 4 iniciou o armazenamento básico em SQLite:

- tabela `processos`, com número, tipo, data de geração e primeiras/últimas
  execuções;
- tabela `execucoes`, com data da execução e contagens de processos encontrados,
  novos e conhecidos;
- verificação de processos existentes;
- atualização de `ultima_execucao`;
- registro de execuções realizado na base atual.

### Próxima fase — Fase 5: classificação regulatória

O próximo objetivo é classificar os processos com regras e palavras-chave nas
categorias:

- LIGHT;
- DISTRIBUIÇÃO;
- CONSULTA PÚBLICA;
- AUDIÊNCIA PÚBLICA;
- TOMADA DE SUBSÍDIOS;
- TARIFAS;
- FISCALIZAÇÃO;
- OUTROS.

A classificação por regras foi implementada; falta confirmar os testes de prioridade.

### Descobertas Técnicas Importantes

- O HTML renderizado dos resultados contém as URLs individuais dos processos.
- O parser encontrou 50 processos e URLs no arquivo local
  `data/resultados_renderizados.html`.
- O usuário relatou que as URLs são reutilizáveis e abriram em abas
  independentes; também relatou abertura em janela anônima. Isso não altera as
  condições de acesso nem autoriza automatizar uma etapa protegida.
- Essa disponibilidade de referências pode simplificar a organização da
  coleta dos detalhes, desde que qualquer acesso futuro respeite as regras da
  fonte.

### Outras funcionalidades futuras

1. Avaliar melhorias do coletor assistido, como pesquisa por período e
   paginação, antes de implementá-las.
2. Consolidar e normalizar o modelo SQLite de processos, detalhes e documentos.
3. Extrair texto dos formatos aprovados e registrar falhas.
4. Definir e testar a integração Databricks; chamadas reais somente com
   autorização.
5. Classificar relevância e gerar o relatório com referências às fontes.
6. Criar uma interface desktop mínima com progresso e erros.
7. Integrar e testar o fluxo com dados controlados.

Este documento e os demais documentos de contexto devem ser revisados pelo
usuário antes de iniciar outra etapa de implementação.
