from database import db
from datetime import datetime
from enum import Enum
import json

class EventoWebhook(Enum):
    LEAD_CRIADO = 'lead_criado'
    LEAD_ATUALIZADO = 'lead_atualizado'
    LEAD_QUALIFICADO = 'lead_qualificado'
    LEAD_MOVIDO_FUNIL = 'lead_movido_funil'
    LEAD_FECHADO = 'lead_fechado'
    AGENDAMENTO_CRIADO = 'agendamento_criado'
    AGENDAMENTO_CONCLUIDO = 'agendamento_concluido'
    NOTA_ADICIONADA = 'nota_adicionada'
    USUARIO_CRIADO = 'usuario_criado'

class StatusWebhook(Enum):
    ATIVO = 'ativo'
    INATIVO = 'inativo'
    ERRO = 'erro'
    PAUSADO = 'pausado'

class Webhook(db.Model):
    __tablename__ = 'webhooks'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    eventos = db.Column(db.JSON, nullable=False)  # Lista de eventos que disparam o webhook
    status = db.Column(db.Enum(StatusWebhook), default=StatusWebhook.ATIVO)
    
    # Configurações
    secret_key = db.Column(db.String(100))  # Para validação de segurança
    headers_customizados = db.Column(db.JSON)  # Headers HTTP adicionais
    timeout_segundos = db.Column(db.Integer, default=30)
    max_tentativas = db.Column(db.Integer, default=3)
    
    # Metadados
    descricao = db.Column(db.Text)
    criado_por = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Estatísticas
    total_disparos = db.Column(db.Integer, default=0)
    total_sucessos = db.Column(db.Integer, default=0)
    total_erros = db.Column(db.Integer, default=0)
    ultimo_disparo = db.Column(db.DateTime)
    ultimo_erro = db.Column(db.Text)
    
    # Timestamps
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamento
    logs = db.relationship('WebhookLog', backref='webhook', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, nome, url, eventos, criado_por, secret_key=None, 
                 descricao=None, headers_customizados=None, timeout_segundos=30, max_tentativas=3):
        self.nome = nome
        self.url = url
        self.eventos = eventos if isinstance(eventos, list) else [eventos]
        self.criado_por = criado_por
        self.secret_key = secret_key
        self.descricao = descricao
        self.headers_customizados = headers_customizados or {}
        self.timeout_segundos = timeout_segundos
        self.max_tentativas = max_tentativas
    
    def deve_disparar(self, evento):
        """Verifica se o webhook deve ser disparado para o evento"""
        return (self.status == StatusWebhook.ATIVO and 
                evento in self.eventos)
    
    def registrar_disparo(self, sucesso=True, erro=None):
        """Registra um disparo do webhook"""
        self.total_disparos += 1
        self.ultimo_disparo = datetime.utcnow()
        
        if sucesso:
            self.total_sucessos += 1
        else:
            self.total_erros += 1
            self.ultimo_erro = erro
            
            # Se muitos erros consecutivos, pausar webhook
            if self.total_erros >= 10 and self.total_sucessos == 0:
                self.status = StatusWebhook.ERRO
        
        self.data_atualizacao = datetime.utcnow()
    
    def ativar(self):
        """Ativa o webhook"""
        self.status = StatusWebhook.ATIVO
        self.data_atualizacao = datetime.utcnow()
    
    def desativar(self):
        """Desativa o webhook"""
        self.status = StatusWebhook.INATIVO
        self.data_atualizacao = datetime.utcnow()
    
    def pausar(self):
        """Pausa o webhook temporariamente"""
        self.status = StatusWebhook.PAUSADO
        self.data_atualizacao = datetime.utcnow()
    
    def calcular_taxa_sucesso(self):
        """Calcula a taxa de sucesso do webhook"""
        if self.total_disparos == 0:
            return 0
        return (self.total_sucessos / self.total_disparos) * 100
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'nome': self.nome,
            'url': self.url,
            'eventos': self.eventos,
            'status': self.status.value,
            'descricao': self.descricao,
            'timeout_segundos': self.timeout_segundos,
            'max_tentativas': self.max_tentativas,
            'criado_por': self.criado_por,
            'total_disparos': self.total_disparos,
            'total_sucessos': self.total_sucessos,
            'total_erros': self.total_erros,
            'taxa_sucesso': round(self.calcular_taxa_sucesso(), 2),
            'ultimo_disparo': self.ultimo_disparo.isoformat() if self.ultimo_disparo else None,
            'ultimo_erro': self.ultimo_erro,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def __repr__(self):
        return f'<Webhook {self.nome} - {self.url} ({self.status.value})>'

class WebhookLog(db.Model):
    """Log de disparos de webhook para auditoria"""
    __tablename__ = 'webhook_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    webhook_id = db.Column(db.Integer, db.ForeignKey('webhooks.id'), nullable=False)
    evento = db.Column(db.String(50), nullable=False)
    payload = db.Column(db.JSON)
    resposta_status = db.Column(db.Integer)
    resposta_body = db.Column(db.Text)
    tempo_resposta_ms = db.Column(db.Integer)
    sucesso = db.Column(db.Boolean, default=False)
    erro = db.Column(db.Text)
    tentativa = db.Column(db.Integer, default=1)
    data_disparo = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'webhook_id': self.webhook_id,
            'evento': self.evento,
            'resposta_status': self.resposta_status,
            'tempo_resposta_ms': self.tempo_resposta_ms,
            'sucesso': self.sucesso,
            'erro': self.erro,
            'tentativa': self.tentativa,
            'data_disparo': self.data_disparo.isoformat() if self.data_disparo else None
        }