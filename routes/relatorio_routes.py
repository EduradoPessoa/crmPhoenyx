from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.lead import Lead, StatusLead, OrigemLead, NivelQualificacao
from models.agendamento import Agendamento, StatusAgendamento
from models.user import User
from database import db
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_

relatorio_bp = Blueprint('relatorios', __name__)

@relatorio_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    """Dashboard com métricas principais"""
    try:
        current_user_id = get_jwt_identity()
        
        # Período padrão: últimos 30 dias
        data_inicio = datetime.utcnow() - timedelta(days=30)
        
        # Total de leads
        total_leads = Lead.query.count()
        
        # Leads por status
        leads_por_status = db.session.query(
            Lead.status,
            func.count(Lead.id)
        ).group_by(Lead.status).all()
        
        # Leads criados no período
        leads_periodo = Lead.query.filter(
            Lead.data_criacao >= data_inicio
        ).count()
        
        # Taxa de conversão (leads convertidos / total de leads)
        leads_convertidos = Lead.query.filter(
            Lead.status == StatusLead.CONVERTIDO
        ).count()
        
        taxa_conversao = (leads_convertidos / total_leads * 100) if total_leads > 0 else 0
        
        # Agendamentos do usuário atual
        agendamentos_hoje = Agendamento.query.filter(
            Agendamento.responsavel_id == current_user_id,
            func.date(Agendamento.data_hora) == datetime.utcnow().date(),
            Agendamento.status != StatusAgendamento.CANCELADO
        ).count()
        
        # Leads por origem
        leads_por_origem = db.session.query(
            Lead.origem,
            func.count(Lead.id)
        ).group_by(Lead.origem).all()
        
        # Top 5 usuários com mais leads
        top_usuarios = db.session.query(
            User.nome,
            func.count(Lead.id).label('total_leads')
        ).join(Lead, User.id == Lead.responsavel_id)\
         .group_by(User.id, User.nome)\
         .order_by(func.count(Lead.id).desc())\
         .limit(5).all()
        
        return jsonify({
            'resumo': {
                'total_leads': total_leads,
                'leads_periodo': leads_periodo,
                'taxa_conversao': round(taxa_conversao, 2),
                'agendamentos_hoje': agendamentos_hoje
            },
            'leads_por_status': {
                status.value: count for status, count in leads_por_status
            },
            'leads_por_origem': {
                origem.value: count for origem, count in leads_por_origem
            },
            'top_usuarios': [
                {'nome': nome, 'total_leads': total}
                for nome, total in top_usuarios
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@relatorio_bp.route('/leads', methods=['GET'])
@jwt_required()
def relatorio_leads():
    """Relatório detalhado de leads"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        responsavel_id = request.args.get('responsavel_id', type=int)
        origem = request.args.get('origem')
        status = request.args.get('status')
        
        query = Lead.query
        
        # Aplicar filtros
        if data_inicio:
            try:
                dt_inicio = datetime.fromisoformat(data_inicio.replace('Z', '+00:00'))
                query = query.filter(Lead.data_criacao >= dt_inicio)
            except ValueError:
                return jsonify({'erro': 'Formato de data de início inválido'}), 400
        
        if data_fim:
            try:
                dt_fim = datetime.fromisoformat(data_fim.replace('Z', '+00:00'))
                query = query.filter(Lead.data_criacao <= dt_fim)
            except ValueError:
                return jsonify({'erro': 'Formato de data de fim inválido'}), 400
        
        if responsavel_id:
            query = query.filter(Lead.responsavel_id == responsavel_id)
        
        if origem:
            try:
                origem_enum = OrigemLead(origem)
                query = query.filter(Lead.origem == origem_enum)
            except ValueError:
                return jsonify({'erro': 'Origem inválida'}), 400
        
        if status:
            try:
                status_enum = StatusLead(status)
                query = query.filter(Lead.status == status_enum)
            except ValueError:
                return jsonify({'erro': 'Status inválido'}), 400
        
        # Estatísticas
        total_leads = query.count()
        
        # Leads por status no período filtrado
        leads_status = query.with_entities(
            Lead.status,
            func.count(Lead.id)
        ).group_by(Lead.status).all()
        
        # Leads por qualificação
        leads_qualificacao = query.filter(
            Lead.qualificacao.isnot(None)
        ).with_entities(
            Lead.qualificacao,
            func.count(Lead.id)
        ).group_by(Lead.qualificacao).all()
        
        # Tempo médio no funil
        leads_convertidos = query.filter(
            Lead.status == StatusLead.CONVERTIDO
        ).all()
        
        tempo_medio_funil = 0
        if leads_convertidos:
            tempos = [lead.calcular_tempo_funil() for lead in leads_convertidos]
            tempo_medio_funil = sum(tempos) / len(tempos)
        
        # Evolução mensal
        evolucao_mensal = db.session.query(
            func.date_trunc('month', Lead.data_criacao).label('mes'),
            func.count(Lead.id).label('total')
        ).filter(
            Lead.data_criacao >= (datetime.utcnow() - timedelta(days=365))
        ).group_by(
            func.date_trunc('month', Lead.data_criacao)
        ).order_by('mes').all()
        
        return jsonify({
            'resumo': {
                'total_leads': total_leads,
                'tempo_medio_funil_dias': round(tempo_medio_funil, 1)
            },
            'leads_por_status': {
                status.value: count for status, count in leads_status
            },
            'leads_por_qualificacao': {
                qual.value: count for qual, count in leads_qualificacao
            },
            'evolucao_mensal': [
                {
                    'mes': mes.strftime('%Y-%m'),
                    'total': total
                }
                for mes, total in evolucao_mensal
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@relatorio_bp.route('/agendamentos', methods=['GET'])
@jwt_required()
def relatorio_agendamentos():
    """Relatório de agendamentos"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        responsavel_id = request.args.get('responsavel_id', type=int)
        
        query = Agendamento.query
        
        # Aplicar filtros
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
        
        if responsavel_id:
            query = query.filter(Agendamento.responsavel_id == responsavel_id)
        
        # Estatísticas
        total_agendamentos = query.count()
        
        # Agendamentos por status
        agend_status = query.with_entities(
            Agendamento.status,
            func.count(Agendamento.id)
        ).group_by(Agendamento.status).all()
        
        # Agendamentos por tipo
        agend_tipo = query.with_entities(
            Agendamento.tipo,
            func.count(Agendamento.id)
        ).group_by(Agendamento.tipo).all()
        
        # Taxa de comparecimento
        agend_realizados = query.filter(
            Agendamento.status == StatusAgendamento.REALIZADO
        ).count()
        
        taxa_comparecimento = (agend_realizados / total_agendamentos * 100) if total_agendamentos > 0 else 0
        
        # Próximos agendamentos (próximos 7 dias)
        proximos = Agendamento.query.filter(
            Agendamento.data_hora >= datetime.utcnow(),
            Agendamento.data_hora <= datetime.utcnow() + timedelta(days=7),
            Agendamento.status == StatusAgendamento.AGENDADO
        ).order_by(Agendamento.data_hora.asc()).limit(10).all()
        
        return jsonify({
            'resumo': {
                'total_agendamentos': total_agendamentos,
                'taxa_comparecimento': round(taxa_comparecimento, 2)
            },
            'agendamentos_por_status': {
                status.value: count for status, count in agend_status
            },
            'agendamentos_por_tipo': {
                tipo.value: count for tipo, count in agend_tipo
            },
            'proximos_agendamentos': [
                agend.to_dict() for agend in proximos
            ]
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@relatorio_bp.route('/performance', methods=['GET'])
@jwt_required()
def relatorio_performance():
    """Relatório de performance por usuário"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        # Filtros de data
        filtros_data = []
        if data_inicio:
            try:
                dt_inicio = datetime.fromisoformat(data_inicio.replace('Z', '+00:00'))
                filtros_data.append(Lead.data_criacao >= dt_inicio)
            except ValueError:
                return jsonify({'erro': 'Formato de data de início inválido'}), 400
        
        if data_fim:
            try:
                dt_fim = datetime.fromisoformat(data_fim.replace('Z', '+00:00'))
                filtros_data.append(Lead.data_criacao <= dt_fim)
            except ValueError:
                return jsonify({'erro': 'Formato de data de fim inválido'}), 400
        
        # Performance por usuário
        query_base = db.session.query(
            User.id,
            User.nome,
            func.count(Lead.id).label('total_leads'),
            func.count(
                func.nullif(Lead.status != StatusLead.CONVERTIDO, True)
            ).label('leads_convertidos')
        ).outerjoin(Lead, User.id == Lead.responsavel_id)
        
        if filtros_data:
            query_base = query_base.filter(and_(*filtros_data))
        
        performance = query_base.group_by(
            User.id, User.nome
        ).order_by(
            func.count(Lead.id).desc()
        ).all()
        
        # Calcular taxa de conversão por usuário
        resultado = []
        for user_id, nome, total_leads, leads_convertidos in performance:
            taxa_conversao = (leads_convertidos / total_leads * 100) if total_leads > 0 else 0
            
            resultado.append({
                'usuario_id': user_id,
                'nome': nome,
                'total_leads': total_leads,
                'leads_convertidos': leads_convertidos,
                'taxa_conversao': round(taxa_conversao, 2)
            })
        
        return jsonify({
            'performance_usuarios': resultado
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@relatorio_bp.route('/exportar/leads', methods=['GET'])
@jwt_required()
def exportar_leads():
    """Exportar dados de leads (formato JSON)"""
    try:
        # Parâmetros de filtro (mesmos do relatório de leads)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        responsavel_id = request.args.get('responsavel_id', type=int)
        origem = request.args.get('origem')
        status = request.args.get('status')
        
        query = Lead.query
        
        # Aplicar filtros (mesmo código do relatório de leads)
        if data_inicio:
            try:
                dt_inicio = datetime.fromisoformat(data_inicio.replace('Z', '+00:00'))
                query = query.filter(Lead.data_criacao >= dt_inicio)
            except ValueError:
                return jsonify({'erro': 'Formato de data de início inválido'}), 400
        
        if data_fim:
            try:
                dt_fim = datetime.fromisoformat(data_fim.replace('Z', '+00:00'))
                query = query.filter(Lead.data_criacao <= dt_fim)
            except ValueError:
                return jsonify({'erro': 'Formato de data de fim inválido'}), 400
        
        if responsavel_id:
            query = query.filter(Lead.responsavel_id == responsavel_id)
        
        if origem:
            try:
                origem_enum = OrigemLead(origem)
                query = query.filter(Lead.origem == origem_enum)
            except ValueError:
                return jsonify({'erro': 'Origem inválida'}), 400
        
        if status:
            try:
                status_enum = StatusLead(status)
                query = query.filter(Lead.status == status_enum)
            except ValueError:
                return jsonify({'erro': 'Status inválido'}), 400
        
        # Obter todos os leads
        leads = query.order_by(Lead.data_criacao.desc()).all()
        
        return jsonify({
            'leads': [lead.to_dict() for lead in leads],
            'total': len(leads),
            'data_exportacao': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500