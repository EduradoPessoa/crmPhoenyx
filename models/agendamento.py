from database import db
from datetime import datetime
from enum import Enum

class TipoAgendamento(Enum):
    REUNIAO = 'reuniao'
    LIGACAO = 'ligacao'
    VISITA = 'visita'
    APRESENTACAO = 'apresentacao'
    FOLLOW_UP = 'follow_up'
    DEMONSTRACAO = 'demonstracao'

class StatusAgendamento(Enum):
    AGENDADO = 'agendado'
    CONFIRMADO = 'confirmado'
    CONCLUIDO = 'concluido'
    CANCELADO = 'cancelado'
    REAGENDADO = 'reagendado'
    NAO_COMPARECEU = 'nao_compareceu'

class Agendamento(db.Model):
    __tablename__ = 'agendamentos'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    tipo = db.Column(db.Enum(TipoAgendamento), nullable=False)
    status = db.Column(db.Enum(StatusAgendamento), default=StatusAgendamento.AGENDADO)
    
    # Data e hora
    data_inicio = db.Column(db.DateTime, nullable=False)
    data_fim = db.Column(db.DateTime)
    duracao_minutos = db.Column(db.Integer, default=60)
    
    # Localização/Link
    local = db.Column(db.String(200))
    link_reuniao = db.Column(db.String(500))
    
    # Relacionamentos
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=False)
    responsavel_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Resultado
    resultado = db.Column(db.Text)
    proximos_passos = db.Column(db.Text)
    
    # Timestamps
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, titulo, tipo, data_inicio, lead_id, responsavel_id, 
                 descricao=None, duracao_minutos=60, local=None, link_reuniao=None):
        self.titulo = titulo
        self.tipo = tipo
        self.data_inicio = data_inicio
        self.lead_id = lead_id
        self.responsavel_id = responsavel_id
        self.descricao = descricao
        self.duracao_minutos = duracao_minutos
        self.local = local
        self.link_reuniao = link_reuniao
        
        # Calcular data_fim baseada na duração
        if data_inicio and duracao_minutos:
            from datetime import timedelta
            self.data_fim = data_inicio + timedelta(minutes=duracao_minutos)
    
    def atualizar_status(self, novo_status, resultado=None, proximos_passos=None):
        """Atualiza o status do agendamento"""
        self.status = novo_status
        self.data_atualizacao = datetime.utcnow()
        
        if resultado:
            self.resultado = resultado
        if proximos_passos:
            self.proximos_passos = proximos_passos
    
    def reagendar(self, nova_data_inicio, nova_duracao=None):
        """Reagenda o compromisso"""
        self.data_inicio = nova_data_inicio
        if nova_duracao:
            self.duracao_minutos = nova_duracao
        
        # Recalcular data_fim
        from datetime import timedelta
        self.data_fim = nova_data_inicio + timedelta(minutes=self.duracao_minutos)
        
        self.status = StatusAgendamento.REAGENDADO
        self.data_atualizacao = datetime.utcnow()
    
    def is_passado(self):
        """Verifica se o agendamento já passou"""
        return self.data_inicio < datetime.utcnow()
    
    def is_hoje(self):
        """Verifica se o agendamento é hoje"""
        hoje = datetime.utcnow().date()
        return self.data_inicio.date() == hoje
    
    def tempo_ate_agendamento(self):
        """Retorna o tempo até o agendamento em minutos"""
        if self.is_passado():
            return 0
        
        delta = self.data_inicio - datetime.utcnow()
        return int(delta.total_seconds() / 60)
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'tipo': self.tipo.value,
            'status': self.status.value,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'local': self.local,
            'link_reuniao': self.link_reuniao,
            'lead_id': self.lead_id,
            'lead_nome': self.lead.nome if self.lead else None,
            'responsavel_id': self.responsavel_id,
            'responsavel_nome': self.responsavel.nome if self.responsavel else None,
            'resultado': self.resultado,
            'proximos_passos': self.proximos_passos,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'is_passado': self.is_passado(),
            'is_hoje': self.is_hoje(),
            'tempo_ate_agendamento_minutos': self.tempo_ate_agendamento()
        }
    
    def __repr__(self):
        return f'<Agendamento {self.titulo} - {self.data_inicio} ({self.status.value})>'