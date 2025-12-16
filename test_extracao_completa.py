#!/usr/bin/env python3
"""
Teste para verificar a extração de TODAS as ocorrências do termo em parágrafos
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório config ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from src.search import extract_all_paragraphs_with_term, log_message
from config import config

def test_extracao_completa():
    """Testa a extração de múltiplas ocorrências do termo."""
    
    print("=== Testando Extração de Todas as Ocorrências ===\n")
    
    # Texto de teste com múltiplas ocorrências do CNPJ
    texto_teste = """
EDITAL DE CONVOCAÇÃO

EDITAL DE LICITAÇÃO 001/2024

A empresa CONSTRUTORA ABC LTDA, CNPJ 00.027.619/0001-90, está convocada para 
participar do processo licitatório. A referida empresa com CNPJ 00.027.619/0001-90 
deve apresentar sua proposta até a data limite.

EDITAL DE CHAMAMENTO

Outras empresas também foram convocadas, mas o CNPJ 00.027.619/0001-90 é o 
principal interessado neste processo. O documento 00.027.619/0001-90 deve ser 
protocolado no setor responsável.

EDITAL DE NOTIFICAÇÃO

Por favor, entrar em contato com o setor de licitações.
"""
    
    # Termo de teste (CNPJ)
    termo_teste = "00.027.619/0001-90"
    
    print(f"Texto de teste com múltiplas ocorrências do CNPJ: {termo_teste}")
    print(f"Quantidade de vezes que o CNPJ aparece no texto: {texto_teste.count(termo_teste)}")
    print()
    
    # Testar a extração de todas as ocorrências
    paragrafos_encontrados = extract_all_paragraphs_with_term(
        content=texto_teste,
        search_term=termo_teste,
        pdf_date="09/12/2024",
        pdf_path="teste_diario_2024-12-09.pdf",
        pdf_url="https://exemplo.com/diario.pdf"
    )
    
    print(f"\nResultado da extração:")
    print(f"Total de ocorrências encontradas: {len(paragrafos_encontrados)}")
    print()
    
    if paragrafos_encontrados:
        for i, paragrafo in enumerate(paragrafos_encontrados, 1):
            print(f"Ocorrência {i}:")
            print(f"  - Tipo: {paragrafo['paragraph_type']}")
            print(f"  - Texto encontrado: '{paragrafo['match_text']}'")
            print(f"  - Parágrafo: {paragrafo['paragraph_text'][:100]}...")
            print()
    
    # Verificar se encontrou todas as ocorrências esperadas
    ocorrencias_esperadas = texto_teste.count(termo_teste)
    if len(paragrafos_encontrados) == ocorrencias_esperadas:
        print("✅ SUCESSO: Todas as ocorrências foram encontradas!")
    else:
        print(f"❌ ERRO: Esperava encontrar {ocorrencias_esperadas} ocorrências, mas encontrou {len(paragrafos_encontrados)}")
    
    print("\n=== Teste concluído ===")

if __name__ == "__main__":
    test_extracao_completa()
