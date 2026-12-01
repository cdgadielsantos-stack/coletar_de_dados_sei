# Arquitetura planejada

> Este documento descreve a arquitetura planejada. No estado atual, estão
> implementados a importação manual por CSV, o parsing offline de HTML e uma
> captura assistida de resultados do SEI. As demais camadas abaixo ainda são
> planejadas e não devem ser presumidas como código existente.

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
`src/aneel_monitor/sei_browser.py` abre a Pesquisa Pública do SEI em um Chrome
controlado por Selenium, aguarda a resolução manual do CAPTCHA e a pesquisa
iniciada pelo usuário, salva o HTML renderizado e o entrega ao parser
`src/aneel_monitor/sei_html_parser.py`. O conector não resolve CAPTCHA nem baixa
documentos. O ChromeDriver é gerenciado pelo Selenium Manager.

### Storage — armazenamento local

Responsável por persistir e recuperar processos, documentos, metadados,
localização dos arquivos e estados das etapas. O armazenamento previsto é
SQLite, em um arquivo local.

As demais camadas devem usar operações de armazenamento definidas pelo
aplicativo, em vez de executar SQL diretamente na interface, na IA ou nos
conectores. O modelo e as regras de atualização ainda precisam ser desenhados
antes da implementação.

**Implementação existente:** nenhuma; SQLite ainda não foi iniciado.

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

A tecnologia específica da interface ainda não foi escolhida.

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

| Camada | Estado |
| --- | --- |
| Collection | Importação CSV e captura assistida de resultados do SEI implementadas; sem download |
| Storage | Planejada; SQLite não implementado |
| Documents | Verificação de existência do arquivo; extração não implementada |
| AI | Planejada; Databricks não integrado |
| Analysis | Planejada; classificação não implementada |
| Reports | Planejada; relatório não implementado |
| Interface | Planejada; não implementada |
