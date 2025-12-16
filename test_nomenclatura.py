#!/usr/bin/env python3
"""
Script de teste para verificar a nova nomenclatura de arquivos PDF
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório config ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from src.search import get_pdf_filename

def test_nomenclatura():
    """Testa a função get_pdf_filename com diferentes cenários."""
    
    print("=== Testando nova nomenclatura de arquivos PDF ===\n")
    
    # Teste 1: URL com nome original e data
    url1 = "https://portal-api.campinas.sp.gov.br/diariooficial/2024/12/DIO_CAMPINAS_2024_12_09_EDICAO_1234.pdf"
    date1 = "09/12/2024"
    resultado1 = get_pdf_filename(url1, date1)
    print(f"Teste 1 - URL com nome original:")
    print(f"URL: {url1}")
    print(f"Data: {date1}")
    print(f"Resultado: {resultado1}")
    print(f"Esperado: 2024-12-09_DIO_CAMPINAS_2024_12_09_EDICAO_1234.pdf")
    print()
    
    # Teste 2: URL com query string
    url2 = "https://portal-api.campinas.sp.gov.br/diariooficial/2024/12/diario_09_12_2024.pdf?token=abc123"
    date2 = "09/12/2024"
    resultado2 = get_pdf_filename(url2, date2)
    print(f"Teste 2 - URL com query string:")
    print(f"URL: {url2}")
    print(f"Data: {date2}")
    print(f"Resultado: {resultado2}")
    print(f"Esperado: 2024-12-09_diario_09_12_2024.pdf")
    print()
    
    # Teste 3: URL simples
    url3 = "https://portal-api.campinas.sp.gov.br/diariooficial/edicao_123.pdf"
    date3 = "08/12/2024"
    resultado3 = get_pdf_filename(url3, date3)
    print(f"Teste 3 - URL simples:")
    print(f"URL: {url3}")
    print(f"Data: {date3}")
    print(f"Resultado: {resultado3}")
    print(f"Esperado: 2024-12-08_edicao_123.pdf")
    print()
    
    # Teste 4: Sem URL (fallback)
    url4 = None
    date4 = "07/12/2024"
    resultado4 = get_pdf_filename(url4, date4)
    print(f"Teste 4 - Sem URL:")
    print(f"URL: {url4}")
    print(f"Data: {date4}")
    print(f"Resultado: {resultado4}")
    print(f"Esperado: 2024-12-07_diario_campinas.pdf")
    print()
    
    # Teste 5: Data inválida
    url5 = "https://portal-api.campinas.sp.gov.br/diariooficial/teste.pdf"
    date5 = "data_invalida"
    resultado5 = get_pdf_filename(url5, date5)
    print(f"Teste 5 - Data inválida:")
    print(f"URL: {url5}")
    print(f"Data: {date5}")
    print(f"Resultado: {resultado5}")
    print(f"Esperado: data_atual_teste_diario_campinas.pdf")
    print()
    
    # Teste 6: URL com caracteres especiais
    url6 = "https://portal-api.campinas.sp.gov.br/diariooficial/DIÁRIO_CAMPINAS_2024_COMPLETO.pdf"
    date6 = "06/12/2024"
    resultado6 = get_pdf_filename(url6, date6)
    print(f"Teste 6 - URL com caracteres especiais:")
    print(f"URL: {url6}")
    print(f"Data: {date6}")
    print(f"Resultado: {resultado6}")
    print(f"Esperado: 2024-12-06_DIÁRIO_CAMPINAS_2024_COMPLETO.pdf")
    print()

if __name__ == "__main__":
    test_nomenclatura()
