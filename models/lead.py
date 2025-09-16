from database import db
from datetime import datetime
from enum import Enum

class StatusLead(Enum):
    NOVO = 'novo'
    CONTATO_FEITO = 'contato_feito'
    QUALIFICADO = 'qualificado'
    PROPOSTA_ENVIADA = 'proposta_enviada'
    NEGOCIACAO = 'negociacao'
    FECHADO_GANHO = 'fechado_ganho'
    FECHADO_PERDIDO = 'fechado_perdido'
    INATIVO = 'inativo'

class OrigemLead(Enum):
    WEBSITE = 'website'
    LINKEDIN = 'linkedin'
    FACEBOOK = 'facebook'
    GOOGLE_ADS = 'google_ads'
    INDICACAO = 'indicacao'
    EVENTO = 'evento'
    TELEFONE = 'telefone'
    EMAIL = 'email'
    OUTROS = 'outros'

class NivelQualificacao(Enum):
    NAO_QUALIFICADO = 'nao_qualificado'
    QUALIFICADO = 'qualificado'
    MUITO_QUALIFICADO = 'muito_qualificado'
    PRONTO_COMPRA = 'pronto_compra'

class Lead(db.Model):
    __tablename__ = 'leads'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20))
    empresa = db.Column(db.String(100))
    cargo = db.Column(db.String(50))
    origem = db.Column(db.Enum(OrigemLead), nullable=False)
    interesse = db.Column(db.Text)
    status = db.Column(db.Enum(StatusLead), default=StatusLead.NOVO)
    
    # Qualificação
    score = db.Column(db.Integer, default=0)  # 0-100
    nivel_qualificacao = db.Column(db.Enum(NivelQualificacao), default=NivelQualificacao.NAO_QUALIFICADO)
    observacoes_qualificacao = db.Column(db.Text)
    
    # Relacionamentos
    responsavel_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    data_qualificacao = db.Column(db.DateTime)
    data_fechamento = db.Column(db.DateTime)
    
    # Relacionamentos
    agendamentos = db.relationship('Agendamento', backref='lead', lazy='dynamic', cascade='all, delete-orphan')
    notas = db.relationship('Nota', backref='lead', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, nome, email, origem, telefone=None, empresa=None, cargo=None, interesse=None, responsavel_id=None):
        self.nome = nome
        self.email = email
        self.origem = origem
        self.telefone = telefone
        self.empresa = empresa
        self.cargo = cargo
        self.interesse = interesse
        self.responsavel_id = responsavel_id
    
    def atualizar_qualificacao(self, score, nivel, observacoes=None):
        """Atualiza a qualificação do lead"""
        self.score = score
        self.nivel_qualificacao = nivel
        self.observacoes_qualificacao = observacoes
        self.data_qualificacao = datetime.utcnow()
        self.data_atualizacao = datetime.utcnow()
    
    def mover_funil(self, novo_status):
        """Move o lead para uma nova etapa do funil"""
        self.status = novo_status
        self.data_atualizacao = datetime.utcnow()
        
        if novo_status in [StatusLead.FECHADO_GANHO, StatusLead.FECHADO_PERDIDO]:
            self.data_fechamento = datetime.utcnow()
    
    def calcular_tempo_funil(self):
        """Calcula o tempo total no funil"""
        if self.data_fechamento:
            return (self.data_fechamento - self.data_criacao).days
        return (datetime.utcnow() - self.data_criacao).days
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'telefone': self.telefone,
            'empresa': self.empresa,
            'cargo': self.cargo,
            'origem': self.origem.value,
            'interesse': self.interesse,
            'status': self.status.value,
            'score': self.score,
            'nivel_qualificacao': self.nivel_qualificacao.value,
            'observacoes_qualificacao': self.observacoes_qualificacao,
            'responsavel_id': self.responsavel_id,
            'responsavel': self.responsavel.nome if self.responsavel else None,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'data_qualificacao': self.data_qualificacao.isoformat() if self.data_qualificacao else None,
            'data_fechamento': self.data_fechamento.isoformat() if self.data_fechamento else None,
            'tempo_funil_dias': self.calcular_tempo_funil()
        }
    
    def __repr__(self):
        return f'<Lead {self.nome} ({self.email}) - {self.status.value}>'