import pytest
import json
from models import Agendamento, Lead, User, db
from datetime import datetime, timedelta

class TestAgendamentos:
    """Testes para as APIs de agendamentos."""
    
    def test_create_agendamento_success(self, client, auth_headers, sample_user, sample_lead):
        """Teste de criação de agendamento com dados válidos."""
        data_futura = datetime.now() + timedelta(days=1)
        agendamento_data = {
            'titulo': 'Reunião de Vendas',
            'descricao': 'Apresentação da proposta comercial',
            'data_hora': data_futura.isoformat(),
            'duracao': 60,
            'tipo': 'reuniao',
            'lead_id': sample_lead.id,
            'responsavel_id': sample_user.id
        }
        
        response = client.post('/agendamentos', 
                             json=agendamento_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['titulo'] == 'Reunião de Vendas'
        assert data['descricao'] == 'Apresentação da proposta comercial'
        assert data['duracao'] == 60
        assert data['tipo'] == 'reuniao'
        assert data['status'] == 'agendado'  # Status padrão
        assert data['lead_id'] == sample_lead.id
        assert data['responsavel_id'] == sample_user.id
        assert 'id' in data
        assert 'data_criacao' in data
    
    def test_create_agendamento_missing_required_fields(self, client, auth_headers):
        """Teste de criação de agendamento com campos obrigatórios ausentes."""
        # Sem título
        response = client.post('/agendamentos', 
                             json={'data_hora': datetime.now().isoformat()}, 
                             headers=auth_headers)
        assert response.status_code == 400
        
        # Sem data_hora
        response = client.post('/agendamentos', 
                             json={'titulo': 'Teste'}, 
                             headers=auth_headers)
        assert response.status_code == 400
    
    def test_create_agendamento_past_date(self, client, auth_headers, sample_lead):
        """Teste de criação de agendamento com data no passado."""
        data_passada = datetime.now() - timedelta(days=1)
        agendamento_data = {
            'titulo': 'Reunião',
            'data_hora': data_passada.isoformat(),
            'lead_id': sample_lead.id
        }
        
        response = client.post('/agendamentos', 
                             json=agendamento_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'passado' in data['error'].lower()
    
    def test_create_agendamento_invalid_tipo(self, client, auth_headers, sample_lead):
        """Teste de criação de agendamento com tipo inválido."""
        data_futura = datetime.now() + timedelta(days=1)
        agendamento_data = {
            'titulo': 'Reunião',
            'data_hora': data_futura.isoformat(),
            'tipo': 'tipo_invalido',
            'lead_id': sample_lead.id
        }
        
        response = client.post('/agendamentos', 
                             json=agendamento_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_agendamento_invalid_lead(self, client, auth_headers):
        """Teste de criação de agendamento com lead inexistente."""
        data_futura = datetime.now() + timedelta(days=1)
        agendamento_data = {
            'titulo': 'Reunião',
            'data_hora': data_futura.isoformat(),
            'lead_id': 99999  # Lead inexistente
        }
        
        response = client.post('/agendamentos', 
                             json=agendamento_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_agendamento_unauthorized(self, client):
        """Teste de criação de agendamento sem autenticação."""
        agendamento_data = {
            'titulo': 'Reunião',
            'data_hora': datetime.now().isoformat()
        }
        
        response = client.post('/agendamentos', json=agendamento_data)
        assert response.status_code == 401
    
    def test_get_agendamento_by_id_success(self, client, auth_headers, sample_agendamento):
        """Teste de obtenção de agendamento por ID com sucesso."""
        response = client.get(f'/agendamentos/{sample_agendamento.id}', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == sample_agendamento.id
        assert data['titulo'] == sample_agendamento.titulo
        assert data['descricao'] == sample_agendamento.descricao
        assert data['duracao'] == sample_agendamento.duracao
        assert data['tipo'] == sample_agendamento.tipo
        assert data['status'] == sample_agendamento.status
        assert data['lead_id'] == sample_agendamento.lead_id
        assert data['responsavel_id'] == sample_agendamento.responsavel_id
    
    def test_get_agendamento_by_id_not_found(self, client, auth_headers):
        """Teste de obtenção de agendamento por ID inexistente."""
        response = client.get('/agendamentos/99999', headers=auth_headers)
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
        assert 'não encontrado' in data['error'].lower()
    
    def test_list_agendamentos_success(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de listagem de agendamentos."""
        with app.app_context():
            # Cria alguns agendamentos para teste
            for i in range(3):
                data_futura = datetime.now() + timedelta(days=i+1)
                agendamento = Agendamento(
                    titulo=f'Agendamento {i+1}',
                    descricao=f'Descrição {i+1}',
                    data_hora=data_futura,
                    duracao=60,
                    tipo='reuniao',
                    lead_id=sample_lead.id,
                    responsavel_id=sample_user.id
                )
                db.session.add(agendamento)
            db.session.commit()
            
            response = client.get('/agendamentos', headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert isinstance(data, list)
            assert len(data) >= 3  # Pelo menos os 3 criados
    
    def test_list_agendamentos_filter_by_status(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de listagem de agendamentos filtrada por status."""
        with app.app_context():
            # Cria agendamentos com diferentes status
            data_futura = datetime.now() + timedelta(days=1)
            agendamento1 = Agendamento(
                titulo='Agendamento 1',
                data_hora=data_futura,
                status='agendado',
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            agendamento2 = Agendamento(
                titulo='Agendamento 2',
                data_hora=data_futura,
                status='realizado',
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            db.session.add(agendamento1)
            db.session.add(agendamento2)
            db.session.commit()
            
            response = client.get('/agendamentos?status=agendado', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            for agendamento in data:
                assert agendamento['status'] == 'agendado'
    
    def test_list_agendamentos_filter_by_tipo(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de listagem de agendamentos filtrada por tipo."""
        with app.app_context():
            data_futura = datetime.now() + timedelta(days=1)
            agendamento = Agendamento(
                titulo='Ligação',
                data_hora=data_futura,
                tipo='ligacao',
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            db.session.add(agendamento)
            db.session.commit()
            
            response = client.get('/agendamentos?tipo=ligacao', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            for agendamento in data:
                assert agendamento['tipo'] == 'ligacao'
    
    def test_list_agendamentos_filter_by_date_range(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de listagem de agendamentos filtrada por período."""
        with app.app_context():
            # Cria agendamentos em datas diferentes
            data1 = datetime.now() + timedelta(days=1)
            data2 = datetime.now() + timedelta(days=5)
            data3 = datetime.now() + timedelta(days=10)
            
            for i, data in enumerate([data1, data2, data3], 1):
                agendamento = Agendamento(
                    titulo=f'Agendamento {i}',
                    data_hora=data,
                    lead_id=sample_lead.id,
                    responsavel_id=sample_user.id
                )
                db.session.add(agendamento)
            db.session.commit()
            
            # Filtra por período
            data_inicio = (datetime.now() + timedelta(days=1)).date().isoformat()
            data_fim = (datetime.now() + timedelta(days=6)).date().isoformat()
            
            response = client.get(f'/agendamentos?data_inicio={data_inicio}&data_fim={data_fim}', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert len(data) >= 2  # Deve incluir os 2 primeiros agendamentos
    
    def test_list_agendamentos_filter_by_responsavel(self, client, auth_headers, sample_user, app, sample_lead):
        """Teste de listagem de agendamentos filtrada por responsável."""
        with app.app_context():
            data_futura = datetime.now() + timedelta(days=1)
            agendamento = Agendamento(
                titulo='Agendamento do Responsável',
                data_hora=data_futura,
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            db.session.add(agendamento)
            db.session.commit()
            
            response = client.get(f'/agendamentos?responsavel_id={sample_user.id}', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            for agendamento in data:
                assert agendamento['responsavel_id'] == sample_user.id
    
    def test_update_agendamento_success(self, client, auth_headers, sample_agendamento):
        """Teste de atualização de agendamento com sucesso."""
        nova_data = datetime.now() + timedelta(days=2)
        update_data = {
            'titulo': 'Título Atualizado',
            'descricao': 'Nova descrição',
            'data_hora': nova_data.isoformat(),
            'duracao': 90
        }
        
        response = client.put(f'/agendamentos/{sample_agendamento.id}', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['titulo'] == 'Título Atualizado'
        assert data['descricao'] == 'Nova descrição'
        assert data['duracao'] == 90
    
    def test_update_agendamento_not_found(self, client, auth_headers):
        """Teste de atualização de agendamento inexistente."""
        update_data = {'titulo': 'Novo Título'}
        
        response = client.put('/agendamentos/99999', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_update_agendamento_past_date(self, client, auth_headers, sample_agendamento):
        """Teste de atualização de agendamento para data no passado."""
        data_passada = datetime.now() - timedelta(days=1)
        update_data = {
            'data_hora': data_passada.isoformat()
        }
        
        response = client.put(f'/agendamentos/{sample_agendamento.id}', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_delete_agendamento_success(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de exclusão de agendamento com sucesso."""
        with app.app_context():
            # Cria agendamento para deletar
            data_futura = datetime.now() + timedelta(days=1)
            agendamento = Agendamento(
                titulo='Agendamento para Deletar',
                data_hora=data_futura,
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            db.session.add(agendamento)
            db.session.commit()
            agendamento_id = agendamento.id
            
            response = client.delete(f'/agendamentos/{agendamento_id}', 
                                   headers=auth_headers)
            
            assert response.status_code == 200
            
            # Verifica se foi deletado
            deleted_agendamento = Agendamento.query.get(agendamento_id)
            assert deleted_agendamento is None
    
    def test_delete_agendamento_not_found(self, client, auth_headers):
        """Teste de exclusão de agendamento inexistente."""
        response = client.delete('/agendamentos/99999', headers=auth_headers)
        assert response.status_code == 404
    
    def test_mark_agendamento_as_realizado(self, client, auth_headers, sample_agendamento):
        """Teste de marcação de agendamento como realizado."""
        response = client.post(f'/agendamentos/{sample_agendamento.id}/realizar', 
                             json={'observacoes': 'Reunião realizada com sucesso'}, 
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'realizado'
        assert 'Reunião realizada com sucesso' in data['observacoes']
    
    def test_mark_agendamento_as_cancelado(self, client, auth_headers, sample_agendamento):
        """Teste de cancelamento de agendamento."""
        response = client.post(f'/agendamentos/{sample_agendamento.id}/cancelar', 
                             json={'motivo': 'Cliente não pode comparecer'}, 
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'cancelado'
        assert 'Cliente não pode comparecer' in data['observacoes']
    
    def test_reagendar_agendamento(self, client, auth_headers, sample_agendamento):
        """Teste de reagendamento."""
        nova_data = datetime.now() + timedelta(days=3)
        response = client.post(f'/agendamentos/{sample_agendamento.id}/reagendar', 
                             json={
                                 'nova_data_hora': nova_data.isoformat(),
                                 'motivo': 'Conflito de agenda'
                             }, 
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'reagendado'
        assert 'Conflito de agenda' in data['observacoes']
    
    def test_get_agendamentos_today(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de obtenção de agendamentos do dia."""
        with app.app_context():
            # Cria agendamento para hoje
            hoje = datetime.now().replace(hour=14, minute=0, second=0, microsecond=0)
            agendamento = Agendamento(
                titulo='Agendamento de Hoje',
                data_hora=hoje,
                lead_id=sample_lead.id,
                responsavel_id=sample_user.id
            )
            db.session.add(agendamento)
            db.session.commit()
            
            response = client.get('/agendamentos/hoje', headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert isinstance(data, list)
            assert len(data) >= 1
    
    def test_get_agendamentos_proximos(self, client, auth_headers, app, sample_user, sample_lead):
        """Teste de obtenção de próximos agendamentos."""
        with app.app_context():
            # Cria agendamentos próximos
            for i in range(3):
                data_futura = datetime.now() + timedelta(hours=i+1)
                agendamento = Agendamento(
                    titulo=f'Próximo Agendamento {i+1}',
                    data_hora=data_futura,
                    lead_id=sample_lead.id,
                    responsavel_id=sample_user.id
                )
                db.session.add(agendamento)
            db.session.commit()
            
            response = client.get('/agendamentos/proximos', headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert isinstance(data, list)
            assert len(data) >= 3