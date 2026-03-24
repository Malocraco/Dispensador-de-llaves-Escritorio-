#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bootstrap principal de la aplicación GUI.
Delegamos en src.app.gui.main_window para mantener la interfaz separada.
"""
import sys
import io

# Configurar UTF-8 para stdout/stderr (evita errores con emojis en Windows)
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from src.app.gui.main_window import main


if __name__ == "__main__":
    main()
