# Classificador de Dados Pessoais em Pedidos de Acesso à Informação

Aplicativo Python para classificação binária automática de pedidos de acesso à informação, identificando se contêm dados pessoais (diretos ou indiretos). Desenvolvido para a **Categoria "Acesso à Informação"** do Hackathon Participa DF.

## 📋 Objetivo

Desenvolver um modelo automático de classificação binária que analise pedidos de acesso à informação e identifique se o texto contém dados pessoais, classificando como:

- **True** → contém dados pessoais (deveria ser NÃO público)
- **False** → não contém dados pessoais (pode permanecer público)

## 🎯 Características

- ✅ **Totalmente offline** - Não requer conexão com internet
- ✅ **Reprodutível** - Resultados determinísticos
- ✅ **Alta sensibilidade (recall)** - Minimiza falsos negativos
- ✅ **Abordagem híbrida** - Combina regex robusto, NLP (NER) e regras de decisão
- ✅ **CLI simples** - Interface de linha de comando fácil de usar
- ✅ **Sem dependências externas** - Não usa APIs ou serviços online

## 🏗️ Arquitetura

O aplicativo utiliza uma abordagem híbrida de três camadas:

1. **Regex Robusto**: Detecta padrões conhecidos (CPF, RG, telefone, e-mail, CNPJ, CEP)
2. **NLP (NER)**: Identifica nomes de pessoas usando spaCy
3. **Regras de Decisão**: Combina resultados com pesos e thresholds otimizados

### Estrutura do Projeto

```
project/
├── data/
│   └── sample.csv          # Arquivo de exemplo com dados de entrada
├── src/
│   ├── preprocess.py       # Pré-processamento e normalização de texto
│   ├── rules.py            # Detecção por regex e validação de padrões
│   ├── detector.py         # Detector principal (combina regex + NLP)
│   └── main.py             # Aplicativo CLI principal
├── requirements.txt        # Dependências do projeto
└── README.md              # Esta documentação
```

## 📦 Instalação

### Pré-requisitos

- **Python 3.9 ou superior**
- `pip` (gerenciador de pacotes Python)

### Passo a Passo

1. **Clone ou baixe o projeto**

2. **Crie um ambiente virtual (recomendado)**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

3. **Instale as dependências**

```bash
pip install -r requirements.txt
```

4. **Instale o modelo de idioma português para spaCy**

```bash
# Modelo pequeno (recomendado para início)
python -m spacy download pt_core_news_sm

# OU modelo grande (mais preciso, mas maior)
python -m spacy download pt_core_news_lg
```

**Nota**: Se o modelo não for instalado, o aplicativo ainda funcionará usando apenas regex e padrões heurísticos (use a flag `--no-nlp`).

## 🚀 Execução

### Comando Básico

```bash
python src/main.py --input data/sample.csv --output result.csv
```

### Opções Disponíveis

```bash
python src/main.py --help
```

**Parâmetros:**

- `--input` ou `-i`: Caminho do arquivo CSV de entrada (obrigatório)
- `--output` ou `-o`: Caminho do arquivo CSV de saída (obrigatório)
- `--no-nlp`: Desabilita uso de NLP (usa apenas regex e padrões)
- `--verbose` ou `-v`: Modo verboso (mostra detalhes da detecção)

### Exemplos de Uso

```bash
# Execução básica
python src/main.py -i data/sample.csv -o result.csv

# Sem NLP (mais rápido, menos preciso para nomes)
python src/main.py -i data/sample.csv -o result.csv --no-nlp

# Modo verboso (mostra exemplos de detecção)
python src/main.py -i data/sample.csv -o result.csv --verbose
```

## 📊 Formato de Entrada

O arquivo CSV de entrada deve conter as seguintes colunas:

- **ID**: Identificador único do pedido
- **Texto Mascarado**: Texto do pedido de acesso à informação

### Exemplo de Entrada (sample.csv)

```csv
ID,Texto Mascarado
1,"Solicito informações sobre o processo número 12345/2023"
2,"Gostaria de obter dados do cidadão João Silva, CPF 123.456.789-00"
3,"Preciso do e-mail contato@exemplo.com para comunicação"
4,"Informações sobre a rua das Flores, número 123, bairro Centro"
```

## 📤 Formato de Saída

O arquivo CSV de saída contém:

- **ID**: Identificador do pedido (mesmo da entrada)
- **contém_dados_pessoais**: Boolean (True/False)
- **score**: Score de confiança (0.0 a 1.0)

### Exemplo de Saída (result.csv)

```csv
ID,contém_dados_pessoais,score
1,False,0.0000
2,True,0.9500
3,True,0.9500
4,True,0.8000
```

## 🔍 Detalhamento Técnico

### Padrões Detectados

O sistema detecta os seguintes tipos de dados pessoais:

#### Dados Diretos (Alta Confiança)
- **CPF**: Validação completa com dígitos verificadores (score: 0.95)
- **RG**: Padrão de formatação brasileira (score: 0.85)
- **Telefone**: Formatos brasileiros comuns (score: 0.90)
- **E-mail**: Padrão RFC válido (score: 0.95)

#### Dados Indiretos (Média Confiança)
- **CNPJ**: Identificação de pessoa jurídica (score: 0.80)
- **Endereço**: Padrões de rua, avenida, número (score: 0.80)
- **CEP**: Código postal brasileiro (score: 0.70)
- **Matrícula/Protocolo**: Números de identificação (score: 0.75)

#### Nomes de Pessoas
- **NLP (NER)**: Detecta entidades do tipo PERSON usando spaCy
- **Padrões Heurísticos**: Identifica nomes em contextos específicos (ex: "nome do cidadão João Silva")

### Algoritmo de Decisão

1. **Detecção por Regex**: Identifica padrões conhecidos e valida (ex: CPF com dígitos verificadores)
2. **Detecção de Nomes**: Usa NLP (spaCy) e padrões heurísticos
3. **Combinação de Scores**: 
   - Padrões fortes (CPF, RG, telefone, e-mail) → força positivo se detectado
   - Padrões médios/fracos → contribuem para score ponderado
   - Threshold ajustado para alta sensibilidade (0.25)
4. **Resultado Final**: Boolean baseado em threshold + regras de força

### Validação de CPF

O sistema implementa validação completa de CPF usando algoritmo de dígitos verificadores, garantindo que apenas CPFs válidos sejam considerados.

## 📁 Descrição dos Arquivos

### `src/main.py`
Aplicativo principal com interface CLI. Lê CSV de entrada, processa registros e gera CSV de saída.

**Funções principais:**
- `read_input_csv()`: Lê e normaliza arquivo CSV de entrada
- `write_output_csv()`: Escreve resultados formatados
- `process_records()`: Processa cada registro usando o detector
- `main()`: Função principal com parsing de argumentos

### `src/detector.py`
Módulo principal de detecção. Combina regex, NLP e regras de decisão.

**Classe principal:**
- `PersonalDataDetector`: Detector híbrido que coordena todas as técnicas

**Métodos:**
- `detect()`: Método principal que retorna classificação e score
- `detect_names_nlp()`: Detecta nomes usando spaCy NER
- `detect_names_pattern()`: Detecta nomes usando padrões heurísticos

### `src/rules.py`
Módulo de detecção por regex e validação de padrões.

**Classe principal:**
- `RegexDetector`: Detecta padrões conhecidos de dados pessoais

**Métodos:**
- `detect_patterns()`: Identifica todos os padrões no texto
- `validate_cpf()`: Valida CPF usando algoritmo de dígitos verificadores
- `get_detection_score()`: Calcula score de detecção com pesos

### `src/preprocess.py`
Módulo de pré-processamento e normalização de texto.

**Funções:**
- `normalize_text()`: Normaliza espaços e formatação
- `clean_text()`: Limpa texto mantendo estrutura importante
- `extract_sentences()`: Extrai sentenças do texto

## 🎓 Decisões Técnicas

### Por que abordagem híbrida?

1. **Regex**: Extremamente confiável para padrões conhecidos (CPF, e-mail). Validação de CPF garante precisão.
2. **NLP**: Necessário para detectar nomes de pessoas, que não seguem padrão fixo.
3. **Regras de Decisão**: Combina resultados de forma inteligente, priorizando padrões fortes.

### Por que alta sensibilidade (recall)?

O objetivo é **minimizar falsos negativos** (pedidos com dados pessoais classificados como seguros). É melhor classificar como "contém dados pessoais" quando houver dúvida, garantindo proteção de privacidade.

### Por que spaCy?

- Biblioteca gratuita e offline
- Modelos pré-treinados em português disponíveis
- Boa performance para NER
- Fácil de integrar e manter

### Por que validação de CPF?

CPFs inválidos (ex: "111.111.111-11") não são dados pessoais reais. A validação garante que apenas CPFs válidos sejam considerados, melhorando precisão.

## ⚠️ Limitações Conhecidas

1. **Nomes**: Depende de contexto e capitalização. Nomes em minúsculas podem não ser detectados.
2. **Dados Indiretos**: Alguns dados pessoais indiretos podem não ser detectados (ex: data de nascimento isolada).
3. **Linguagem Natural**: Textos muito informais ou com erros ortográficos podem ter detecção reduzida.
4. **Modelo NLP**: Requer instalação do modelo spaCy. Sem ele, detecção de nomes é menos precisa (mas ainda funcional com padrões heurísticos).

## 🧪 Testabilidade

O projeto é totalmente testável por terceiros:

1. **Reprodutível**: Resultados determinísticos (sem aleatoriedade)
2. **Documentado**: Código comentado e README completo
3. **Isolado**: Sem dependências externas (APIs, bancos de dados)
4. **CLI Simples**: Interface clara e fácil de usar
5. **Formato Padrão**: CSV de entrada e saída (fácil de validar)

## 🔒 Privacidade e Segurança

- **Totalmente offline**: Nenhum dado é enviado para serviços externos
- **Processamento local**: Todos os dados permanecem na máquina do usuário
- **Sem logging**: Não armazena ou registra dados processados
- **Open source**: Código totalmente auditável

## 📝 Licença

Este projeto foi desenvolvido para o Hackathon Participa DF. Consulte o edital oficial para informações sobre licenciamento e uso.

## 🤝 Contribuindo

Para contribuir ou reportar problemas:

1. Verifique se o problema não está nas limitações conhecidas
2. Teste com diferentes exemplos de entrada
3. Documente casos de uso específicos

## 📞 Suporte

Para dúvidas sobre o projeto ou problemas de execução, consulte:

- README.md (esta documentação)
- Comentários no código fonte
- Edital oficial do Hackathon Participa DF

---

**Desenvolvido para o Hackathon Participa DF - Categoria "Acesso à Informação"**
