from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User, TipoUsuario
from database import db
from sqlalchemy.exc import IntegrityError

user_bp = Blueprint('users', __name__)

@user_bp.route('', methods=['POST'])
@jwt_required()
def create_user():
    """Criar novo usuário"""
    try:
        data = request.get_json()
        
        # Validações básicas
        required_fields = ['nome', 'email', 'senha', 'tipo']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'erro': f'{field} é obrigatório'}), 400
        
        # Verificar se tipo é válido
        try:
            tipo_usuario = TipoUsuario(data['tipo'])
        except ValueError:
            return jsonify({'erro': 'Tipo de usuário inválido'}), 400
        
        # Criar usuário
        user = User(
            nome=data['nome'],
            email=data['email'],
            tipo=tipo_usuario,
            telefone=data.get('telefone'),
            departamento=data.get('departamento'),
            ativo=data.get('ativo', True)
        )
        
        user.set_senha(data['senha'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify(user.to_dict()), 201
        
    except IntegrityError:
        db.session.rollback()
        return jsonify({'erro': 'Email já está em uso'}), 409
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@user_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Obter usuário por ID"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        
        return jsonify(user.to_dict()), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@user_bp.route('', methods=['GET'])
@jwt_required()
def list_users():
    """Listar usuários com paginação"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        ativo = request.args.get('ativo', type=bool)
        tipo = request.args.get('tipo')
        
        query = User.query
        
        # Filtros
        if ativo is not None:
            query = query.filter(User.ativo == ativo)
        
        if tipo:
            try:
                tipo_enum = TipoUsuario(tipo)
                query = query.filter(User.tipo == tipo_enum)
            except ValueError:
                return jsonify({'erro': 'Tipo de usuário inválido'}), 400
        
        # Paginação
        users = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'usuarios': [user.to_dict() for user in users.items],
            'total': users.total,
            'pages': users.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@user_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """Atualizar usuário"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        
        data = request.get_json()
        
        # Campos atualizáveis
        if 'nome' in data:
            user.nome = data['nome']
        if 'email' in data:
            user.email = data['email']
        if 'telefone' in data:
            user.telefone = data['telefone']
        if 'departamento' in data:
            user.departamento = data['departamento']
        if 'ativo' in data:
            user.ativo = data['ativo']
        if 'tipo' in data:
            try:
                user.tipo = TipoUsuario(data['tipo'])
            except ValueError:
                return jsonify({'erro': 'Tipo de usuário inválido'}), 400
        
        # Atualizar senha se fornecida
        if 'senha' in data:
            user.set_senha(data['senha'])
        
        db.session.commit()
        
        return jsonify(user.to_dict()), 200
        
    except IntegrityError:
        db.session.rollback()
        return jsonify({'erro': 'Email já está em uso'}), 409
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500

@user_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """Desativar usuário (soft delete)"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
        
        user.ativo = False
        db.session.commit()
        
        return jsonify({'mensagem': 'Usuário desativado com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': str(e)}), 500