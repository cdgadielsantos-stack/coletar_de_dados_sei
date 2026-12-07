# Projeto SEI - Mapa de Evolução

## Objetivo

Desenvolver um monitor regulatório da ANEEL capaz de:

- Identificar processos relacionados à Light.
- Identificar temas relevantes para distribuidoras.
- Identificar Consultas Públicas.
- Identificar Audiências Públicas.
- Identificar Tomadas de Subsídios.
- Gerar dados estruturados para futuras análises.

---

# Arquitetura Atual

```text
Pesquisa Pública ANEEL
↓
SeiBrowser
↓
HTML dos Resultados
↓
Parser de Resultados
↓
Processos
↓
ProcessDetailCollector
↓
HTML dos Processos
↓
Parser de Detalhes
↓
Objeto Processo
↓
ProcessoRepository
↓
HTML
↓
JSON
```

---

# Estrutura do Projeto

```text
src/aneel_monitor/

models.py
│
├── Processo
├── Protocolo
└── Andamento

sei_browser.py
│
├── abrir_pesquisa_publica()
├── capturar_processos()
├── abrir_url()
└── capturar_html()

sei_html_parser.py
│
├── parse_search_results()
└── parse_process_detail()

process_detail_collector.py
│
└── coletar_html()

processo_repositorio.py
│
├── salvar_html()
└── salvar_json()
```

---

# Evolução do Projeto

## FASE 0 - Investigação

Status: ✅ CONCLUÍDA

Objetivos:

- Entender a Pesquisa Pública da ANEEL.
- Entender o CAPTCHA.
- Validar acesso aos processos.

Resultados:

- Pesquisa validada.
- Estrutura HTML identificada.
- PDFs identificados.
- URLs dos processos identificadas.

---

## FASE 1 - Parser dos HTMLs

Status: ✅ CONCLUÍDA

Objetivos:

- Interpretar HTML de resultados.
- Interpretar HTML de detalhes.

Resultados:

- Parser de resultados funcionando.
- Parser de detalhes funcionando.

---

## FASE 2 - Pesquisa Assistida

Status: ✅ CONCLUÍDA

Objetivos:

- Abrir Pesquisa Pública.
- Resolver CAPTCHA manualmente.
- Capturar resultados.

Resultados:

- Pesquisa funcionando.
- 50 processos extraídos em teste real.

---

## FASE 3 - Coleta Estruturada

Status: ✅ CONCLUÍDA

Objetivos:

- Capturar URLs dos processos.
- Abrir processos automaticamente.
- Salvar HTML dos processos.
- Gerar JSON estruturado.

Resultados:

- 5 processos processados em teste real.
- HTML persistido.
- JSON persistido.

Arquivos gerados:

```text
data/processos/*.html
data/json/*.json
```

---

## FASE 4 - Histórico e Persistência

Status: ⏳ NÃO INICIADA

Objetivos:

- Introduzir SQLite.
- Registrar execuções.
- Detectar processos novos.
- Evitar reprocessamento.

Entrega esperada:

```text
Execução 001
↓
50 processos

Execução 002
↓
55 processos

Novos:
5 processos
```

---

## FASE 5 - Classificação Regulatória

Status: ⏳ NÃO INICIADA

Objetivos:

Classificar processos como:

- LIGHT
- DISTRIBUIÇÃO
- CONSULTA PÚBLICA
- AUDIÊNCIA PÚBLICA
- TOMADA DE SUBSÍDIOS
- TARIFAS
- FISCALIZAÇÃO

---

## FASE 6 - Coleta de PDFs

Status: ⏳ NÃO INICIADA

Objetivos:

- Baixar documentos públicos.
- Extrair texto dos PDFs.

---

## FASE 7 - IA

Status: ⏳ NÃO INICIADA

Objetivos:

- Resumir documentos.
- Identificar temas relevantes.
- Gerar relatórios executivos.

---

## FASE 8 - Interface Gráfica

Status: ⏳ NÃO INICIADA

Tecnologias avaliadas:

- Tkinter
- CustomTkinter
- PySide6

Principal candidata:

✅ PySide6

---

# Descobertas Técnicas Importantes

## URLs dos Processos

Validado:

- As URLs estão presentes no HTML dos resultados.
- As URLs podem ser reutilizadas.
- As URLs abriram corretamente em abas independentes.
- As URLs abriram corretamente em janela anônima.

Impacto:

Reduziu significativamente a complexidade da Fase 3.

---

## Cloudflare

Validado:

- Selenium tradicional apresentava bloqueios.
- Estratégia atual de navegação assistida foi validada.

---

# Próxima Etapa

FASE 4

