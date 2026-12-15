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

## Marco atualizado: classificação regulatória (Fase 5)

A versão inicial do `ClassificadorRegulatorio` (`src/aneel_monitor/classificador.py`) está implementada com regras e palavras-chave, sem IA. Retorna **uma categoria principal, justificativa e score**. Categorias: `LIGHT`, `DISTRIBUICAO`, `FISCALIZACAO`, `CONSULTA_PUBLICA`, `AUDIENCIA_PUBLICA`, `TOMADA_DE_SUBSIDIOS`, `TARIFAS` e `OUTROS`.

- Evidências analisadas: tipo, interessados e descrições de andamentos; os tipos de protocolos também são extraídos, mas **não** equivalem ao conteúdo integral dos documentos.
- `extrair_textos()` reúne as quatro fontes e `localizar_termo()` normaliza acentos e busca termos com limites de palavra.
- A classificação é armazenada na tabela `processos` (`categoria` e `motivo_classificacao`); processos conhecidos podem ser reclassificados quando executados novamente.
- Há estatísticas por categoria e consulta de processos cuja categoria difere de `OUTROS`. O score é exibido no fluxo atual; **não há confirmação de persistência do score no SQLite**.
- A ordem das regras determina a categoria principal: LIGHT, CONSULTA_PUBLICA, AUDIENCIA_PUBLICA, TOMADA_DE_SUBSIDIOS, DISTRIBUICAO, FISCALIZACAO, TARIFAS e OUTROS. Menções de participação pública não comprovam prazo aberto.
- A suíte completa de **23 testes** foi observada passando, incluindo testes de classificação e quatro testes unitários atualizados de `SeiBrowser`. Três testes adicionais de conflitos de prioridade foram propostos, mas **seu resultado ainda não foi apresentado**.
- Limitação conhecida: um processo pode corresponder a várias categorias, mas o retorno atual contém somente a primeira. Melhorias futuras: múltiplas etiquetas, revisão com processos reais e análise de documentos.

### Próximo marco

Confirmar os testes de conflito de prioridades e atualizar a política de classificação se necessário. Em seguida, iniciar um **MVP de interface desktop com PySide6** (ainda não implementado). Download/leitura de PDFs, IA/Databricks, relatório executivo completo e empacotamento Windows permanecem futuros.
