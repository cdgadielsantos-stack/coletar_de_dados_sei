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
CAPTCHA manual
↓
HTML dos Resultados
↓
Parser de Resultados
↓
URLs dos Processos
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
↓
Database
↓
SQLite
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

processo_detail_collector.py
│
└── coletar_html()

processo_repositorio.py
│
├── salvar_html()
└── salvar_json()

database.py
│
├── criar_tabelas()
├── inserir_processo()
├── processo_existe()
├── atualizar_ultima_execucao()
└── registrar_execucao()
```

---

# Evolução do Projeto

## FASE 0 - Levantamento e arquitetura

Status: ✅ CONCLUÍDA

Objetivos:

- Entender a Pesquisa Pública da ANEEL.
- Entender o CAPTCHA.
- Validar acesso aos processos.

Resultados:

- Pesquisa validada.
- Estrutura HTML identificada.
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

Status: ✅ PARCIALMENTE CONCLUÍDA

Implementado:

- SQLite em `data/processos.db`;
- tabela `processos`;
- tabela `execucoes`;
- persistência de processos conhecidos;
- verificação de existência de processo;
- atualização de `ultima_execucao`;
- registro de execuções;
- contagens de processos encontrados, novos e conhecidos.

Campos da tabela `processos`:

- `numero_processo`;
- `tipo`;
- `data_geracao`;
- `primeira_execucao`;
- `ultima_execucao`.

Campos da tabela `execucoes`:

- `id`;
- `data_execucao`;
- `processos_encontrados`;
- `novos_processos`;
- `processos_conhecidos`.

Validação atual:

- cinco processos persistidos;
- duas execuções registradas na base atual;
- cinco HTMLs de processos;
- cinco JSONs correspondentes.

---

## FASE 5 - Classificação Regulatória

Status: ⏳ PRÓXIMA ETAPA

Objetivos:

Classificar processos como:

- LIGHT
- DISTRIBUIÇÃO
- CONSULTA PÚBLICA
- AUDIÊNCIA PÚBLICA
- TOMADA DE SUBSÍDIOS
- TARIFAS
- FISCALIZAÇÃO
- OUTROS

A implementação inicial utilizará regras e palavras-chave.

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

- O portal impõe proteções de acesso.
- Selenium tradicional apresentou bloqueios em tentativas anteriores.

Restrições:

- CAPTCHA resolvido manualmente pelo usuário.
- Não existe resolução automática de CAPTCHA.
- Não existe bypass de Cloudflare ou mascaramento de automação.

---

# Próxima Etapa

FASE 5 - CLASSIFICAÇÃO REGULATÓRIA

