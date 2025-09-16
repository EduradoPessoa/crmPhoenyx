from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.nota import Nota, TipoNota
from models.lead import Lead
from models.user import User
from database import db
from datetime import datetime

nota_bp = Blueprint('notas', __name__)

@nota_bp.route('', methods=['POST'])
@jwt_required()
def create_nota():
    """Criar nova nota/interação"""
    try:
        data = request.get_json()
        current_user_id = get_jwt_identity()
        
        # Validações básicas
        required_fields = ['titulo', 'conteudo', 'tipo', 'lead_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'erro': f'{field} é obrigatório'}), 400
        
        # Verificar se o lead existe
        lead = Lead.query.get(data['lead_id'])
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        # Validar tipo de nota
        try:
            tipo_nota = TipoNota(data['tipo'])
        except ValueError:
            return jsonify({'erro': 'Tipo de nota inválido'}), 400
        
        # Validar data de interação se fornecida
        data_interacao = None
        if 'data_interacao' in data:
            try:
                data_interacao = datetime.fromisoformat(data['data_interacao'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'erro': 'Formato de data de interação inválido'}), 400
        
        # Criar nota
        nota = Nota(
            titulo=data['titulo'],
            conteudo=data['conteudo'],
            tipo=tipo_nota,
            lead_id=data['lead_id'],
            autor_id=current_user_id,
            data_interacao=data_interacao,
            duracao_minutos=data.get('duracao_minutos'),
            importante=data.get('importante', False),
            privada=data.get('privada', False)
        )
        
        # Anexos se fornecidos
        if 'anexos' in data and isinstance(data['anexos'], list):
            nota.anexos = data['anexos']
        
        db.session.add(nota)
        db.session.commit()
        
        return jsonify(nota.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('', methods=['GET'])
@jwt_required()
def list_notas():
    """Listar notas com filtros e paginação"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        lead_id = request.args.get('lead_id', type=int)
        tipo = request.args.get('tipo')
        autor_id = request.args.get('autor_id', type=int)
        importante = request.args.get('importante', type=bool)
        privada = request.args.get('privada', type=bool)
        current_user_id = get_jwt_identity()
        
        query = Nota.query
        
        # Filtros
        if lead_id:
            query = query.filter(Nota.lead_id == lead_id)
        
        if tipo:
            try:
                tipo_enum = TipoNota(tipo)
                query = query.filter(Nota.tipo == tipo_enum)
            except ValueError:
                return jsonify({'erro': 'Tipo de nota inválido'}), 400
        
        if autor_id:
            query = query.filter(Nota.autor_id == autor_id)
        
        if importante is not None:
            query = query.filter(Nota.importante == importante)
        
        # Filtro de privacidade: usuário só vê suas próprias notas privadas
        if privada is not None:
            if privada:
                query = query.filter(Nota.privada == True, Nota.autor_id == current_user_id)
            else:
                query = query.filter(Nota.privada == False)
        else:
            # Por padrão, mostrar notas públicas + notas privadas do usuário atual
            query = query.filter(
                db.or_(
                    Nota.privada == False,
                    db.and_(Nota.privada == True, Nota.autor_id == current_user_id)
                )
            )
        
        # Ordenação por data de criação (mais recentes primeiro)
        query = query.order_by(Nota.data_criacao.desc())
        
        # Paginação
        notas = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'notas': [nota.to_dict() for nota in notas.items],
            'total': notas.total,
            'pages': notas.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/<int:nota_id>', methods=['GET'])
@jwt_required()
def get_nota(nota_id):
    """Obter nota por ID"""
    try:
        current_user_id = get_jwt_identity()
        nota = Nota.query.get(nota_id)
        
        if not nota:
            return jsonify({'erro': 'Nota não encontrada'}), 404
        
        # Verificar se o usuário pode ver a nota (se for privada, só o autor pode ver)
        if nota.privada and nota.autor_id != current_user_id:
            return jsonify({'erro': 'Acesso negado'}), 403
        
        return jsonify(nota.to_dict()), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/<int:nota_id>', methods=['PUT'])
@jwt_required()
def update_nota(nota_id):
    """Atualizar nota"""
    try:
        current_user_id = get_jwt_identity()
        nota = Nota.query.get(nota_id)
        
        if not nota:
            return jsonify({'erro': 'Nota não encontrada'}), 404
        
        # Verificar se o usuário é o autor da nota
        if nota.autor_id != current_user_id:
            return jsonify({'erro': 'Apenas o autor pode editar a nota'}), 403
        
        data = request.get_json()
        
        # Campos atualizáveis
        if 'titulo' in data:
            nota.titulo = data['titulo']
        if 'conteudo' in data:
            nota.conteudo = data['conteudo']
        if 'importante' in data:
            nota.importante = data['importante']
        if 'privada' in data:
            nota.privada = data['privada']
        if 'duracao_minutos' in data:
            nota.duracao_minutos = data['duracao_minutos']
        if 'anexos' in data and isinstance(data['anexos'], list):
            nota.anexos = data['anexos']
        
        # Atualizar tipo se fornecido
        if 'tipo' in data:
            try:
                nota.tipo = TipoNota(data['tipo'])
            except ValueError:
                return jsonify({'erro': 'Tipo de nota inválido'}), 400
        
        # Atualizar data de interação se fornecida
        if 'data_interacao' in data:
            try:
                nota.data_interacao = datetime.fromisoformat(data['data_interacao'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'erro': 'Formato de data de interação inválido'}), 400
        
        nota.data_atualizacao = datetime.utcnow()
        db.session.commit()
        
        return jsonify(nota.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/<int:nota_id>', methods=['DELETE'])
@jwt_required()
def delete_nota(nota_id):
    """Deletar nota"""
    try:
        current_user_id = get_jwt_identity()
        nota = Nota.query.get(nota_id)
        
        if not nota:
            return jsonify({'erro': 'Nota não encontrada'}), 404
        
        # Verificar se o usuário é o autor da nota
        if nota.autor_id != current_user_id:
            return jsonify({'erro': 'Apenas o autor pode deletar a nota'}), 403
        
        db.session.delete(nota)
        db.session.commit()
        
        return jsonify({'mensagem': 'Nota deletada com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/lead/<int:lead_id>', methods=['GET'])
@jwt_required()
def get_notas_by_lead(lead_id):
    """Obter todas as notas de um lead específico"""
    try:
        current_user_id = get_jwt_identity()
        
        # Verificar se o lead existe
        lead = Lead.query.get(lead_id)
        if not lead:
            return jsonify({'erro': 'Lead não encontrado'}), 404
        
        # Buscar notas do lead (públicas + privadas do usuário atual)
        notas = Nota.query.filter(
            Nota.lead_id == lead_id,
            db.or_(
                Nota.privada == False,
                db.and_(Nota.privada == True, Nota.autor_id == current_user_id)
            )
        ).order_by(Nota.data_criacao.desc()).all()
        
        return jsonify({
            'lead': lead.to_dict(),
            'notas': [nota.to_dict() for nota in notas],
            'total': len(notas)
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/importantes', methods=['GET'])
@jwt_required()
def get_notas_importantes():
    """Obter notas marcadas como importantes"""
    try:
        current_user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Buscar notas importantes (públicas + privadas do usuário atual)
        query = Nota.query.filter(
            Nota.importante == True,
            db.or_(
                Nota.privada == False,
                db.and_(Nota.privada == True, Nota.autor_id == current_user_id)
            )
        ).order_by(Nota.data_criacao.desc())
        
        # Paginação
        notas = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'notas': [nota.to_dict() for nota in notas.items],
            'total': notas.total,
            'pages': notas.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@nota_bp.route('/tipos', methods=['GET'])
@jwt_required()
def get_tipos_nota():
    """Obter lista de tipos de nota disponíveis"""
    try:
        tipos = [{'value': tipo.value, 'label': tipo.value.replace('_', ' ').title()} for tipo in TipoNota]
        return jsonify({'tipos': tipos}), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500