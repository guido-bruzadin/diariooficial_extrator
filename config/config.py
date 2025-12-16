import os
from pathlib import Path

# Configurações base
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Configurações do Diário Oficial
DOC_URL = "https://campinas.sp.gov.br/diario-oficial"
SEARCH_TERM = "00.027.619/0001-90"  # Termo padrão - pode ser sobrescrito via variável de ambiente
MAX_DAYS_TO_CHECK = 5

# Configurações da API de pesquisa
API_BASE_URL = "https://dom-pesquisa.ima.sp.gov.br/api/get"
API_USE_FIRST = True  # Priorizar API sobre scraping
API_MAX_RESULTS = 10  # Máximo de resultados da API para processar
API_DOWNLOAD_ALL = True  # Baixar todos os PDFs antes de processar
API_MAX_PAGES = 50  # Máximo de páginas da API para buscar (evitar loop infinito)

# Configurações de processamento
KEEP_TEXT_FILES = True  # Manter arquivos de texto após processamento
PROCESS_ALL_DOWNLOADED = True  # Processar todos os PDFs baixados

# Configurações de arquivos
LOG_FILE = LOGS_DIR / "doc_monitor_log.txt"
PDF_PATH = DATA_DIR / "doc_campinas_temp.pdf"
TEXT_PATH = DATA_DIR / "doc_campinas_temp.txt"

# Configurações de requisições
REQUEST_TIMEOUT = 10  # segundos
PDF_DOWNLOAD_TIMEOUT = 30  # segundos

# Configurações de logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR

# Sobrescrever com variáveis de ambiente, se existirem
if os.getenv("SEARCH_TERM"):
    SEARCH_TERM = os.getenv("SEARCH_TERM")

if os.getenv("MAX_DAYS_TO_CHECK"):
    MAX_DAYS_TO_CHECK = int(os.getenv("MAX_DAYS_TO_CHECK"))

if os.getenv("REQUEST_TIMEOUT"):
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT"))

# Criar diretórios necessários
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
