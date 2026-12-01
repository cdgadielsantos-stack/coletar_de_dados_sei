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

## Estado validado e limites

O parser de resultados foi executado sobre um fragmento real renderizado
fornecido para o projeto e extraiu 50 processos e as URLs que estavam no HTML.
O parser de detalhes passou testes com fixture baseada na página de detalhe
fornecida. Os testes do fluxo de navegador verificam salvamento e chamada ao
parser com um navegador simulado; eles não comprovam que a versão atual inicia e
conclui uma sessão real no portal.

O usuário relatou que gerou `data/resultados_renderizados.html` e abriu URLs
individuais de processos fora da aba original e em janela anônima. Essa
observação não foi reproduzida nesta atualização e não constitui autorização
para automatizar acessos ou evitar controles do portal.

A interação com CAPTCHA deve permanecer manual. Não há download automático de
documentos, persistência em banco, OCR, IA, integração Databricks, relatórios ou
interface gráfica implementados.

## Próxima fase aprovada: Fase 3 — coleta de detalhes

O plano é obter as URLs dos processos por método autorizado, abrir cada processo,
salvar seu HTML, processá-lo com o parser existente e produzir JSON estruturado.
A validação inicial será limitada aos cinco primeiros processos. Esta fase ainda
não foi implementada e não inclui SQLite, download de PDFs, OCR, IA, Databricks,
relatórios ou interface gráfica.

As tecnologias presentes no protótipo incluem Python, BeautifulSoup4, Selenium
e `unittest`. O módulo de navegador atual importa `undetected_chromedriver`, mas
isso não deve ser interpretado como método validado ou aprovado para acesso ao
portal; o fluxo ao vivo precisa ser revalidado por uma abordagem compatível com
as condições de acesso. Versões anteriores usaram Selenium Manager, que não é
usado pelo módulo atual. A tecnologia da interface ainda não foi decidida:
Tkinter foi usado em versões anteriores; Tkinter, CustomTkinter e PySide6 foram
considerados, com PySide6 como principal candidata atual.
