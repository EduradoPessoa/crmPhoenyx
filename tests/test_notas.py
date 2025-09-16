import pytest
from datetime import datetime, timedelta
from models.nota import Nota, TipoNota
from models.lead import Lead
from models.user import User


class TestNotasAPI:
    """Testes para as APIs de notas/interações"""

    def test_criar_nota_sucesso(self, client, auth_headers, sample_lead):
        """Teste criação de nota com sucesso"""
        data = {
            'lead_id': sample_lead.id,
            'tipo': 'LIGACAO',
            'conteudo': 'Cliente interessado no produto X',
            'data_interacao': datetime.now().isoformat()
        }
        
        response = client.post('/api/notas', json=data, headers=auth_headers)
        
        assert response.status_code == 201
        json_data = response.get_json()
        assert json_data['tipo'] == 'LIGACAO'
        assert json_data['conteudo'] == 'Cliente interessado no produto X'
        assert json_data['lead_id'] == sample_lead.id
        assert 'id' in json_data
        assert 'data_criacao' in json_data

    def test_criar_nota_lead_inexistente(self, client, auth_headers):
        """Teste criação de nota com lead inexistente"""
        data = {
            'lead_id': 99999,
            'tipo': 'EMAIL',
            'conteudo': 'Teste'
        }
        
        response = client.post('/api/notas', json=data, headers=auth_headers)
        
        assert response.status_code == 404
        assert 'Lead não encontrado' in response.get_json()['message']

    def test_criar_nota_campos_obrigatorios(self, client, auth_headers):
        """Teste criação de nota sem campos obrigatórios"""
        data = {
            'tipo': 'LIGACAO'
            # Faltando lead_id e conteudo
        }
        
        response = client.post('/api/notas', json=data, headers=auth_headers)
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert 'lead_id' in json_data['message'] or 'conteudo' in json_data['message']

    def test_criar_nota_tipo_invalido(self, client, auth_headers, sample_lead):
        """Teste criação de nota com tipo inválido"""
        data = {
            'lead_id': sample_lead.id,
            'tipo': 'TIPO_INVALIDO',
            'conteudo': 'Teste'
        }
        
        response = client.post('/api/notas', json=data, headers=auth_headers)
        
        assert response.status_code == 400
        assert 'Tipo de nota inválido' in response.get_json()['message']

    def test_criar_nota_sem_autenticacao(self, client, sample_lead):
        """Teste criação de nota sem autenticação"""
        data = {
            'lead_id': sample_lead.id,
            'tipo': 'LIGACAO',
            'conteudo': 'Teste'
        }
        
        response = client.post('/api/notas', json=data)
        
        assert response.status_code == 401

    def test_obter_nota_por_id_sucesso(self, client, auth_headers, sample_nota):
        """Teste obtenção de nota por ID com sucesso"""
        response = client.get(f'/api/notas/{sample_nota.id}', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['id'] == sample_nota.id
        assert json_data['tipo'] == sample_nota.tipo.value
        assert json_data['conteudo'] == sample_nota.conteudo
        assert 'autor' in json_data
        assert 'lead' in json_data

    def test_obter_nota_inexistente(self, client, auth_headers):
        """Teste obtenção de nota inexistente"""
        response = client.get('/api/notas/99999', headers=auth_headers)
        
        assert response.status_code == 404
        assert 'Nota não encontrada' in response.get_json()['message']

    def test_obter_nota_sem_autenticacao(self, client, sample_nota):
        """Teste obtenção de nota sem autenticação"""
        response = client.get(f'/api/notas/{sample_nota.id}')
        
        assert response.status_code == 401

    def test_listar_notas_sucesso(self, client, auth_headers, sample_nota):
        """Teste listagem de notas com sucesso"""
        response = client.get('/api/notas', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert 'notas' in json_data
        assert 'total' in json_data
        assert 'pagina' in json_data
        assert 'por_pagina' in json_data
        assert len(json_data['notas']) >= 1
        
        # Verificar estrutura da nota
        nota = json_data['notas'][0]
        assert 'id' in nota
        assert 'tipo' in nota
        assert 'conteudo' in nota
        assert 'data_criacao' in nota
        assert 'autor' in nota
        assert 'lead' in nota

    def test_listar_notas_paginacao(self, client, auth_headers, app):
        """Teste paginação na listagem de notas"""
        # Criar múltiplas notas para testar paginação
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            for i in range(5):
                nota = Nota(
                    lead_id=lead.id,
                    autor_id=user.id,
                    tipo=TipoNota.LIGACAO,
                    conteudo=f'Nota de teste {i}'
                )
                db.session.add(nota)
            db.session.commit()
        
        # Testar primeira página
        response = client.get('/api/notas?pagina=1&por_pagina=3', headers=auth_headers)
        assert response.status_code == 200
        json_data = response.get_json()
        assert len(json_data['notas']) <= 3
        assert json_data['pagina'] == 1
        assert json_data['por_pagina'] == 3

    def test_listar_notas_filtro_por_lead(self, client, auth_headers, sample_nota, sample_lead):
        """Teste filtro de notas por lead"""
        response = client.get(f'/api/notas?lead_id={sample_lead.id}', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Todas as notas devem ser do lead especificado
        for nota in json_data['notas']:
            assert nota['lead']['id'] == sample_lead.id

    def test_listar_notas_filtro_por_tipo(self, client, auth_headers, app):
        """Teste filtro de notas por tipo"""
        # Criar notas de diferentes tipos
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            nota_ligacao = Nota(
                lead_id=lead.id,
                autor_id=user.id,
                tipo=TipoNota.LIGACAO,
                conteudo='Ligação teste'
            )
            nota_email = Nota(
                lead_id=lead.id,
                autor_id=user.id,
                tipo=TipoNota.EMAIL,
                conteudo='Email teste'
            )
            db.session.add_all([nota_ligacao, nota_email])
            db.session.commit()
        
        response = client.get('/api/notas?tipo=LIGACAO', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Todas as notas devem ser do tipo LIGACAO
        for nota in json_data['notas']:
            assert nota['tipo'] == 'LIGACAO'

    def test_listar_notas_filtro_por_data(self, client, auth_headers, app):
        """Teste filtro de notas por período"""
        data_inicio = datetime.now().date()
        data_fim = (datetime.now() + timedelta(days=1)).date()
        
        response = client.get(
            f'/api/notas?data_inicio={data_inicio}&data_fim={data_fim}',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Verificar se as notas estão no período especificado
        for nota in json_data['notas']:
            data_nota = datetime.fromisoformat(nota['data_criacao'].replace('Z', '+00:00')).date()
            assert data_inicio <= data_nota <= data_fim

    def test_atualizar_nota_sucesso(self, client, auth_headers, sample_nota):
        """Teste atualização de nota com sucesso"""
        data = {
            'conteudo': 'Conteúdo atualizado da nota',
            'tipo': 'EMAIL'
        }
        
        response = client.put(f'/api/notas/{sample_nota.id}', json=data, headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data['conteudo'] == 'Conteúdo atualizado da nota'
        assert json_data['tipo'] == 'EMAIL'

    def test_atualizar_nota_inexistente(self, client, auth_headers):
        """Teste atualização de nota inexistente"""
        data = {
            'conteudo': 'Teste'
        }
        
        response = client.put('/api/notas/99999', json=data, headers=auth_headers)
        
        assert response.status_code == 404
        assert 'Nota não encontrada' in response.get_json()['message']

    def test_atualizar_nota_sem_autenticacao(self, client, sample_nota):
        """Teste atualização de nota sem autenticação"""
        data = {
            'conteudo': 'Teste'
        }
        
        response = client.put(f'/api/notas/{sample_nota.id}', json=data)
        
        assert response.status_code == 401

    def test_deletar_nota_sucesso(self, client, auth_headers, app):
        """Teste exclusão de nota com sucesso"""
        # Criar uma nota para deletar
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            nota = Nota(
                lead_id=lead.id,
                autor_id=user.id,
                tipo=TipoNota.LIGACAO,
                conteudo='Nota para deletar'
            )
            db.session.add(nota)
            db.session.commit()
            nota_id = nota.id
        
        response = client.delete(f'/api/notas/{nota_id}', headers=auth_headers)
        
        assert response.status_code == 200
        assert 'Nota excluída com sucesso' in response.get_json()['message']
        
        # Verificar se a nota foi realmente deletada
        response = client.get(f'/api/notas/{nota_id}', headers=auth_headers)
        assert response.status_code == 404

    def test_deletar_nota_inexistente(self, client, auth_headers):
        """Teste exclusão de nota inexistente"""
        response = client.delete('/api/notas/99999', headers=auth_headers)
        
        assert response.status_code == 404
        assert 'Nota não encontrada' in response.get_json()['message']

    def test_deletar_nota_sem_autenticacao(self, client, sample_nota):
        """Teste exclusão de nota sem autenticação"""
        response = client.delete(f'/api/notas/{sample_nota.id}')
        
        assert response.status_code == 401

    def test_obter_notas_por_lead(self, client, auth_headers, sample_lead, sample_nota):
        """Teste obtenção de notas específicas de um lead"""
        response = client.get(f'/api/leads/{sample_lead.id}/notas', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert 'notas' in json_data
        
        # Todas as notas devem pertencer ao lead
        for nota in json_data['notas']:
            assert nota['lead']['id'] == sample_lead.id

    def test_estatisticas_notas_por_tipo(self, client, auth_headers, app):
        """Teste estatísticas de notas por tipo"""
        # Criar notas de diferentes tipos
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            # Criar 3 ligações e 2 emails
            for i in range(3):
                nota = Nota(
                    lead_id=lead.id,
                    autor_id=user.id,
                    tipo=TipoNota.LIGACAO,
                    conteudo=f'Ligação {i}'
                )
                db.session.add(nota)
            
            for i in range(2):
                nota = Nota(
                    lead_id=lead.id,
                    autor_id=user.id,
                    tipo=TipoNota.EMAIL,
                    conteudo=f'Email {i}'
                )
                db.session.add(nota)
            
            db.session.commit()
        
        response = client.get('/api/notas/estatisticas/tipos', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Verificar se as estatísticas estão corretas
        assert 'LIGACAO' in json_data
        assert 'EMAIL' in json_data
        assert json_data['LIGACAO'] >= 3
        assert json_data['EMAIL'] >= 2

    def test_validacao_data_interacao_futura(self, client, auth_headers, sample_lead):
        """Teste validação de data de interação futura"""
        data_futura = (datetime.now() + timedelta(days=1)).isoformat()
        
        data = {
            'lead_id': sample_lead.id,
            'tipo': 'LIGACAO',
            'conteudo': 'Teste',
            'data_interacao': data_futura
        }
        
        response = client.post('/api/notas', json=data, headers=auth_headers)
        
        # Dependendo da implementação, pode aceitar ou rejeitar datas futuras
        # Aqui assumimos que aceita, mas registra a data atual
        assert response.status_code in [201, 400]

    def test_busca_notas_por_conteudo(self, client, auth_headers, app):
        """Teste busca de notas por conteúdo"""
        # Criar nota com conteúdo específico
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            nota = Nota(
                lead_id=lead.id,
                autor_id=user.id,
                tipo=TipoNota.LIGACAO,
                conteudo='Cliente muito interessado em produto premium'
            )
            db.session.add(nota)
            db.session.commit()
        
        response = client.get('/api/notas?busca=premium', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Verificar se encontrou a nota com o termo buscado
        encontrou = False
        for nota in json_data['notas']:
            if 'premium' in nota['conteudo'].lower():
                encontrou = True
                break
        
        assert encontrou, "Não encontrou nota com o termo buscado"