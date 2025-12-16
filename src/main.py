#!/usr/bin/env python3
"""
Diário Oficial Monitor - Campinas SP
Script principal para monitoramento automatizado
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório config ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import config
from src.search import main_task

def main():
    """Função principal do monitoramento - agora usa o fluxo completo da main_task"""
    # Chamar a função main_task que contém toda a lógica atualizada
    main_task()

if __name__ == "__main__":
    main()
