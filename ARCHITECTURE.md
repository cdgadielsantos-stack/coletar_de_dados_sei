# Arquitetura planejada

> Este documento descreve a arquitetura planejada e separa os componentes
> presentes no código das etapas ainda não implementadas. A captura assistida
> pelo navegador existe, mas sua execução completa na versão atual ainda não foi
> revalidada.

## Princípios

- Separar a obtenção dos dados da interpretação deles.
- Manter uma representação comum de processos e documentos, independentemente da
  fonte de coleta.
- Usar componentes pequenos e testáveis, evitando dependências desnecessárias.
- Guardar referências ao documento original para permitir conferência dos
  resultados.
- Tornar falhas de coleta, armazenamento, extração e análise visíveis ao usuário.
- Acessar fontes somente por métodos autorizados; não contornar proteções.

## Camadas e responsabilidades

### Collection — obtenção e importação

Responsável por transformar uma fonte de entrada em registros de processos e
documentos compreendidos pelo restante do aplicativo.

Fontes possíveis no futuro:

- importação manual de metadados e arquivos;
- APIs oficiais;
- outras formas de coleta expressamente autorizadas.

Cada conector deve ficar isolado dos demais componentes. A camada não deve
classificar relevância, chamar a IA ou gerar relatórios. Se uma fonte negar o
acesso ou apresentar uma proteção, o componente deve parar e comunicar a falha,
não tentar contorná-la.

**Implementação existente:** `src/aneel_monitor/collection.py` lê um manifesto
CSV local, valida campos e caminhos e devolve objetos `CollectionItem`.

#### SeiBrowser

`src/aneel_monitor/sei_browser.py` contém o fluxo assistido para abrir a Pesquisa
Pública, aguardar a ação do usuário, capturar o HTML renderizado, salvá-lo em
`data/resultados_renderizados.html` e chamar o parser de resultados. A resolução
do CAPTCHA permanece manual. A implementação atual depende de
`undetected_chromedriver`, mas isso não comprova funcionamento ou autorização do
fluxo atual; a inicialização real precisa ser revalidada. Não há download de
documentos.

#### Models

`src/aneel_monitor/models.py` define as dataclasses `Processo`, `Protocolo` e
`Andamento`, usadas como representação estruturada dos dados extraídos.

#### Parsers

`src/aneel_monitor/sei_html_parser.py` expõe `parse_search_results` e
`parse_process_detail`. Ambos recebem HTML e retornam modelos; não iniciam
navegação nem dependem do Selenium.

### ProcessDetailCollector

Responsável por processar detalhes de processos cujas URLs tenham sido obtidas
por um método autorizado. O componente atual:

- recebe um processo;
- valida a URL;
- abre a URL no `SeiBrowser`;
- captura o `page_source`;
- entrega o HTML ao fluxo que executa `parse_process_detail`.

O fluxo principal processa os cinco primeiros processos encontrados. O HTML é
salvo por `ProcessoRepository`, o parser gera o objeto `Processo` e o mesmo
repositório produz o JSON correspondente. Qualquer acesso deve respeitar as
proteções do portal e não automatizar nem contornar o CAPTCHA.

#### ProcessoRepository

Responsável pela persistência em arquivos:

- salva HTML dos detalhes em `data/processos/`;
- gera JSON estruturado em `data/json/`;
- usa o número do processo para nomear os arquivos.

Esta camada não usa SQLite nem implementa histórico de execução.

### Storage — armazenamento local

Responsável por persistir e recuperar processos, documentos, metadados,
localização dos arquivos e estados das etapas. O armazenamento local atual usa
SQLite em `data/processos.db`.

As demais camadas devem usar operações de armazenamento definidas pelo
aplicativo, em vez de executar SQL diretamente na interface, na IA ou nos
conectores. O modelo completo de detalhes e documentos ainda precisa ser
normalizado.

**Implementação existente:** `database.py` cria `data/processos.db` e as tabelas
`processos` e `execucoes`. A tabela `processos` registra número, tipo, data de
geração e primeiras/últimas execuções. `execucoes` registra data da execução,
processos encontrados, novos processos e processos conhecidos.

### Documents — arquivos e extração de conteúdo

Responsável por localizar e gerenciar os documentos associados aos processos,
identificar os formatos suportados e extrair texto. Deve retornar conteúdo e
informações de origem suficientes para rastrear a página, o arquivo e, quando
disponível, a página ou seção do documento.

Falhas como arquivo ausente, formato não suportado ou ausência de texto útil
devem ser registradas e apresentadas sem interromper silenciosamente todo o
processo.

**Implementação existente:** apenas a verificação de que o caminho no CSV aponta
para um arquivo existente. Não há leitura ou extração de conteúdo.

### AI — integração com Databricks

Responsável exclusivamente por enviar entradas preparadas ao serviço Databricks
e devolver uma resposta estruturada ao aplicativo. A configuração deve ser
segura; credenciais não podem estar no código ou nos logs.

O contrato de entrada e saída, os limites de conteúdo, o tratamento de erros e a
autorização para chamadas reais precisam ser definidos antes de integrar o
serviço. A camada não deve coletar dados do SEI nem escrever o relatório final.

**Implementação existente:** nenhuma; não há chamadas ao Databricks.

### Analysis — relevância e classificação

Responsável por interpretar dados e respostas da IA segundo as prioridades do
projeto:

1. impactos para a Light;
2. impactos para o setor de distribuição;
3. participação pública e prazos para contribuições.

Deve produzir resultados estruturados, separar evidências dos documentos de
inferências e manter vínculos com as fontes. A classificação pode ter mais de
uma prioridade por processo. Análise não substitui julgamento profissional nem
deve inventar fatos ausentes das fontes.

**Implementação existente:** nenhuma.

### Reports — relatório executivo

Responsável por compor o relatório a partir de dados persistidos e resultados de
análise. O conteúdo previsto inclui identificação e resumo do processo,
decisões e argumentos, prazos, impactos para a Light e para o setor, pontos de
atenção e classificação de prioridade.

As afirmações devem ser rastreáveis aos processos e documentos de origem. O
formato inicial do relatório ainda precisa ser aprovado.

**Implementação existente:** nenhuma.

### Interface — aplicação desktop

Responsável por receber o período de pesquisa, iniciar o fluxo, apresentar
progresso e erros e permitir acesso ao relatório e às referências. A interface
deve chamar os serviços do aplicativo, não implementar coleta, SQL ou chamadas
à IA diretamente.

Tkinter foi utilizado em versões anteriores. Tkinter, CustomTkinter e PySide6
foram considerados; PySide6 é atualmente a principal candidata, mas nenhuma
decisão definitiva foi tomada.

**Implementação existente:** nenhuma.

## Comunicação entre as camadas

Fluxo planejado:

1. A Interface recebe o período e solicita a execução do fluxo.
2. Um componente de coordenação do aplicativo chama um conector da camada
   Collection.
3. Collection retorna processos, metadados e referências/arquivos em um formato
   comum. O formato deve permitir que fontes diferentes sejam adicionadas sem
   alterar Analysis ou Reports.
4. Storage registra os processos e documentos e suas localizações.
5. Documents lê os arquivos e retorna texto e estado da extração.
6. AI recebe somente o conteúdo necessário e autorizado e devolve uma resposta
   estruturada.
7. Analysis associa evidências, prioridades e pontos de atenção aos processos e
   documentos.
8. Storage persiste os resultados.
9. Reports monta o resumo executivo com referências rastreáveis.
10. Interface mostra andamento, erros e o relatório final.

Os componentes devem trocar objetos/dados definidos pelo aplicativo e resultados
explícitos, não depender uns dos outros por efeitos colaterais. Falhas de cada
etapa devem conservar contexto suficiente para diagnóstico.

### Fluxo atual implementado

```text
Pesquisa Pública
  -> CAPTCHA manual
  -> resultados
  -> parser de resultados
  -> URLs
  -> ProcessDetailCollector
  -> HTML do processo
  -> parser de detalhes
  -> objeto Processo
  -> ProcessoRepository
  -> HTML em disco
  -> JSON em disco
  -> Database
  -> SQLite
```

Atualmente o SQLite registra metadados básicos dos processos e uma linha por
execução na tabela `execucoes`. Ele não substitui os HTMLs e JSONs persistidos
por `ProcessoRepository`.

## Desacoplamento da coleta

Collection é uma fronteira de entrada, não uma decisão permanente por uma única
tecnologia. A importação manual já existente pode coexistir com APIs oficiais ou
outros mecanismos de coleta explicitamente autorizados. Cada mecanismo deve
produzir registros compatíveis com o formato comum usado por Storage,
Documents, Analysis e Reports.

Nenhum conector deve implementar contorno de Cloudflare, Kaptcha/CAPTCHA ou outra
proteção de acesso. Se não existir método automatizado autorizado, a importação
de arquivos e metadados deve continuar disponível como alternativa.

## Estado de implementação

### Descobertas Técnicas Importantes

- O arquivo `data/resultados_renderizados.html` foi processado localmente nesta
  revisão: o parser encontrou 50 processos e URLs para todos eles.
- Cinco processos reais foram processados no fluxo de detalhes: seus HTMLs estão
  em `data/processos/` e seus dados estruturados em `data/json/`.
- `data/processos.db` contém as tabelas `processos` e `execucoes`. Cinco processos
  estão registrados em `processos`, e execuções reais foram registradas em
  `execucoes`.
- Os testes locais também validam o parser de detalhes usando uma fixture baseada
  na página fornecida.
- O usuário relatou a execução bem-sucedida da pesquisa, a gravação do HTML e a
  abertura de links em abas independentes e em janela anônima. Esses relatos não
  são autorização para automatizar acesso nem para contornar proteções.
- As URLs estão presentes no HTML e podem ser usadas como referências; a coleta
  futura deve continuar sujeita às condições de acesso da fonte.

### Fases 3 e 4 — concluídas parcialmente

A Fase 3 está concluída para o lote de validação dos cinco primeiros processos:
URLs são abertas no navegador, HTML é salvo e o parser de detalhes gera o objeto
`Processo`, convertido em JSON.

A Fase 4 está iniciada e parcialmente concluída: SQLite, persistência básica,
verificação de processos conhecidos e atualização de `ultima_execucao` existem.
A tabela `execucoes` registra contagens por execução. O modelo completo dos
detalhes e o histórico por processo ainda não foram implementados.

### Próxima fase — Fase 5: classificação regulatória

As primeiras classificações serão produzidas por regras e palavras-chave nas
categorias LIGHT, DISTRIBUIÇÃO, CONSULTA PÚBLICA, AUDIÊNCIA PÚBLICA,
TOMADA DE SUBSÍDIOS, TARIFAS, FISCALIZAÇÃO e OUTROS.

### Tecnologias utilizadas

- Python;
- BeautifulSoup4;
- Selenium;
- `undetected_chromedriver` está importado pelo módulo de navegador atual; isso
  descreve o código presente, não valida nem aprova o fluxo de acesso;
- SQLite via módulo padrão `sqlite3`;
- `unittest`.

Não há resolução automática de CAPTCHA. Versões anteriores usaram Selenium
padrão com Selenium Manager; essa não é a inicialização do módulo atual.

| Camada | Estado |
| --- | --- |
| Collection | Importação CSV, modelos e parsers offline presentes; captura assistida validada em execução real, testes unitários com mocks |
| Storage | Inicialmente implementado em SQLite: tabelas `processos` e `execucoes` |
| Documents | Verificação de existência do arquivo; extração não implementada |
| AI | Planejada; Databricks não integrado |
| Analysis | Classificação por regras implementada, com categoria, motivo e score |
| Reports | Planejada; relatório não implementado |
| Interface | Planejada; Tkinter, CustomTkinter e PySide6 avaliados; PySide6 é a principal candidata |

A persistência básica em SQLite e o histórico básico de execuções existem.
Ainda não existem modelo completo normalizado, download automático de PDFs,
OCR, IA, classificação regulatória ou interface gráfica final.
