from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.agendamento import Agendamento, TipoAgendamento, StatusAgendamento
from models.lead import Lead
from models.user import User
from database import db
from datetime import datetime, timedelta

agendamento_bp = Blueprint('agendamentos', __name__)

@agendamento_bp.route('', methods=['POST'])
@jwt_required()
def create_agendamento():
    """Criar novo agendamento"""
    try:
        data = request.get_json()
        current_user_id = get_jwt_identity()
        
        # Validações básicas
        required_fields = ['titulo', 'data_hora', 'lead_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'erro': f'{field} é obrigatório'}), 400
        
        # Validar se lead existe
        lead = Lead.query.get(data['lead_id'])
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        # Validar data/hora
        try:
            data_hora = datetime.fromisoformat(data['data_hora'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'erro': 'Formato de data/hora inválido. Use ISO 8601'}), 400
        
        # Validar se a data não é no passado
        if data_hora < datetime.utcnow():
            return jsonify({'erro': 'Não é possível agendar para uma data no passado'}), 400
        
        # Validar tipo se fornecido
        tipo = TipoAgendamento.REUNIAO  # padrão
        if 'tipo' in data:
            try:
                tipo = TipoAgendamento(data['tipo'])
            except ValueError:
                return jsonify({'erro': 'Tipo de agendamento inválido'}), 400
        
        # Criar agendamento
        agendamento = Agendamento(
            titulo=data['titulo'],
            descricao=data.get('descricao'),
            data_hora=data_hora,
            duracao_minutos=data.get('duracao_minutos', 60),
            tipo=tipo,
            lead_id=data['lead_id'],
            responsavel_id=data.get('responsavel_id', current_user_id),
            local=data.get('local'),
            link_reuniao=data.get('link_reuniao')
        )
        
        db.session.add(agendamento)
        db.session.commit()
        
        return jsonify(agendamento.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('', methods=['GET'])
@jwt_required()
def list_agendamentos():
    """Listar agendamentos com filtros"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        tipo = request.args.get('tipo')
        responsavel_id = request.args.get('responsavel_id', type=int)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        query = Agendamento.query
        
        # Filtros
        if status:
            try:
                status_enum = StatusAgendamento(status)
                query = query.filter(Agendamento.status == status_enum)
            except ValueError:
                return jsonify({'erro': 'Status inválido'}), 400
        
        if tipo:
            try:
                tipo_enum = TipoAgendamento(tipo)
                query = query.filter(Agendamento.tipo == tipo_enum)
            except ValueError:
                return jsonify({'erro': 'Tipo inválido'}), 400
        
        if responsavel_id:
            query = query.filter(Agendamento.responsavel_id == responsavel_id)
        
        # Filtros de data
        if data_inicio:
            try:
                dt_inicio = datetime.fromisoformat(data_inicio.replace('Z', '+00:00'))
                query = query.filter(Agendamento.data_hora >= dt_inicio)
            except ValueError:
                return jsonify({'erro': 'Formato de data de início inválido'}), 400
        
        if data_fim:
            try:
                dt_fim = datetime.fromisoformat(data_fim.replace('Z', '+00:00'))
                query = query.filter(Agendamento.data_hora <= dt_fim)
            except ValueError:
                return jsonify({'erro': 'Formato de data de fim inválido'}), 400
        
        # Ordenação por data/hora
        query = query.order_by(Agendamento.data_hora.asc())
        
        # Paginação
        agendamentos = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'agendamentos': [agendamento.to_dict() for agendamento in agendamentos.items],
            'total': agendamentos.total,
            'pages': agendamentos.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('/<int:agendamento_id>', methods=['GET'])
@jwt_required()
def get_agendamento(agendamento_id):
    """Obter agendamento por ID"""
    try:
        agendamento = Agendamento.query.get(agendamento_id)
        
        if not agendamento:
            return jsonify({'erro': 'Agendamento não encontrado'}), 404
        
        return jsonify(agendamento.to_dict()), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('/<int:agendamento_id>', methods=['PUT'])
@jwt_required()
def update_agendamento(agendamento_id):
    """Atualizar agendamento"""
    try:
        agendamento = Agendamento.query.get(agendamento_id)
        
        if not agendamento:
            return jsonify({'erro': 'Agendamento não encontrado'}), 404
        
        data = request.get_json()
        
        # Campos atualizáveis
        if 'titulo' in data:
            agendamento.titulo = data['titulo']
        if 'descricao' in data:
            agendamento.descricao = data['descricao']
        if 'duracao_minutos' in data:
            agendamento.duracao_minutos = data['duracao_minutos']
        if 'local' in data:
            agendamento.local = data['local']
        if 'link_reuniao' in data:
            agendamento.link_reuniao = data['link_reuniao']
        if 'responsavel_id' in data:
            agendamento.responsavel_id = data['responsavel_id']
        
        # Atualizar data/hora se fornecida
        if 'data_hora' in data:
            try:
                nova_data = datetime.fromisoformat(data['data_hora'].replace('Z', '+00:00'))
                if nova_data < datetime.utcnow():
                    return jsonify({'erro': 'Não é possível agendar para uma data no passado'}), 400
                agendamento.data_hora = nova_data
            except ValueError:
                return jsonify({'erro': 'Formato de data/hora inválido'}), 400
        
        # Atualizar tipo se fornecido
        if 'tipo' in data:
            try:
                agendamento.tipo = TipoAgendamento(data['tipo'])
            except ValueError:
                return jsonify({'erro': 'Tipo de agendamento inválido'}), 400
        
        db.session.commit()
        
        return jsonify(agendamento.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('/<int:agendamento_id>/status', methods=['PUT'])
@jwt_required()
def update_status(agendamento_id):
    """Atualizar status do agendamento"""
    try:
        agendamento = Agendamento.query.get(agendamento_id)
        
        if not agendamento:
            return jsonify({'erro': 'Agendamento não encontrado'}), 404
        
        data = request.get_json()
        
        if not data.get('status'):
            return jsonify({'erro': 'Status é obrigatório'}), 400
        
        try:
            novo_status = StatusAgendamento(data['status'])
        except ValueError:
            return jsonify({'erro': 'Status inválido'}), 400
        
        observacoes = data.get('observacoes')
        
        agendamento.atualizar_status(novo_status, observacoes)
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Status atualizado com sucesso',
            'agendamento': agendamento.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('/<int:agendamento_id>/reagendar', methods=['POST'])
@jwt_required()
def reagendar(agendamento_id):
    """Reagendar um agendamento"""
    try:
        agendamento = Agendamento.query.get(agendamento_id)
        
        if not agendamento:
            return jsonify({'erro': 'Agendamento não encontrado'}), 404
        
        data = request.get_json()
        
        if not data.get('nova_data_hora'):
            return jsonify({'erro': 'Nova data/hora é obrigatória'}), 400
        
        try:
            nova_data = datetime.fromisoformat(data['nova_data_hora'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'erro': 'Formato de data/hora inválido'}), 400
        
        if nova_data < datetime.utcnow():
            return jsonify({'erro': 'Não é possível reagendar para uma data no passado'}), 400
        
        motivo = data.get('motivo', '')
        
        agendamento.reagendar(nova_data, motivo)
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Agendamento reagendado com sucesso',
            'agendamento': agendamento.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@agendamento_bp.route('/hoje', methods=['GET'])
@jwt_required()
def agendamentos_hoje():
    """Obter agendamentos de hoje"""
    try:
        current_user_id = get_jwt_identity()
        hoje = datetime.utcnow().date()
        
        agendamentos = Agendamento.query.filter(
            Agendamento.responsavel_id == current_user_id,
            Agendamento.data_hora >= hoje,
            Agendamento.data_hora < hoje + timedelta(days=1),
            Agendamento.status != StatusAgendamento.CANCELADO
        ).order_by(Agendamento.data_hora.asc()).all()
        
        return jsonify({
            'agendamentos': [agendamento.to_dict() for agendamento in agendamentos],
            'total': len(agendamentos)
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500