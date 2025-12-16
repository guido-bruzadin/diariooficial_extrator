# Diário Oficial Monitor - Campinas SP

Um script Python para monitorar o Diário Oficial da cidade de Campinas/SP e buscar por termos específicos (como CNPJs) nas publicações diárias.

## 📋 Descrição

Este projeto automatiza a busca por termos específicos no Diário Oficial de Campinas. O script:

- Acessa o site oficial do Diário Oficial de Campinas
- Localiza o PDF da edição mais recente (verifica os últimos 5 dias)
- Baixa o arquivo PDF
- Extrai o texto do PDF
- Busca pelo termo específico (ex: CNPJ)
- Registra os resultados em um arquivo de log

## 🎯 Funcionalidades

- **Busca automática**: Verifica as últimas 5 edições do Diário Oficial
- **API de pesquisa integrada**: Nova API oficial para resultados mais confiáveis
- **Extração de texto**: Converte PDF para texto pesquisável
- **Busca flexível**: Suporta busca de CNPJs com diferentes formatações
- **Logging completo**: Registra todas as operações e resultados
- **Limpeza automática**: Remove arquivos temporários após o processamento
- **Configuração modular**: Arquivos de configuração separados
- **Testes unitários**: Suite de testes para garantir qualidade
- **Fallback inteligente**: Usa API primeiro, scraping como backup

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+**
- **BeautifulSoup4**: Para parsing de HTML
- **Requests**: Para requisições HTTP
- **Poppler-utils**: Para extração de texto de PDFs (pdftotext)
- **Pathlib**: Para manipulação de caminhos de arquivo
- **Unittest**: Para testes automatizados

## 📦 Instalação

### Pré-requisitos

```bash
# Instalar dependências Python
pip install -r requirements.txt

# O poppler-utils já está incluído no projeto (tools/poppler-24.08.0/)
# Não é necessário instalar separadamente
```

### Instalação via setup.py

```bash
# Instalar o projeto
pip install -e .

# Ou instalar em modo de desenvolvimento
python setup.py develop
```

### Configuração

1. Clone o repositório
2. Configure as variáveis no arquivo `config/config.py`:
   - `SEARCH_TERM`: Termo que deseja buscar (ex: CNPJ)
   - `MAX_DAYS_TO_CHECK`: Número de dias para verificar (padrão: 5)
   - `REQUEST_TIMEOUT`: Timeout para requisições (padrão: 10s)
   - `LOG_LEVEL`: Nível de logging (DEBUG, INFO, WARNING, ERROR)

## 🚀 Uso

### Execução manual

```bash
# Usando o módulo principal
python -m src.main

# Ou diretamente
python src/main.py

# Ou via console script (após instalação)
diario-monitor
```

### Execução agendada (Linux/macOS)

Adicione ao crontab para execução diária:

```bash
# Abrir o editor do crontab
crontab -e

# Adicionar linha para executar todos os dias às 9h
0 9 * * * cd /caminho/para/o/projeto && python -m src.main
```

### Execução agendada (Windows)

Use o Agendador de Tarefas do Windows para executar o script diariamente:

```powershell
# Criar tarefa agendada
schtasks /create /tn "Diario Oficial Monitor" /tr "python -m src.main" /sc daily /st 09:00
```

## 📁 Estrutura do Projeto

```
DiarioOficialMonitor/
├── src/                    # Código fonte principal
│   ├── __init__.py        # Inicialização do pacote
│   ├── main.py            # Script principal de execução
│   └── search.py          # Módulo de busca e processamento
├── config/                # Arquivos de configuração
│   ├── __init__.py        # Inicialização do pacote
│   └── config.py          # Configurações do sistema
├── tests/                 # Testes unitários
│   ├── __init__.py        # Inicialização do pacote de testes
│   └── test_main.py       # Testes do sistema
├── data/                  # Arquivos de dados temporários
├── logs/                  # Arquivos de log
├── requirements.txt       # Dependências do projeto
├── setup.py              # Configuração de instalação
├── README.md             # Este arquivo
└── .gitignore            # Arquivos ignorados pelo Git
```

## 🔧 Configuração

### API de Pesquisa (NOVO!)

O sistema agora utiliza uma API oficial de pesquisa que oferece:
- **Resultados mais confiáveis**: Busca direta nos bancos de dados oficiais
- **Performance melhorada**: Sem necessidade de scraping HTML
- **Múltiplos resultados**: Retorna todas as ocorrências do termo pesquisado
- **Fallback inteligente**: Se a API falhar, usa o método tradicional

**URL da API**: `https://dom-pesquisa.ima.sp.gov.br/api/get/`

### Variáveis de ambiente

Você pode sobrescrever as configurações padrão usando variáveis de ambiente:

```bash
export SEARCH_TERM="seu-cnpj-aqui"
export MAX_DAYS_TO_CHECK=7
export REQUEST_TIMEOUT=15
```

### Arquivo de configuração (config/config.py)

```python
# Configurações principais
SEARCH_TERM = "00.027.619/0001-90"  # Termo a ser buscado
DOC_URL = "https://campinas.sp.gov.br/diario-oficial"  # URL base
MAX_DAYS_TO_CHECK = 5  # Número de dias para verificar
REQUEST_TIMEOUT = 10  # Timeout para requisições
PDF_DOWNLOAD_TIMEOUT = 30  # Timeout para download de PDF

# Configurações da API de pesquisa
API_BASE_URL = "https://dom-pesquisa.ima.sp.gov.br/api/get"  # URL da API
API_USE_FIRST = True  # Priorizar API sobre scraping
API_MAX_RESULTS = 10  # Máximo de resultados da API para processar

# Configurações de arquivos
LOG_FILE = logs/doc_monitor_log.txt  # Arquivo de log
PDF_PATH = data/doc_campinas_temp.pdf  # PDF temporário
TEXT_PATH = data/doc_campinas_temp.txt  # Texto extraído
```

## 🧪 Testes

### Executar testes

```bash
# Executar todos os testes
python -m unittest discover tests

# Ou executar teste específico
python -m unittest tests.test_main

# Com cobertura (requer instalação do coverage)
coverage run -m unittest discover tests
coverage report
```

## 📊 Saída e Logs

O script gera logs detalhados com:

- Timestamp de cada operação
- URLs acessadas
- Status de download do PDF
- Resultado da busca do termo
- Parágrafo completo onde o termo foi encontrado

Exemplo de log:
```
[2024-12-09 09:00:00] --- Início da execução diária do monitoramento do DOC Campinas ---
[2024-12-09 09:00:01] Tentando URL de redirecionamento para 09/12/2024: https://campinas.sp.gov.br/diario-oficial/09-12-2024/edicao-diaria
[2024-12-09 09:00:02] Link do PDF encontrado (via meta refresh): https://portal-api.campinas.sp.gov.br/...
[2024-12-09 09:00:05] SUCESSO: O termo '00.027.619/0001-90' FOI ENCONTRADO no Diário Oficial.
```

Os logs são salvos em: `logs/doc_monitor_log.txt`

## 🔍 Busca de CNPJ

O script utiliza expressões regulares flexíveis para encontrar CNPJs mesmo com diferentes formatações:

- `00.027.619/0001-90` (formato completo)
- `00027619000190` (apenas números)
- `00 027 619 0001 90` (com espaços)
- Outras variações de formatação

## ⚠️ Limitações

- Verifica apenas as últimas 5 edições do Diário Oficial (configurável)
- Depende da estrutura atual do site da prefeitura
- Requer conexão com internet
- O poppler-utils deve estar instalado para extração de texto

## 🔧 Tratamento de Erros

O script inclui tratamento de erros para:

- Falhas de conexão HTTP
- PDFs corrompidos ou indisponíveis
- Erros na extração de texto
- Arquivos temporários não encontrados
- Timeouts de requisição

## 📝 Notas

- O script foi desenvolvido especificamente para o site do Diário Oficial de Campinas/SP
- A estrutura do site pode mudar, requerendo atualizações no código
- Os arquivos temporários são automaticamente removidos após cada execução
- O projeto segue as boas práticas de estruturação de projetos Python

## 🤝 Contribuições

Contribuições são bem-vindas! Por favor:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

### Diretrizes de contribuição

- Siga o padrão de código PEP 8
- Adicione testes para novas funcionalidades
- Atualize a documentação conforme necessário
- Certifique-se de que todos os testes passem

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## 📞 Suporte

Para reportar bugs ou sugerir melhorias:

1. Abra uma issue no repositório
2. Forneça detalhes sobre o problema
3. Inclua mensagens de erro, se houver
4. Especifique o sistema operacional e versão do Python

---

**Desenvolvido para monitoramento do Diário Oficial de Campinas/SP**

**[⬆ Voltar ao topo](#diário-oficial-monitor---campinas-sp)**
