#!/usr/bin/env python3
"""
Módulo de busca e processamento do Diário Oficial de Campinas
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import subprocess
import os
import re
import sys
from pathlib import Path

# Adicionar o diretório config ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import config

def log_message(message):
    """Adiciona uma mensagem ao arquivo de log."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}\n"
    print(log_entry.strip())
    with open(config.LOG_FILE, "a", encoding='utf-8') as f:
        f.write(log_entry)

def search_api_for_pdfs(term=None, max_results=None):
    """Busca PDFs usando a API de pesquisa do Diário Oficial."""
    if term is None:
        term = config.SEARCH_TERM
    if max_results is None:
        max_results = config.API_MAX_RESULTS
    
    # Preparar o termo para URL (codificação)
    import urllib.parse
    encoded_term = urllib.parse.quote(term, safe='')
    
    api_url = f"{config.API_BASE_URL}?busca={encoded_term}&pagina_atual=1"
    
    log_message(f"Buscando na API: {term}")
    
    try:
        response = requests.get(api_url, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        
        data = response.json()
        
        if 'diarios' in data and data['diarios']:
            log_message(f"API encontrou {len(data['diarios'])} resultados")
            
            # Processar os resultados e retornar lista de PDFs
            pdf_results = []
            for diario in data['diarios'][:max_results]:
                pdf_info = {
                    'url': diario['arquivo'],
                    'data': diario['data'],
                    'paginas': diario['paginas']
                }
                pdf_results.append(pdf_info)
                log_message(f"PDF encontrado: {diario['data']} - {diario['arquivo']}")
            
            return pdf_results
        else:
            log_message("API não encontrou resultados")
            return []
            
    except requests.exceptions.RequestException as e:
        log_message(f"Erro ao acessar API: {e}")
        return []
    except ValueError as e:
        log_message(f"Erro ao processar JSON da API: {e}")
        return []

def search_api_for_all_pdfs(term=None):
    """Busca TODOS os PDFs disponíveis na API, paginando até o final."""
    if term is None:
        term = config.SEARCH_TERM
    
    # Preparar o termo para URL (codificação)
    import urllib.parse
    encoded_term = urllib.parse.quote(term, safe='')
    
    all_pdfs = []
    page = 1
    total_encontrados = 0
    
    log_message(f"Iniciando busca completa na API para: {term}")
    
    while page <= config.API_MAX_PAGES:
        api_url = f"{config.API_BASE_URL}?busca={encoded_term}&pagina_atual={page}"
        log_message(f"Buscando página {page} da API...")
        
        try:
            response = requests.get(api_url, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            
            if 'diarios' in data and data['diarios']:
                resultados_pagina = len(data['diarios'])
                total_encontrados += resultados_pagina
                log_message(f"Página {page}: encontrados {resultados_pagina} resultados")
                
                # Processar os resultados da página atual
                for diario in data['diarios']:
                    pdf_info = {
                        'url': diario['arquivo'],
                        'data': diario['data'],
                        'paginas': diario['paginas']
                    }
                    all_pdfs.append(pdf_info)
                    log_message(f"PDF adicionado: {diario['data']} - {diario['arquivo']}")
                
                # Se tiver menos de 10 resultados, é a última página
                if resultados_pagina < 10:
                    log_message(f"Última página alcançada (página {page} com {resultados_pagina} resultados)")
                    break
                
                page += 1
            else:
                log_message(f"Nenhum resultado encontrado na página {page}")
                break
                
        except requests.exceptions.RequestException as e:
            log_message(f"Erro ao acessar API na página {page}: {e}")
            break
        except ValueError as e:
            log_message(f"Erro ao processar JSON da API na página {page}: {e}")
            break
    
    log_message(f"Busca completa finalizada. Total de PDFs encontrados: {len(all_pdfs)}")
    return all_pdfs

def find_pdf_url():
    """Busca o link do PDF da última edição do Diário Oficial usando a API primeiro, depois tenta scraping."""
    
    # Tentar usar a API primeiro (se configurado)
    if config.API_USE_FIRST:
        log_message("Tentando busca via API...")
        api_results = search_api_for_pdfs()
        
        if api_results:
            # Pegar o PDF mais recente (primeiro da lista)
            latest_pdf = api_results[0]
            log_message(f"Usando PDF mais recente da API: {latest_pdf['data']}")
            return latest_pdf['url']
        else:
            log_message("API não encontrou resultados, tentando scraping...")
    
    # Fallback para o método antigo de scraping
    base_url = config.DOC_URL
    max_days = config.MAX_DAYS_TO_CHECK
    
    # Tentar a data de hoje e retroceder até max_days dias (para cobrir fins de semana e feriados)
    for i in range(max_days):
        target_date = datetime.now() - timedelta(days=i)
        date_str = target_date.strftime("%d-%m-%Y")
        redirect_url = f"{base_url}/{date_str}/edicao-diaria"
        
        log_message(f"Tentando URL de redirecionamento para {target_date.strftime('%d/%m/%Y')}: {redirect_url}")
        
        try:
            # 1. Acessar a página de redirecionamento
            response = requests.get(redirect_url, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # 2. Procurar pelo link do PDF no HTML retornado
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # O link do PDF está em uma tag <meta http-equiv="refresh" content="0;url=...">
            meta_tag = soup.find('meta', attrs={'http-equiv': 'refresh'})
            
            if meta_tag and 'url' in meta_tag.get('content', ''):
                # Extrair o URL do atributo 'content'
                url_match = re.search(r'url=(.*)', meta_tag['content'])
                if url_match:
                    pdf_url = url_match.group(1)
                    
                    # O URL do PDF é absoluto e está no portal-api
                    if pdf_url.startswith('//'):
                        pdf_url = "https:" + pdf_url
                    elif pdf_url.startswith('/'):
                        pdf_url = "https://portal-api.campinas.sp.gov.br" + pdf_url
                        
                    log_message(f"Link do PDF encontrado (via meta refresh): {pdf_url}")
                    return pdf_url
            
        except requests.exceptions.RequestException as e:
            log_message(f"Erro ao acessar o URL {redirect_url}: {e}")
            continue
            
    log_message(f"Não foi possível encontrar o link da última edição do Diário Oficial nos últimos {max_days} dias.")
    return None

def get_pdf_filename(url, date_str=None):
    """Gera um nome de arquivo único para o PDF baseado na URL, data e nome original."""
    # Extrair nome original do arquivo da URL
    original_name = ""
    if url:
        try:
            # Extrair o nome do arquivo da URL (após a última barra)
            url_parts = url.split('/')
            if url_parts:
                original_filename = url_parts[-1]
                # Remover parâmetros de query string se houver
                original_name = original_filename.split('?')[0]
                # Remover extensão .pdf para usar como sufixo
                if original_name.lower().endswith('.pdf'):
                    original_name = original_name[:-4]
        except:
            original_name = ""
    
    # Processar a data da publicação
    if date_str:
        # Usar a data fornecida (formato DD/MM/YYYY)
        try:
            date_obj = datetime.strptime(date_str, "%d/%m/%Y")
            date_part = date_obj.strftime('%Y-%m-%d')
        except:
            # Se houver erro no parsing da data, usar data atual
            date_part = datetime.now().strftime('%Y-%m-%d')
    else:
        # Usar data atual como fallback
        date_part = datetime.now().strftime('%Y-%m-%d')
    
    # Construir o nome do arquivo com data da publicação e sufixo do nome original
    if original_name:
        # Se houver nome original, usar formato: YYYY-MM-DD_nome_original.pdf
        filename = f"{date_part}_{original_name}.pdf"
    else:
        # Se não houver nome original, usar formato padrão
        filename = f"{date_part}_diario_campinas.pdf"
    
    return filename

def download_pdf(url, date_str=None):
    """Baixa o arquivo PDF se ainda não existir."""
    # Gerar nome do arquivo baseado na data
    pdf_filename = get_pdf_filename(url, date_str)
    pdf_path = Path(config.PDF_PATH).parent / pdf_filename
    
    # Verificar se o arquivo já existe
    if pdf_path.exists():
        log_message(f"PDF já existe: {pdf_filename} - Pulando download")
        # Atualizar o caminho do PDF para o arquivo existente
        config.PDF_PATH = str(pdf_path)
        return True
    
    log_message(f"Baixando PDF de: {url}")
    try:
        response = requests.get(url, stream=True, timeout=config.PDF_DOWNLOAD_TIMEOUT)
        response.raise_for_status()
        with open(pdf_path, 'wb') as pdf_file:
            for chunk in response.iter_content(chunk_size=8192):
                pdf_file.write(chunk)
        log_message(f"PDF baixado com sucesso para: {pdf_path}")
        # Atualizar o caminho do PDF
        config.PDF_PATH = str(pdf_path)
        return True
    except requests.exceptions.RequestException as e:
        log_message(f"Erro ao baixar o PDF: {e}")
        return False

def download_all_pdfs(pdf_list):
    """Baixa todos os PDFs da lista fornecida."""
    log_message(f"Iniciando download de {len(pdf_list)} PDFs...")
    
    downloaded_pdfs = []
    failed_downloads = []
    
    for i, pdf_info in enumerate(pdf_list, 1):
        pdf_url = pdf_info['url']
        pdf_date = pdf_info['data']
        
        log_message(f"Baixando PDF {i}/{len(pdf_list)}: {pdf_date}")
        
        if download_pdf(pdf_url, pdf_date):
            # Obter o caminho do PDF baixado
            pdf_path = Path(config.PDF_PATH)
            pdf_info['local_path'] = str(pdf_path)
            downloaded_pdfs.append(pdf_info)
            log_message(f"PDF {i} baixado com sucesso: {pdf_path.name}")
        else:
            failed_downloads.append(pdf_info)
            log_message(f"Falha ao baixar PDF {i}: {pdf_date}")
    
    log_message(f"Download concluído. Sucesso: {len(downloaded_pdfs)}, Falhas: {len(failed_downloads)}")
    return downloaded_pdfs, failed_downloads

def process_all_pdfs(pdf_list):
    """Processa todos os PDFs da lista (extrai texto e busca termo) - agora com contagem de ocorrências."""
    log_message(f"Iniciando processamento de {len(pdf_list)} PDFs...")
    
    results = []
    total_occurrences = 0
    
    for i, pdf_info in enumerate(pdf_list, 1):
        pdf_path = pdf_info['local_path']
        pdf_date = pdf_info['data']
        pdf_url = pdf_info.get('url', None)  # URL original do PDF
        
        log_message(f"Processando PDF {i}/{len(pdf_list)}: {pdf_date}")
        
        # Atualizar o caminho do PDF atual
        config.PDF_PATH = pdf_path
        
        # Gerar caminho do arquivo de texto baseado no PDF
        pdf_path_obj = Path(pdf_path)
        text_filename = pdf_path_obj.stem + ".txt"
        text_path = pdf_path_obj.parent / text_filename
        config.TEXT_PATH = str(text_path)
        
        # Extrair texto do PDF
        if extract_text_from_pdf():
            # Buscar termo no texto extraído (agora encontra TODAS as ocorrências)
            term_found = search_term_in_text(pdf_date, pdf_url)
            
            # Contar quantas ocorrências foram encontradas neste PDF
            # A função search_term_in_text já loga o número de ocorrências
            
            result = {
                'pdf_path': pdf_path,
                'pdf_date': pdf_date,
                'text_path': config.TEXT_PATH,
                'term_found': term_found,
                'pdf_url': pdf_url
            }
            results.append(result)
            
            if term_found:
                log_message(f"Termo encontrado no PDF {i}: {pdf_date}")
            else:
                log_message(f"Termo NÃO encontrado no PDF {i}: {pdf_date}")
        else:
            log_message(f"Erro ao extrair texto do PDF {i}: {pdf_date}")
            result = {
                'pdf_path': pdf_path,
                'pdf_date': pdf_date,
                'text_path': None,
                'term_found': False,
                'error': 'Erro na extração de texto',
                'pdf_url': pdf_url
            }
            results.append(result)
    
    # Calcular estatísticas totais
    pdfs_with_term = sum(1 for r in results if r['term_found'])
    
    log_message(f"Processamento concluído. Total processado: {len(results)}")
    log_message(f"PDFs com termo encontrado: {pdfs_with_term}")
    log_message(f"PDFs sem termo: {len(results) - pdfs_with_term}")
    
    return results

def extract_text_from_pdf():
    """Extrai o texto do PDF usando pdftotext."""
    log_message(f"Extraindo texto de: {config.PDF_PATH}")
    try:
        # Gerar nome do arquivo de texto baseado no nome do PDF
        pdf_path = Path(config.PDF_PATH)
        text_filename = pdf_path.stem + ".txt"
        text_path = pdf_path.parent / text_filename
        
        # Usar o caminho completo para o pdftotext do poppler-utils
        poppler_path = Path(__file__).parent.parent / "tools" / "poppler-24.08.0" / "Library" / "bin" / "pdftotext.exe"
        if not poppler_path.exists():
            log_message(f"Erro: pdftotext.exe não encontrado em {poppler_path}")
            return False
            
        command = [str(poppler_path), "-enc", "UTF-8", str(config.PDF_PATH), str(text_path)]
        subprocess.run(command, check=True, capture_output=True)
        
        # Atualizar o caminho do texto
        config.TEXT_PATH = str(text_path)
        log_message(f"Texto extraído com sucesso para: {text_path}")
        return True
    except subprocess.CalledProcessError as e:
        log_message(f"Erro ao extrair texto do PDF com pdftotext: {e.stderr.decode()}")
        return False
    except FileNotFoundError:
        log_message("Erro: pdftotext não encontrado. Verifique a instalação do poppler-utils.")
        return False

def generate_diario_page_url(pdf_date):
    """Gera a URL da página do diário oficial baseada na data."""
    if not pdf_date:
        return 'URL da página não disponível'
    
    try:
        # Converter a data do formato DD/MM/YYYY para DD-MM-YYYY (formato da URL)
        if '/' in pdf_date:
            day, month, year = pdf_date.split('/')
            formatted_date = f"{day}-{month}-{year}"
        else:
            # Se já estiver no formato correto ou não for uma data válida
            formatted_date = pdf_date.replace('/', '-')
        
        # Construir a URL baseada no padrão do site da prefeitura
        page_url = f"{config.DOC_URL}/{formatted_date}/edicao-diaria"
        return page_url
    except Exception as e:
        log_message(f"Erro ao gerar URL da página para data {pdf_date}: {e}")
        return 'URL da página não disponível'

def extract_all_paragraphs_with_term(content, search_term, pdf_date, pdf_path, pdf_url=None):
    """Extrai TODAS as ocorrências do termo em parágrafos completos."""
    paragraphs_found = []
    
    # Criar regex para buscar o CNPJ com ou sem formatação
    cnpj_pattern = re.escape(search_term).replace(r'\.', r'\.?').replace(r'\/', r'\/?').replace(r'\-', r'\-?')
    
    # Encontrar TODAS as ocorrências do termo
    matches = list(re.finditer(cnpj_pattern, content, re.IGNORECASE))
    
    if not matches:
        return paragraphs_found
    
    log_message(f"Encontradas {len(matches)} ocorrências do termo '{search_term}'")
    
    # Gerar URL da página do diário
    page_url = generate_diario_page_url(pdf_date)
    
    for i, match in enumerate(matches, 1):
        match_start = match.start()
        match_text = match.group()
        
        # Tentar encontrar parágrafo com lógica EDITAL primeiro
        last_edital = content.rfind("EDITAL", 0, match_start)
        
        if last_edital != -1:
            # Encontrar fim do bloco EDITAL
            search_end_start = last_edital + 6
            next_edital = content.find("EDITAL", search_end_start)
            next_newline = content.find("\n\n", search_end_start)
            
            candidates = []
            if next_edital != -1: candidates.append(next_edital)
            if next_newline != -1: candidates.append(next_newline)
            
            if not candidates:
                paragraph_end = len(content)
            else:
                paragraph_end = min(candidates)
            
            # Verificar se a ocorrência está dentro do bloco
            if match_start < paragraph_end:
                paragraph_text = content[last_edital:paragraph_end].strip()
                paragraph_type = "EDITAL"
            else:
                # Fallback: contexto imediato
                p_start = content.rfind('\n\n', 0, match_start)
                p_start = 0 if p_start == -1 else p_start + 2
                p_end = content.find('\n\n', match_start)
                p_end = len(content) if p_end == -1 else p_end
                paragraph_text = content[p_start:p_end].strip()
                paragraph_type = "CONTEXTO"
        else:
            # Sem EDITAL: usar contexto imediato
            p_start = content.rfind('\n\n', 0, match_start)
            p_start = 0 if p_start == -1 else p_start + 2
            p_end = content.find('\n\n', match_start)
            p_end = len(content) if p_end == -1 else p_end
            paragraph_text = content[p_start:p_end].strip()
            paragraph_type = "CONTEXTO"
        
        # Obter nome do arquivo PDF
        pdf_filename = os.path.basename(pdf_path) if pdf_path else "arquivo_desconhecido.pdf"
        
        paragraph_info = {
            'occurrence_number': i,
            'total_occurrences': len(matches),
            'match_text': match_text,
            'paragraph_text': paragraph_text,
            'paragraph_type': paragraph_type,
            'pdf_date': pdf_date,
            'pdf_filename': pdf_filename,
            'pdf_url': pdf_url or 'URL não disponível',
            'page_url': page_url
        }
        
        paragraphs_found.append(paragraph_info)
        
        # Log do parágrafo encontrado
        log_message(f"--- {i}ª OCORRÊNCIA ({paragraph_type}) ---")
        log_message(paragraph_text[:200] + "..." if len(paragraph_text) > 200 else paragraph_text)
        log_message("---------------------------")
    
    return paragraphs_found

def search_term_in_text(pdf_date=None, pdf_url=None):
    """Busca o termo específico no texto extraído - agora encontra TODAS as ocorrências."""
    search_term = config.SEARCH_TERM
    log_message(f"Buscando o termo '{search_term}' no texto.")
    
    if not os.path.exists(config.TEXT_PATH):
        log_message("Erro: Arquivo de texto não encontrado para busca.")
        return False

    try:
        with open(config.TEXT_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Extrair TODAS as ocorrências do termo
            all_paragraphs = extract_all_paragraphs_with_term(
                content, search_term, pdf_date, config.PDF_PATH, pdf_url
            )
            
            if all_paragraphs:
                log_message(f"SUCESSO: Encontradas {len(all_paragraphs)} ocorrências do termo '{search_term}'")
                
                # Salvar todas as ocorrências em arquivo
                extracted_file = config.LOGS_DIR / "extracted_paragraphs.txt"
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                with open(extracted_file, "a", encoding="utf-8") as out:
                    out.write(f"[{timestamp}] Termo: {search_term}\n")
                    out.write(f"Data da Publicação: {pdf_date if pdf_date else 'Não disponível'}\n")
                    out.write(f"Arquivo: {all_paragraphs[0]['pdf_filename']}\n")
                    out.write(f"Total de ocorrências neste PDF: {len(all_paragraphs)}\n")
                    out.write("=" * 60 + "\n\n")
                    
                    for paragraph_info in all_paragraphs:
                        out.write(f"OCORRÊNCIA {paragraph_info['occurrence_number']}/{paragraph_info['total_occurrences']} ({paragraph_info['paragraph_type']})\n")
                        out.write(f"Texto encontrado: {paragraph_info['match_text']}\n")
                        out.write(f"Parágrafo completo:\n{paragraph_info['paragraph_text']}\n")
                        out.write(f"Link da página: {paragraph_info['page_url']}\n")
                        out.write(f"URL do PDF: {paragraph_info['pdf_url']}\n")
                        out.write("-" * 40 + "\n\n")
                    
                    out.write("\n")  # Espaço extra entre diferentes PDFs
                    
                log_message(f"Todas as ocorrências salvas em: {extracted_file}")
                return True
            else:
                log_message(f"NÃO ENCONTRADO: O termo '{search_term}' NÃO foi encontrado no Diário Oficial.")
                return False
                
    except Exception as e:
        log_message(f"Erro durante a busca do termo: {e}")
        return False

def cleanup():
    """Remove os arquivos temporários, respeitando a configuração KEEP_TEXT_FILES."""
    # Sempre remover PDFs (são temporários)
    if os.path.exists(config.PDF_PATH):
        os.remove(config.PDF_PATH)
        log_message(f"Arquivo PDF temporário removido: {config.PDF_PATH}")
    
    # Remover arquivos de texto apenas se KEEP_TEXT_FILES for False
    if not config.KEEP_TEXT_FILES and os.path.exists(config.TEXT_PATH):
        os.remove(config.TEXT_PATH)
        log_message(f"Arquivo de texto temporário removido: {config.TEXT_PATH}")
    elif config.KEEP_TEXT_FILES and os.path.exists(config.TEXT_PATH):
        log_message(f"Arquivo de texto mantido (config KEEP_TEXT_FILES=True): {config.TEXT_PATH}")

def cleanup_text_files():
    """Remove apenas os arquivos de texto temporários, mantendo os PDFs."""
    if not config.KEEP_TEXT_FILES and os.path.exists(config.TEXT_PATH):
        os.remove(config.TEXT_PATH)
        log_message(f"Arquivo de texto temporário removido: {config.TEXT_PATH}")
    elif config.KEEP_TEXT_FILES and os.path.exists(config.TEXT_PATH):
        log_message(f"Arquivo de texto mantido (config KEEP_TEXT_FILES=True): {config.TEXT_PATH}")

def main_task():
    """Função principal a ser executada diariamente com novo fluxo de download e processamento."""
    log_message("--- Início da execução diária do monitoramento do DOC Campinas ---")
    
    try:
        # Verificar se deve usar o novo fluxo de download completo
        if config.API_DOWNLOAD_ALL and config.API_USE_FIRST:
            log_message("Usando novo fluxo: download de todos os PDFs primeiro, depois processamento")
            
            # 1. Buscar TODOS os PDFs disponíveis na API
            all_pdfs = search_api_for_all_pdfs()
            
            if all_pdfs:
                log_message(f"Encontrados {len(all_pdfs)} PDFs para processar")
                
                # 2. Baixar todos os PDFs
                downloaded_pdfs, failed_downloads = download_all_pdfs(all_pdfs)
                
                if downloaded_pdfs:
                    log_message(f"Download concluído. {len(downloaded_pdfs)} PDFs baixados com sucesso")
                    
                    # 3. Processar todos os PDFs baixados
                    if config.PROCESS_ALL_DOWNLOADED:
                        results = process_all_pdfs(downloaded_pdfs)
                        
                        # Resumo dos resultados
                        total_processados = len(results)
                        encontrados = sum(1 for r in results if r['term_found'])
                        
                        log_message(f"=== RESUMO DO PROCESSAMENTO ===")
                        log_message(f"Total de PDFs processados: {total_processados}")
                        log_message(f"PDFs com termo encontrado: {encontrados}")
                        log_message(f"PDFs sem termo: {total_processados - encontrados}")
                        
                        # Ler o arquivo de parágrafos extraídos para contar total de ocorrências
                        extracted_file = config.LOGS_DIR / "extracted_paragraphs.txt"
                        if extracted_file.exists():
                            with open(extracted_file, 'r', encoding='utf-8') as f:
                                content = f.read()
                                # Contar quantas vezes aparece "OCORRÊNCIA" no arquivo
                                total_occurrences = content.count("OCORRÊNCIA")
                                if total_occurrences > 0:
                                    log_message(f"Total de ocorrências do termo encontradas: {total_occurrences}")
                        
                        if encontrados > 0:
                            log_message("Termo encontrado nos seguintes PDFs:")
                            for result in results:
                                if result['term_found']:
                                    log_message(f"  - {result['pdf_date']} ({os.path.basename(result['pdf_path'])})")
                        
                        log_message("================================")
                        
                        # Informar onde estão todas as ocorrências salvas
                        log_message(f"Todas as ocorrências foram salvas em: {extracted_file}")
                    
                if failed_downloads:
                    log_message(f"Atenção: {len(failed_downloads)} PDFs não puderam ser baixados")
            
            else:
                log_message("Nenhum PDF encontrado na API, tentando scraping...")
                # Fallback para o método antigo de scraping
                pdf_url = find_pdf_url()
                if pdf_url:
                    if download_pdf(pdf_url):
                        if extract_text_from_pdf():
                            search_term_in_text("Data não disponível via scraping", pdf_url)
                else:
                    log_message("Nenhum PDF encontrado para processar")
        
        else:
            log_message("Usando fluxo tradicional: processar PDF mais recente")
            # Fluxo tradicional: apenas o PDF mais recente
            api_results = search_api_for_pdfs()
            
            if api_results:
                # Pegar o PDF mais recente (primeiro da lista)
                latest_pdf = api_results[0]
                pdf_url = latest_pdf['url']
                pdf_date = latest_pdf['data']  # Formato DD/MM/YYYY
                log_message(f"Usando PDF mais recente da API: {pdf_date}")
                
                if download_pdf(pdf_url, pdf_date):
                    if extract_text_from_pdf():
                        search_term_in_text(pdf_date, pdf_url)
            else:
                log_message("API não encontrou resultados, tentando scraping...")
                # Fallback para o método antigo de scraping
                pdf_url = find_pdf_url()
                if pdf_url:
                    if download_pdf(pdf_url):
                        if extract_text_from_pdf():
                            search_term_in_text("Data não disponível via scraping")
                else:
                    log_message("Nenhum PDF encontrado para processar")
    
    except Exception as e:
        log_message(f"Erro durante a execução: {e}")
        
    finally:
        # Limpar arquivos temporários, respeitando a configuração KEEP_TEXT_FILES
        cleanup()
        log_message("--- Fim da execução diária do monitoramento do DOC Campinas ---")

if __name__ == "__main__":
    main_task()
