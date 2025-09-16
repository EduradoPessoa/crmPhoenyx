import pytest
import json
from models import User, db
from werkzeug.security import check_password_hash

class TestUsers:
    """Testes para as APIs de usuários."""
    
    def test_create_user_success(self, client, auth_headers):
        """Teste de criação de usuário com dados válidos."""
        user_data = {
            'nome': 'João Silva',
            'email': 'joao@exemplo.com',
            'senha': 'senha123',
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['nome'] == 'João Silva'
        assert data['email'] == 'joao@exemplo.com'
        assert data['role'] == 'vendedor'
        assert 'senha' not in data  # Senha não deve ser retornada
        assert 'id' in data
    
    def test_create_user_duplicate_email(self, client, auth_headers, sample_user):
        """Teste de criação de usuário com email duplicado."""
        user_data = {
            'nome': 'Outro Usuário',
            'email': sample_user.email,  # Email já existe
            'senha': 'senha123',
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'já existe' in data['error'].lower()
    
    def test_create_user_missing_fields(self, client, auth_headers):
        """Teste de criação de usuário com campos obrigatórios ausentes."""
        # Sem nome
        response = client.post('/usuarios', 
                             json={'email': 'test@exemplo.com', 'senha': 'senha123'}, 
                             headers=auth_headers)
        assert response.status_code == 400
        
        # Sem email
        response = client.post('/usuarios', 
                             json={'nome': 'Teste', 'senha': 'senha123'}, 
                             headers=auth_headers)
        assert response.status_code == 400
        
        # Sem senha
        response = client.post('/usuarios', 
                             json={'nome': 'Teste', 'email': 'test@exemplo.com'}, 
                             headers=auth_headers)
        assert response.status_code == 400
    
    def test_create_user_invalid_email(self, client, auth_headers):
        """Teste de criação de usuário com email inválido."""
        user_data = {
            'nome': 'Teste',
            'email': 'email_invalido',
            'senha': 'senha123',
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_user_weak_password(self, client, auth_headers):
        """Teste de criação de usuário com senha fraca."""
        user_data = {
            'nome': 'Teste',
            'email': 'test@exemplo.com',
            'senha': '123',  # Senha muito curta
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_user_invalid_role(self, client, auth_headers):
        """Teste de criação de usuário com role inválido."""
        user_data = {
            'nome': 'Teste',
            'email': 'test@exemplo.com',
            'senha': 'senha123',
            'role': 'role_invalido'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_user_unauthorized(self, client):
        """Teste de criação de usuário sem autenticação."""
        user_data = {
            'nome': 'Teste',
            'email': 'test@exemplo.com',
            'senha': 'senha123',
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', json=user_data)
        assert response.status_code == 401
    
    def test_get_user_by_id_success(self, client, auth_headers, sample_user):
        """Teste de obtenção de usuário por ID com sucesso."""
        response = client.get(f'/usuarios/{sample_user.id}', 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == sample_user.id
        assert data['nome'] == sample_user.nome
        assert data['email'] == sample_user.email
        assert data['role'] == sample_user.role
        assert 'senha' not in data
    
    def test_get_user_by_id_not_found(self, client, auth_headers):
        """Teste de obtenção de usuário por ID inexistente."""
        response = client.get('/usuarios/99999', headers=auth_headers)
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
        assert 'não encontrado' in data['error'].lower()
    
    def test_get_user_by_id_unauthorized(self, client, sample_user):
        """Teste de obtenção de usuário sem autenticação."""
        response = client.get(f'/usuarios/{sample_user.id}')
        assert response.status_code == 401
    
    def test_get_current_user(self, client, auth_headers):
        """Teste de obtenção do usuário atual."""
        response = client.get('/usuarios/me', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'id' in data
        assert 'nome' in data
        assert 'email' in data
        assert 'role' in data
        assert 'senha' not in data
    
    def test_list_users_success(self, client, auth_headers, app):
        """Teste de listagem de usuários."""
        with app.app_context():
            # Cria alguns usuários para teste
            users = []
            for i in range(3):
                user = User(
                    nome=f'Usuário {i+1}',
                    email=f'user{i+1}@exemplo.com',
                    senha='senha123',
                    role='vendedor'
                )
                users.append(user)
                db.session.add(user)
            db.session.commit()
            
            response = client.get('/usuarios', headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert isinstance(data, list)
            assert len(data) >= 3  # Pelo menos os 3 criados + o do auth_headers
    
    def test_list_users_with_pagination(self, client, auth_headers, app):
        """Teste de listagem de usuários com paginação."""
        with app.app_context():
            # Cria vários usuários
            for i in range(10):
                user = User(
                    nome=f'Usuário {i+1}',
                    email=f'user{i+1}@exemplo.com',
                    senha='senha123',
                    role='vendedor'
                )
                db.session.add(user)
            db.session.commit()
            
            # Testa primeira página
            response = client.get('/usuarios?page=1&per_page=5', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            assert len(data) <= 5
    
    def test_list_users_filter_by_role(self, client, auth_headers, app):
        """Teste de listagem de usuários filtrada por role."""
        with app.app_context():
            # Cria usuários com diferentes roles
            admin_user = User(
                nome='Admin User',
                email='admin@exemplo.com',
                senha='senha123',
                role='admin'
            )
            vendedor_user = User(
                nome='Vendedor User',
                email='vendedor@exemplo.com',
                senha='senha123',
                role='vendedor'
            )
            db.session.add(admin_user)
            db.session.add(vendedor_user)
            db.session.commit()
            
            # Filtra por role vendedor
            response = client.get('/usuarios?role=vendedor', 
                                headers=auth_headers)
            
            assert response.status_code == 200
            data = response.get_json()
            for user in data:
                assert user['role'] == 'vendedor'
    
    def test_update_user_success(self, client, auth_headers, sample_user):
        """Teste de atualização de usuário com sucesso."""
        update_data = {
            'nome': 'Nome Atualizado',
            'role': 'admin'
        }
        
        response = client.put(f'/usuarios/{sample_user.id}', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['nome'] == 'Nome Atualizado'
        assert data['role'] == 'admin'
        assert data['email'] == sample_user.email  # Email não mudou
    
    def test_update_user_not_found(self, client, auth_headers):
        """Teste de atualização de usuário inexistente."""
        update_data = {'nome': 'Novo Nome'}
        
        response = client.put('/usuarios/99999', 
                            json=update_data, 
                            headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_delete_user_success(self, client, auth_headers, app):
        """Teste de exclusão de usuário com sucesso."""
        with app.app_context():
            # Cria usuário para deletar
            user = User(
                nome='Usuário para Deletar',
                email='deletar@exemplo.com',
                senha='senha123',
                role='vendedor'
            )
            db.session.add(user)
            db.session.commit()
            user_id = user.id
            
            response = client.delete(f'/usuarios/{user_id}', 
                                   headers=auth_headers)
            
            assert response.status_code == 200
            
            # Verifica se foi deletado
            deleted_user = User.query.get(user_id)
            assert deleted_user is None
    
    def test_delete_user_not_found(self, client, auth_headers):
        """Teste de exclusão de usuário inexistente."""
        response = client.delete('/usuarios/99999', headers=auth_headers)
        assert response.status_code == 404
    
    def test_password_hashing(self, client, auth_headers, app):
        """Teste se a senha está sendo hasheada corretamente."""
        user_data = {
            'nome': 'Teste Hash',
            'email': 'hash@exemplo.com',
            'senha': 'senha123',
            'role': 'vendedor'
        }
        
        response = client.post('/usuarios', 
                             json=user_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        
        with app.app_context():
            user = User.query.filter_by(email='hash@exemplo.com').first()
            assert user is not None
            assert user.senha != 'senha123'  # Senha não deve estar em texto plano
            assert check_password_hash(user.senha, 'senha123')  # Mas deve validar