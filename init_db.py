#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurar encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'

try:
    from app import app, db
    
    with app.app_context():
        # Criar todas as tabelas
        db.create_all()
        print('✅ Tabelas criadas com sucesso!')
        
        # Verificar se as tabelas foram criadas
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        
        print(f'📋 Tabelas criadas: {len(tables)}')
        for table in tables:
            print(f'  - {table}')
            
except Exception as e:
    print(f'❌ Erro ao criar tabelas: {str(e)}')
    sys.exit(1)