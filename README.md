# Monitor de processos públicos da ANEEL

Projeto em desenvolvimento, organizado em etapas.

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

## Fase 2: pesquisa assistida no navegador

Instale as dependências do projeto:

```powershell
py -3 -m pip install -r requirements.txt
```

Com o Google Chrome instalado, inicie o navegador assistido:

```powershell
$env:PYTHONPATH = "src"
py -3 -m aneel_monitor.sei_browser
```

O Selenium Manager procura ou obtém automaticamente o ChromeDriver compatível.
O navegador é aberto sem modo headless. Resolva o CAPTCHA e faça a pesquisa
manualmente; depois pressione ENTER no terminal. O programa salva o HTML
renderizado em `data/resultados_renderizados.html`, usa o parser offline para
extrair os processos e mostra a quantidade e até os cinco primeiros no terminal.

Esta fase não resolve CAPTCHA, não baixa documentos e não chama serviços de IA.
O HTML é salvo antes do parsing, inclusive se a página não tiver a tabela de
resultados esperada; nesse caso, o erro do parser é exibido.
