import unittest
import sys
import os
from pathlib import Path

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.search import (
    log_message, 
    find_pdf_url, 
    download_pdf, 
    extract_text_from_pdf, 
    search_term_in_text, 
    cleanup,
    search_api_for_pdfs
)

class TestDiarioOficialMonitor(unittest.TestCase):
    
    def setUp(self):
        """Configuração antes de cada teste"""
        self.test_search_term = "00.027.619/0001-90"
        self.test_pdf_url = "https://example.com/test.pdf"
    
    def test_log_message(self):
        """Testa a função de logging"""
        # Esta função apenas testa se a função não gera erros
        try:
            log_message("Teste de mensagem de log")
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"log_message falhou: {e}")
    
    def test_search_api_for_pdfs_invalid_term(self):
        """Testa busca na API com termo inválido"""
        # Testar com um termo que provavelmente não retornará resultados
        result = search_api_for_pdfs("xyz123abc456def789ghi000")
        self.assertIsInstance(result, list)
        # A API pode retornar resultados para termos inesperados, então apenas verificamos o tipo
    
    def test_search_api_for_pdfs_format(self):
        """Testa se a função da API retorna uma lista"""
        # Testar com o termo padrão (pode ou não retornar resultados)
        result = search_api_for_pdfs()
        self.assertIsInstance(result, list)
        # Se houver resultados, verificar a estrutura
        if result:
            for item in result:
                self.assertIn('url', item)
                self.assertIn('data', item)
                self.assertIn('paginas', item)
    
    def test_find_pdf_url_format(self):
        """Testa se a função find_pdf_url retorna uma string ou None"""
        # Como depende de conexão externa, apenas verificamos o tipo de retorno
        result = find_pdf_url()
        self.assertTrue(isinstance(result, str) or result is None)
    
    def test_download_pdf_invalid_url(self):
        """Testa download com URL inválido"""
        result = download_pdf("https://url_invalida_que_nao_existe.com/test.pdf")
        self.assertFalse(result)
    
    def test_extract_text_from_pdf_without_file(self):
        """Testa extração de texto quando o PDF não existe"""
        # Testar com caminho inválido (arquivo PDF não existe)
        result = extract_text_from_pdf()
        # A função deve lidar com arquivo não encontrado
        self.assertFalse(result)
    
    def test_search_term_in_text_without_file(self):
        """Testa busca quando o arquivo de texto não existe"""
        result = search_term_in_text()
        self.assertFalse(result)
    
    def test_cleanup_without_files(self):
        """Testa limpeza quando não há arquivos para remover"""
        try:
            cleanup()
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"cleanup falhou: {e}")

if __name__ == '__main__':
    unittest.main()
