from database import db
from datetime import datetime
import bcrypt
from enum import Enum

class TipoUsuario(Enum):
    ADMIN = 'admin'
    VENDEDOR = 'vendedor'
    CONSULTOR = 'consultor'
    GERENTE = 'gerente'

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(128), nullable=False)
    tipo = db.Column(db.Enum(TipoUsuario), nullable=False, default=TipoUsuario.VENDEDOR)
    ativo = db.Column(db.Boolean, default=True)
    telefone = db.Column(db.String(20))
    departamento = db.Column(db.String(50))
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_login = db.Column(db.DateTime)
    
    # Relacionamentos
    leads_responsavel = db.relationship('Lead', foreign_keys='Lead.responsavel_id', backref='responsavel', lazy='dynamic')
    agendamentos = db.relationship('Agendamento', backref='responsavel', lazy='dynamic')
    notas_criadas = db.relationship('Nota', backref='autor', lazy='dynamic')
    
    def __init__(self, nome, email, senha, tipo=TipoUsuario.VENDEDOR, telefone=None, departamento=None):
        self.nome = nome
        self.email = email
        self.set_senha(senha)
        self.tipo = tipo
        self.telefone = telefone
        self.departamento = departamento
    
    def set_senha(self, senha):
        """Criptografa e armazena a senha"""
        self.senha_hash = bcrypt.hashpw(senha.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_senha(self, senha):
        """Verifica se a senha está correta"""
        return bcrypt.checkpw(senha.encode('utf-8'), self.senha_hash.encode('utf-8'))
    
    def atualizar_ultimo_login(self):
        """Atualiza o timestamp do último login"""
        self.ultimo_login = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        """Converte o objeto para dicionário (sem senha)"""
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'tipo': self.tipo.value,
            'ativo': self.ativo,
            'telefone': self.telefone,
            'departamento': self.departamento,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None
        }
    
    def __repr__(self):
        return f'<User {self.nome} ({self.email})>'