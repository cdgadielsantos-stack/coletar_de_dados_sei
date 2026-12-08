# Monitor de processos públicos da ANEEL

Projeto em desenvolvimento, organizado em etapas.

## Objetivo

O Monitor ANEEL pretende funcionar como um radar regulatório para identificar
processos que mencionem a Light, temas que possam impactar distribuidoras,
Consultas Públicas (CP), Audiências Públicas (AP), Tomadas de Subsídios (TS) e
outros assuntos regulatórios relevantes. O relatório executivo é o resultado
final planejado; o valor principal é monitorar esses sinais regulatórios.

## Etapa 1: importação manual

Como a fonte de Dados Abertos consultada não oferece a lista completa de processos
e documentos necessária ao escopo, esta demonstração lê um CSV preparado pelo
usuário e verifica os arquivos já baixados manualmente. Ela não acessa o SEI nem
faz requisições à internet.

O CSV deve ter uma linha por documento, com estas colunas:

| Coluna | Significado |
| --- | --- |
| `numero_processo` | Identificador do processo |
| `titulo_processo` | Título ou assunto do processo |
| `data_processo` | Data de referência em `AAAA-MM-DD` |
| `titulo_documento` | Nome ou descrição do documento |
| `caminho_documento` | Caminho local, relativo ao CSV ou absoluto |
| `url_origem` | Endereço HTTP ou HTTPS da página de origem |

O exemplo em `examples/processos.csv` e o arquivo relacionado são fictícios.

No PowerShell, na pasta do projeto, execute a demonstração:

```powershell
$env:PYTHONPATH = "src"
py -3 -c "from aneel_monitor.collection import read_manifest; print(read_manifest('examples/processos.csv'))"
```

Para executar os testes:

```powershell
$env:PYTHONPATH = "src"
py -3 -m unittest discover -s tests -v
```

Nesta etapa, os arquivos são apenas localizados e associados aos metadados. A
extração de texto e o suporte a formatos específicos serão tratados depois.

## Parsing offline de páginas do SEI

O módulo `aneel_monitor.sei_html_parser` analisa HTML já salvo localmente. Ele
não abre o navegador nem interage com CAPTCHA.
`parse_search_results` extrai os processos presentes na tabela renderizada; para
transformar links relativos em absolutos, informe a URL-base da página. Se o
HTML tiver somente a página inicial e a tabela vazia, o resultado será uma lista
vazia.

`parse_process_detail` extrai os dados do cabeçalho, protocolos e andamentos de
uma página de detalhe. Campos ausentes na fonte permanecem sem valor. Os modelos
`Processo`, `Protocolo` e `Andamento` estão em `aneel_monitor.models`.

Para executar também os testes do parser:

```powershell
$env:PYTHONPATH = "src"
py -3 -m unittest discover -s tests -v
```

O parsing usa BeautifulSoup4. A navegação automatizada não faz parte do parsing
offline descrito acima.

## Componentes atuais

- **SeiBrowser** (`aneel_monitor.sei_browser`): fluxo assistido para abrir a
  Pesquisa Pública, aguardar a ação do usuário, capturar o HTML e acionar o
  parser de resultados. A execução completa da implementação atual ainda
  precisa ser revalidada.
- **Models** (`aneel_monitor.models`): dataclasses `Processo`, `Protocolo` e
  `Andamento`.
- **Parsers** (`aneel_monitor.sei_html_parser`): `parse_search_results` e
  `parse_process_detail` recebem HTML e extraem dados sem iniciar navegação.
- **Collection** (`aneel_monitor.collection`): importação e validação de
  manifesto CSV; não baixa documentos.
- **ProcessDetailCollector** (`aneel_monitor.processo_detail_collector`):
  abre as URLs dos processos, captura o HTML e o entrega ao parser de detalhes.
- **ProcessoRepository** (`aneel_monitor.processo_repositorio`): salva os
  HTMLs em `data/processos/` e gera JSON em `data/json/`.
- **Database** (`aneel_monitor.database`): cria `data/processos.db`, persiste
  processos conhecidos e registra execuções em SQLite.

## Validações e observações registradas

Nesta revisão, o parser foi executado localmente sobre
`data/resultados_renderizados.html`: identificou 50 processos e URLs para todos
eles. A pesquisa no portal, a captura e o salvamento do HTML foram relatados
como bem-sucedidos pelo usuário. O parser de detalhes foi validado por testes
com fixture local e, anteriormente, com o HTML de detalhe fornecido.

O usuário relatou que as URLs são reutilizáveis e abriram em abas
independentes; também relatou abertura em janela anônima. Esses relatos são
registrados como observações, não como procedimento de acesso ou autorização
para automatizar ou contornar CAPTCHA e outras proteções. A resolução do CAPTCHA
permanece manual.

O código atual de `SeiBrowser` importa `undetected_chromedriver`; a presença da
dependência não comprova funcionamento ou autorização para acesso ao portal.
Versões anteriores usaram Selenium padrão com Selenium Manager.

## Estado das fases

Fase 3 concluída: coleta de detalhes.

Objetivo: transformar as URLs em dados estruturados.

```text
Pesquisa -> lista de processos -> URLs -> HTML de cada processo
         -> parser de detalhes -> JSON estruturado
```

O escopo inicial processa os cinco primeiros processos: os HTMLs são salvos em
`data/processos/` e um JSON estruturado é gerado por processo em `data/json/`.
A coleta real dos detalhes foi concluída com cinco processos.

A Fase 4 iniciou a persistência básica: o banco `data/processos.db` contém as
tabelas `processos` e `execucoes`, os processos conhecidos e o histórico básico
de execuções. A base atual possui cinco processos e execuções registradas.

## Próxima fase: Fase 5 — classificação regulatória

A próxima etapa utilizará inicialmente regras e palavras-chave para classificar
processos como LIGHT, DISTRIBUIÇÃO, CONSULTA PÚBLICA, AUDIÊNCIA PÚBLICA,
TOMADA DE SUBSÍDIOS, TARIFAS, FISCALIZAÇÃO ou OUTROS.

Ainda não existem download de PDFs, OCR, IA, classificação regulatória,
relatórios ou interface gráfica final.

As tecnologias presentes incluem Python, BeautifulSoup4, Selenium,
`undetected_chromedriver` no módulo atual e `unittest`. Para a futura interface,
Tkinter, CustomTkinter e PySide6 foram avaliados; PySide6 continua sendo a
principal candidata, sem decisão definitiva.
