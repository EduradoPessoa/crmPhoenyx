import pytest
import json
from models import User, db
from models.user import TipoUsuario
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import jwt

class TestAuth:
    """Testes para as APIs de autenticação."""
    
    def test_login_success(self, client, app):
        """Teste de login com credenciais válidas."""
        with app.app_context():
            # Cria usuário de teste
            user = User(
                nome='Teste User',
                email='teste@exemplo.com',
                senha=generate_password_hash('senha123'),
                tipo=TipoUsuario.ADMIN
            )
            db.session.add(user)
            db.session.commit()
            
            # Tenta fazer login
            response = client.post('/auth/login', json={
                'email': 'teste@exemplo.com',
                'senha': 'senha123'
            })
            
            assert response.status_code == 200
            data = response.get_json()
            assert 'access_token' in data
            assert 'refresh_token' in data
            assert 'user' in data
            assert data['user']['email'] == 'teste@exemplo.com'
            assert data['user']['nome'] == 'Teste User'
    
    def test_login_invalid_email(self, client):
        """Teste de login com email inválido."""
        response = client.post('/auth/login', json={
            'email': 'inexistente@exemplo.com',
            'senha': 'senha123'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
        assert 'Credenciais inválidas' in data['error']
    
    def test_login_invalid_password(self, client, app):
        """Teste de login com senha inválida."""
        with app.app_context():
            # Cria usuário de teste
            user = User(
                nome='Teste User',
                email='teste@exemplo.com',
                senha=generate_password_hash('senha123'),
                tipo=TipoUsuario.ADMIN
            )
            db.session.add(user)
            db.session.commit()
            
            # Tenta fazer login com senha errada
            response = client.post('/auth/login', json={
                'email': 'teste@exemplo.com',
                'senha': 'senhaerrada'
            })
            
            assert response.status_code == 401
            data = response.get_json()
            assert 'error' in data
            assert 'Credenciais inválidas' in data['error']
    
    def test_login_missing_fields(self, client):
        """Teste de login com campos obrigatórios ausentes."""
        # Sem email
        response = client.post('/auth/login', json={
            'senha': 'senha123'
        })
        assert response.status_code == 400
        
        # Sem senha
        response = client.post('/auth/login', json={
            'email': 'teste@exemplo.com'
        })
        assert response.status_code == 400
        
        # Sem dados
        response = client.post('/auth/login', json={})
        assert response.status_code == 400
    
    def test_refresh_token_success(self, client, app):
        """Teste de refresh token com token válido."""
        with app.app_context():
            # Cria usuário e faz login
            user = User(
                nome='Teste User',
                email='teste@exemplo.com',
                senha=generate_password_hash('senha123'),
                tipo=TipoUsuario.ADMIN
            )
            db.session.add(user)
            db.session.commit()
            
            # Faz login para obter tokens
            login_response = client.post('/auth/login', json={
                'email': 'teste@exemplo.com',
                'senha': 'senha123'
            })
            
            refresh_token = login_response.get_json()['refresh_token']
            
            # Usa refresh token
            response = client.post('/auth/refresh', 
                headers={'Authorization': f'Bearer {refresh_token}'})
            
            assert response.status_code == 200
            data = response.get_json()
            assert 'access_token' in data
            assert 'refresh_token' in data
    
    def test_refresh_token_invalid(self, client):
        """Teste de refresh token com token inválido."""
        response = client.post('/auth/refresh', 
            headers={'Authorization': 'Bearer token_invalido'})
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
    
    def test_refresh_token_missing(self, client):
        """Teste de refresh token sem token."""
        response = client.post('/auth/refresh')
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
    
    def test_refresh_token_expired(self, client, app):
        """Teste de refresh token expirado."""
        with app.app_context():
            # Cria token expirado
            expired_token = jwt.encode({
                'user_id': 1,
                'exp': datetime.utcnow() - timedelta(hours=1),
                'type': 'refresh'
            }, app.config['JWT_SECRET_KEY'], algorithm='HS256')
            
            response = client.post('/auth/refresh', 
                headers={'Authorization': f'Bearer {expired_token}'})
            
            assert response.status_code == 401
            data = response.get_json()
            assert 'error' in data
            assert 'expirado' in data['error'].lower()
    
    def test_protected_route_with_valid_token(self, client, auth_headers):
        """Teste de rota protegida com token válido."""
        response = client.get('/usuarios/me', headers=auth_headers)
        assert response.status_code == 200
    
    def test_protected_route_without_token(self, client):
        """Teste de rota protegida sem token."""
        response = client.get('/usuarios/me')
        assert response.status_code == 401
    
    def test_protected_route_with_invalid_token(self, client):
        """Teste de rota protegida com token inválido."""
        response = client.get('/usuarios/me', 
            headers={'Authorization': 'Bearer token_invalido'})
        assert response.status_code == 401
    
    def test_login_case_insensitive_email(self, client, app):
        """Teste de login com email case insensitive."""
        with app.app_context():
            # Cria usuário com email em minúsculo
            user = User(
                nome='Teste User',
                email='teste@exemplo.com',
                senha=generate_password_hash('senha123'),
                tipo=TipoUsuario.ADMIN
            )
            db.session.add(user)
            db.session.commit()
            
            # Tenta fazer login com email em maiúsculo
            response = client.post('/auth/login', json={
                'email': 'TESTE@EXEMPLO.COM',
                'senha': 'senha123'
            })
            
            assert response.status_code == 200
            data = response.get_json()
            assert 'access_token' in data
    
    def test_token_payload_structure(self, client, app):
        """Teste da estrutura do payload do token JWT."""
        with app.app_context():
            # Cria usuário e faz login
            user = User(
                nome='Teste User',
                email='teste@exemplo.com',
                senha=generate_password_hash('senha123'),
                tipo=TipoUsuario.ADMIN
            )
            db.session.add(user)
            db.session.commit()
            
            response = client.post('/auth/login', json={
                'email': 'teste@exemplo.com',
                'senha': 'senha123'
            })
            
            access_token = response.get_json()['access_token']
            
            # Decodifica o token para verificar o payload
            payload = jwt.decode(access_token, app.config['JWT_SECRET_KEY'], 
                               algorithms=['HS256'])
            
            assert 'user_id' in payload
            assert 'exp' in payload
            assert 'type' in payload
            assert payload['type'] == 'access'
            assert payload['user_id'] == user.id