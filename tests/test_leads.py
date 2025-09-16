import pytest
import json
from models import Lead, User, db
from datetime import datetime, timedelta

class TestLeads:
    """Testes para as APIs de leads."""
    
    def test_create_lead_success(self, client, auth_headers, sample_user):
        """Teste de criação de lead com dados válidos."""
        lead_data = {
            'nome': 'Maria Santos',
            'email': 'maria@exemplo.com',
            'telefone': '11999999999',
            'empresa': 'Empresa Teste',
            'origem': 'website',
            'responsavel_id': sample_user.id,
            'observacoes': 'Lead interessado em nossos serviços'
        }
        
        response = client.post('/leads', 
                             json=lead_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['nome'] == 'Maria Santos'
        assert data['email'] == 'maria@exemplo.com'
        assert data['telefone'] == '11999999999'
        assert data['empresa'] == 'Empresa Teste'
        assert data['origem'] == 'website'
        assert data['status'] == 'novo'  # Status padrão
        assert data['qualificacao'] == 'frio'  # Qualificação padrão
        assert data['responsavel_id'] == sample_user.id
        assert 'id' in data
        assert 'data_criacao' in data
    
    def test_create_lead_missing_required_fields(self, client, auth_headers):
        """Teste de criação de lead com campos obrigatórios ausentes."""
        # Sem nome
        response = client.post('/leads', 
                             json={'email': 'test@exemplo.com'}, 
                             headers=auth_headers)
        assert response.status_code == 400
        
        # Sem email
        response = client.post('/leads', 
                             json={'nome': 'Teste'}, 
                             headers=auth_headers)
        assert response.status_code == 400
    
    def test_create_lead_invalid_email(self, client, auth_headers):
        """Teste de criação de lead com email inválido."""
        lead_data = {
            'nome': 'Teste',
            'email': 'email_invalido',
            'telefone': '11999999999'
        }
        
        response = client.post('/leads', 
                             json=lead_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_lead_duplicate_email(self, client, auth_headers, sample_lead):
        """Teste de criação de lead com email duplicado."""
        lead_data = {
            'nome': 'Outro Lead',
            'email': sample_lead.email,  # Email já existe
            'telefone': '11888888888'
        }
        
        response = client.post('/leads', 
                             json=lead_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'já existe' in data['error'].lower()
    
    def test_create_lead_invalid_origem(self, client, auth_headers):
        """Teste de criação de lead com origem inválida."""
        lead_data = {
            'nome': 'Teste',
            'email': 'test@exemplo.com',
            'origem': 'origem_invalida'
        }
        
        response = client.post('/leads', 
                             json=lead_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_lead_unauthorized(self, client):
        """Teste de criação de lead sem autenticação."""
        lead_data = {
            'nome': 'Teste',
            'email': 'test@exemplo.com'
        }
        
        response = client.post('/leads', json=lead_data)
        assert response.status_code == 401
    
    def test_get_lead_by_id_success(self, client, auth_headers, sample_lead):
        """Teste de obtenção de lead por ID com sucesso."""
        response = client.get(f'/leads/{sample_lead.id}', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == sample_lead.id
        assert data['nome'] == sample_lead.nome
        assert data['email'] == sample_lead.email
        assert data['telefone'] == sample_lead.telefone
        assert data['empresa'] == sample_lead.empresa
        assert data['origem'] == sample_lead.origem
        assert data['status'] == sample_lead.status
        assert data['qualificacao'] == sample_lead.qualificacao
    
    def test_get_lead_by_id_not_found(self, client, auth_headers):
        """Teste de obtenção de lead por ID inexistente."""
        response = client.get('/leads/99999', headers=auth_headers)
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
        assert 'não encontrado' in data['error'].lower()
    
    def test_list_leads_success(self, client, auth_headers, multiple_leads):
        """Teste de listagem de leads."""
        response = client.get('/leads', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) >= 5  # Pelo menos os 5 criados no fixture
    
    def test_list_leads_with_pagination(self, client, auth_headers, multiple_leads):
        """Teste de listagem de leads com paginação."""
        response = client.get('/leads?page=1&per_page=3', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) <= 3
    
    def test_list_leads_filter_by_status(self, client, auth_headers, multiple_leads):
        """Teste de listagem de leads filtrada por status."""
        response = client.get('/leads?status=novo', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        for lead in data:
            assert lead['status'] == 'novo'
    
    def test_list_leads_filter_by_origem(self, client, auth_headers, multiple_leads):
        """Teste de listagem de leads filtrada por origem."""
        response = client.get('/leads?origem=website', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        for lead in data:
            assert lead['origem'] == 'website'
    
    def test_list_leads_filter_by_qualificacao(self, client, auth_headers, multiple_leads):
        """Teste de listagem de leads filtrada por qualificação."""
        response = client.get('/leads?qualificacao=frio', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        for lead in data:
            assert lead['qualificacao'] == 'frio'
    
    def test_list_leads_filter_by_responsavel(self, client, auth_headers, sample_user, multiple_leads):
        """Teste de listagem de leads filtrada por responsável."""
        response = client.get(f'/leads?responsavel_id={sample_user.id}', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        for lead in data:
            assert lead['responsavel_id'] == sample_user.id
    
    def test_list_leads_search_by_name(self, client, auth_headers, multiple_leads):
        """Teste de busca de leads por nome."""
        response = client.get('/leads?search=Lead 1', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) >= 1
        assert any('Lead 1' in lead['nome'] for lead in data)
    
    def test_update_lead_success(self, client, auth_headers, sample_lead):
        """Teste de atualização de lead com sucesso."""
        update_data = {
            'nome': 'Nome Atualizado',
            'empresa': 'Nova Empresa',
            'telefone': '11888888888'
        }
        
        response = client.put(f'/leads/{sample_lead.id}', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['nome'] == 'Nome Atualizado'
        assert data['empresa'] == 'Nova Empresa'
        assert data['telefone'] == '11888888888'
        assert data['email'] == sample_lead.email  # Email não mudou
    
    def test_update_lead_not_found(self, client, auth_headers):
        """Teste de atualização de lead inexistente."""
        update_data = {'nome': 'Novo Nome'}
        
        response = client.put('/leads/99999', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_update_lead_invalid_data(self, client, auth_headers, sample_lead):
        """Teste de atualização de lead com dados inválidos."""
        update_data = {
            'email': 'email_invalido',
            'origem': 'origem_invalida'
        }
        
        response = client.put(f'/leads/{sample_lead.id}', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_delete_lead_success(self, client, auth_headers, app, sample_user):
        """Teste de exclusão de lead com sucesso."""
        with app.app_context():
            # Cria lead para deletar
            lead = Lead(
                nome='Lead para Deletar',
                email='deletar@exemplo.com',
                telefone='11999999999',
                responsavel_id=sample_user.id
            )
            db.session.add(lead)
            db.session.commit()
            lead_id = lead.id
            
            response = client.delete(f'/leads/{lead_id}', 
                                   headers=auth_headers)
            
            assert response.status_code == 200
            
            # Verifica se foi deletado
            deleted_lead = Lead.query.get(lead_id)
            assert deleted_lead is None
    
    def test_delete_lead_not_found(self, client, auth_headers):
        """Teste de exclusão de lead inexistente."""
        response = client.delete('/leads/99999', headers=auth_headers)
        assert response.status_code == 404
    
    def test_qualify_lead_success(self, client, auth_headers, sample_lead):
        """Teste de qualificação de lead com sucesso."""
        qualify_data = {
            'qualificacao': 'quente',
            'observacoes': 'Lead muito interessado'
        }
        
        response = client.post(f'/leads/{sample_lead.id}/qualificar', 
                             json=qualify_data, 
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['qualificacao'] == 'quente'
        assert 'Lead muito interessado' in data['observacoes']
    
    def test_qualify_lead_invalid_qualification(self, client, auth_headers, sample_lead):
        """Teste de qualificação de lead com qualificação inválida."""
        qualify_data = {
            'qualificacao': 'qualificacao_invalida'
        }
        
        response = client.post(f'/leads/{sample_lead.id}/qualificar', 
                             json=qualify_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_move_lead_in_funnel_success(self, client, auth_headers, sample_lead):
        """Teste de movimentação de lead no funil com sucesso."""
        move_data = {
            'novo_status': 'qualificado',
            'observacoes': 'Lead passou para próxima etapa'
        }
        
        response = client.post(f'/leads/{sample_lead.id}/mover-funil', 
                             json=move_data, 
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'qualificado'
        assert 'Lead passou para próxima etapa' in data['observacoes']
    
    def test_move_lead_invalid_status(self, client, auth_headers, sample_lead):
        """Teste de movimentação de lead com status inválido."""
        move_data = {
            'novo_status': 'status_invalido'
        }
        
        response = client.post(f'/leads/{sample_lead.id}/mover-funil', 
                             json=move_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_get_lead_history(self, client, auth_headers, sample_lead):
        """Teste de obtenção do histórico de um lead."""
        # Primeiro, move o lead algumas vezes para criar histórico
        client.post(f'/leads/{sample_lead.id}/mover-funil', 
                   json={'novo_status': 'qualificado'}, 
                   headers=auth_headers)
        
        client.post(f'/leads/{sample_lead.id}/qualificar', 
                   json={'qualificacao': 'morno'}, 
                   headers=auth_headers)
        
        response = client.get(f'/leads/{sample_lead.id}/historico', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) >= 2  # Pelo menos as 2 ações acima
    
    def test_lead_statistics(self, client, auth_headers, multiple_leads):
        """Teste de estatísticas de leads."""
        response = client.get('/leads/estatisticas', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'total_leads' in data
        assert 'por_status' in data
        assert 'por_origem' in data
        assert 'por_qualificacao' in data
        assert data['total_leads'] >= 5  # Pelo menos os 5 do fixture
    
    def test_lead_conversion_funnel(self, client, auth_headers, multiple_leads):
        """Teste de funil de conversão de leads."""
        response = client.get('/leads/funil-conversao', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'etapas' in data
        assert 'taxas_conversao' in data
        assert isinstance(data['etapas'], list)
        assert isinstance(data['taxas_conversao'], dict)