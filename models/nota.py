from database import db
from datetime import datetime
from enum import Enum

class TipoNota(Enum):
    LIGACAO = 'ligacao'
    EMAIL = 'email'
    REUNIAO = 'reuniao'
    WHATSAPP = 'whatsapp'
    OBSERVACAO = 'observacao'
    FOLLOW_UP = 'follow_up'
    PROPOSTA = 'proposta'
    NEGOCIACAO = 'negociacao'
    FEEDBACK = 'feedback'

class Nota(db.Model):
    __tablename__ = 'notas'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.Enum(TipoNota), nullable=False)
    
    # Relacionamentos
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Metadados da interação
    data_interacao = db.Column(db.DateTime, default=datetime.utcnow)
    duracao_minutos = db.Column(db.Integer)  # Para ligações e reuniões
    anexos = db.Column(db.JSON)  # Lista de URLs ou caminhos de arquivos
    
    # Flags importantes
    importante = db.Column(db.Boolean, default=False)
    privada = db.Column(db.Boolean, default=False)  # Visível apenas para o autor
    
    # Timestamps
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, titulo, conteudo, tipo, lead_id, autor_id, 
                 data_interacao=None, duracao_minutos=None, importante=False, privada=False):
        self.titulo = titulo
        self.conteudo = conteudo
        self.tipo = tipo
        self.lead_id = lead_id
        self.autor_id = autor_id
        self.data_interacao = data_interacao or datetime.utcnow()
        self.duracao_minutos = duracao_minutos
        self.importante = importante
        self.privada = privada
    
    def adicionar_anexo(self, url_anexo, nome_arquivo=None):
        """Adiciona um anexo à nota"""
        if not self.anexos:
            self.anexos = []
        
        anexo = {
            'url': url_anexo,
            'nome': nome_arquivo or url_anexo.split('/')[-1],
            'data_upload': datetime.utcnow().isoformat()
        }
        
        self.anexos.append(anexo)
        self.data_atualizacao = datetime.utcnow()
    
    def marcar_importante(self):
        """Marca a nota como importante"""
        self.importante = True
        self.data_atualizacao = datetime.utcnow()
    
    def tornar_privada(self):
        """Torna a nota privada (visível apenas para o autor)"""
        self.privada = True
        self.data_atualizacao = datetime.utcnow()
    
    def pode_visualizar(self, usuario_id):
        """Verifica se o usuário pode visualizar a nota"""
        if self.privada:
            return self.autor_id == usuario_id
        return True
    
    def resumo_conteudo(self, max_chars=100):
        """Retorna um resumo do conteúdo da nota"""
        if len(self.conteudo) <= max_chars:
            return self.conteudo
        return self.conteudo[:max_chars] + '...'
    
    def to_dict(self, usuario_id=None):
        """Converte o objeto para dicionário"""
        # Verificar se o usuário pode visualizar a nota
        if usuario_id and not self.pode_visualizar(usuario_id):
            return {
                'id': self.id,
                'titulo': '[Nota Privada]',
                'conteudo': '[Conteúdo restrito]',
                'tipo': self.tipo.value,
                'privada': True,
                'data_interacao': self.data_interacao.isoformat() if self.data_interacao else None
            }
        
        return {
            'id': self.id,
            'titulo': self.titulo,
            'conteudo': self.conteudo,
            'resumo_conteudo': self.resumo_conteudo(),
            'tipo': self.tipo.value,
            'lead_id': self.lead_id,
            'lead_nome': self.lead.nome if self.lead else None,
            'autor_id': self.autor_id,
            'autor_nome': self.autor.nome if self.autor else None,
            'data_interacao': self.data_interacao.isoformat() if self.data_interacao else None,
            'duracao_minutos': self.duracao_minutos,
            'anexos': self.anexos or [],
            'importante': self.importante,
            'privada': self.privada,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def __repr__(self):
        return f'<Nota {self.titulo} - {self.tipo.value} ({self.data_interacao})>'