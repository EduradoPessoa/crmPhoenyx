import pytest
import tempfile
import os
import sys

# Adicionar o diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from database import db
from models.user import User, TipoUsuario
from models.lead import Lead, StatusLead, NivelQualificacao, OrigemLead
from models.agendamento import Agendamento, StatusAgendamento, TipoAgendamento
from models.nota import Nota, TipoNota
from werkzeug.security import generate_password_hash
from flask_jwt_extended import create_access_token
from datetime import datetime, timedelta

@pytest.fixture
def app():
    """Cria uma instância da aplicação para testes."""
    # Cria um banco de dados temporário
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'JWT_SECRET_KEY': 'test-secret-key',
        'WTF_CSRF_ENABLED': False
    })
    
    with app.app_context():
        db.create_all()
        yield app
        
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """Cliente de teste para fazer requisições."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """Runner para comandos CLI."""
    return app.test_cli_runner()

@pytest.fixture
def auth_headers(app, client):
    """Headers de autenticação para testes."""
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
        
        # Faz login
        response = client.post('/auth/login', json={
            'email': 'teste@exemplo.com',
            'senha': 'senha123'
        })
        
        token = response.get_json()['access_token']
        return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def sample_user(app):
    """Usuário de exemplo para testes."""
    with app.app_context():
        user = User(
            nome='João Silva',
            email='joao@exemplo.com',
            senha=generate_password_hash('senha123'),
            tipo=TipoUsuario.VENDEDOR
        )
        db.session.add(user)
        db.session.commit()
        return user

@pytest.fixture
def sample_lead(app, sample_user):
    """Lead de exemplo para testes."""
    with app.app_context():
        lead = Lead(
            nome='Maria Santos',
            email='maria@exemplo.com',
            telefone='11999999999',
            empresa='Empresa Teste',
            origem=OrigemLead.WEBSITE,
            status=StatusLead.NOVO,
            nivel_qualificacao=NivelQualificacao.NAO_QUALIFICADO,
            responsavel_id=sample_user.id,
            observacoes='Lead de teste'
        )
        db.session.add(lead)
        db.session.commit()
        return lead

@pytest.fixture
def sample_agendamento(app, sample_user, sample_lead):
    """Agendamento de exemplo para testes."""
    with app.app_context():
        agendamento = Agendamento(
            titulo='Reunião de Vendas',
            descricao='Apresentação da proposta',
            data_hora=datetime.now() + timedelta(days=1),
            duracao=60,
            tipo=TipoAgendamento.REUNIAO,
            status=StatusAgendamento.AGENDADO,
            lead_id=sample_lead.id,
            responsavel_id=sample_user.id
        )
        db.session.add(agendamento)
        db.session.commit()
        return agendamento

@pytest.fixture
def sample_nota(app, sample_user, sample_lead):
    """Nota de exemplo para testes."""
    with app.app_context():
        nota = Nota(
            titulo='Primeira Conversa',
            conteudo='Cliente demonstrou interesse no produto',
            tipo=TipoNota.OBSERVACAO,
            lead_id=sample_lead.id,
            autor_id=sample_user.id,
            importante=False,
            privada=False
        )
        db.session.add(nota)
        db.session.commit()
        return nota

@pytest.fixture
def multiple_leads(app, sample_user):
    """Múltiplos leads para testes de listagem e filtros."""
    with app.app_context():
        leads = []
        for i in range(5):
            lead = Lead(
                nome=f'Lead {i+1}',
                email=f'lead{i+1}@exemplo.com',
                telefone=f'1199999999{i}',
                empresa=f'Empresa {i+1}',
                origem=OrigemLead.WEBSITE if i % 2 == 0 else OrigemLead.INDICACAO,
                status=StatusLead.NOVO if i < 3 else StatusLead.QUALIFICADO,
                nivel_qualificacao=NivelQualificacao.NAO_QUALIFICADO if i < 2 else NivelQualificacao.QUALIFICADO,
                responsavel_id=sample_user.id
            )
            leads.append(lead)
            db.session.add(lead)
        
        db.session.commit()
        return leads

def create_app(config=None):
    """Factory para criar aplicação de teste."""
    from app import app as main_app
    
    if config:
        main_app.config.update(config)
    
    return main_app