from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.lead import Lead, StatusLead, OrigemLead, NivelQualificacao
from models.user import User
from database import db
from datetime import datetime

lead_bp = Blueprint('leads', __name__)

@lead_bp.route('', methods=['POST'])
@jwt_required()
def create_lead():
    """Criar novo lead"""
    try:
        data = request.get_json()
        current_user_id = get_jwt_identity()
        
        # Validações básicas
        required_fields = ['nome', 'email']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'erro': f'{field} é obrigatório'}), 400
        
        # Validar enums se fornecidos
        origem = OrigemLead.WEBSITE  # padrão
        if 'origem' in data:
            try:
                origem = OrigemLead(data['origem'])
            except ValueError:
                return jsonify({'erro': 'Origem inválida'}), 400
        
        # Criar lead
        lead = Lead(
            nome=data['nome'],
            email=data['email'],
            telefone=data.get('telefone'),
            empresa=data.get('empresa'),
            cargo=data.get('cargo'),
            origem=origem,
            responsavel_id=data.get('responsavel_id', current_user_id),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(lead)
        db.session.commit()
        
        return jsonify(lead.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('', methods=['GET'])
@jwt_required()
def list_leads():
    """Listar leads com filtros e paginação"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        origem = request.args.get('origem')
        responsavel_id = request.args.get('responsavel_id', type=int)
        qualificacao = request.args.get('qualificacao')
        
        query = Lead.query
        
        # Filtros
        if status:
            try:
                status_enum = StatusLead(status)
                query = query.filter(Lead.status == status_enum)
            except ValueError:
                return jsonify({'erro': 'Status inválido'}), 400
        
        if origem:
            try:
                origem_enum = OrigemLead(origem)
                query = query.filter(Lead.origem == origem_enum)
            except ValueError:
                return jsonify({'erro': 'Origem inválida'}), 400
        
        if responsavel_id:
            query = query.filter(Lead.responsavel_id == responsavel_id)
        
        if qualificacao:
            try:
                qual_enum = NivelQualificacao(qualificacao)
                query = query.filter(Lead.qualificacao == qual_enum)
            except ValueError:
                return jsonify({'erro': 'Nível de qualificação inválido'}), 400
        
        # Ordenação por data de criação (mais recentes primeiro)
        query = query.order_by(Lead.data_criacao.desc())
        
        # Paginação
        leads = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'leads': [lead.to_dict() for lead in leads.items],
            'total': leads.total,
            'pages': leads.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('/<int:lead_id>', methods=['GET'])
@jwt_required()
def get_lead(lead_id):
    """Obter lead por ID"""
    try:
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        return jsonify(lead.to_dict()), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('/<int:lead_id>', methods=['PUT'])
@jwt_required()
def update_lead(lead_id):
    """Atualizar lead"""
    try:
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        data = request.get_json()
        
        # Campos atualizáveis
        if 'nome' in data:
            lead.nome = data['nome']
        if 'email' in data:
            lead.email = data['email']
        if 'telefone' in data:
            lead.telefone = data['telefone']
        if 'empresa' in data:
            lead.empresa = data['empresa']
        if 'cargo' in data:
            lead.cargo = data['cargo']
        if 'observacoes' in data:
            lead.observacoes = data['observacoes']
        if 'responsavel_id' in data:
            lead.responsavel_id = data['responsavel_id']
        
        # Atualizar enums se fornecidos
        if 'origem' in data:
            try:
                lead.origem = OrigemLead(data['origem'])
            except ValueError:
                return jsonify({'erro': 'Origem inválida'}), 400
        
        if 'status' in data:
            try:
                lead.status = StatusLead(data['status'])
            except ValueError:
                return jsonify({'erro': 'Status inválido'}), 400
        
        lead.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        return jsonify(lead.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('/<int:lead_id>/qualificar', methods=['POST'])
@jwt_required()
def qualify_lead(lead_id):
    """Qualificar lead"""
    try:
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        data = request.get_json()
        
        if not data.get('qualificacao'):
            return jsonify({'erro': 'Nível de qualificação é obrigatório'}), 400
        
        try:
            qualificacao = NivelQualificacao(data['qualificacao'])
        except ValueError:
            return jsonify({'erro': 'Nível de qualificação inválido'}), 400
        
        observacoes = data.get('observacoes', '')
        
        lead.atualizar_qualificacao(qualificacao, observacoes)
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Lead qualificado com sucesso',
            'lead': lead.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('/<int:lead_id>/mover-funil', methods=['POST'])
@jwt_required()
def move_lead_in_funnel(lead_id):
    """Mover lead no funil de vendas"""
    try:
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        data = request.get_json()
        
        if not data.get('novo_status'):
            return jsonify({'erro': 'Novo status é obrigatório'}), 400
        
        try:
            novo_status = StatusLead(data['novo_status'])
        except ValueError:
            return jsonify({'erro': 'Status inválido'}), 400
        
        observacoes = data.get('observacoes', '')
        
        lead.mover_funil(novo_status, observacoes)
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Lead movido no funil com sucesso',
            'lead': lead.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@lead_bp.route('/<int:lead_id>/tempo-funil', methods=['GET'])
@jwt_required()
def get_lead_funnel_time(lead_id):
    """Obter tempo do lead no funil"""
    try:
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        tempo_funil = lead.calcular_tempo_funil()
        
        return jsonify({
            'lead_id': lead_id,
            'tempo_funil_dias': tempo_funil
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500