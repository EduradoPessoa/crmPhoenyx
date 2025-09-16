import pytest
from datetime import datetime, timedelta
from models.lead import Lead, StatusLead, QualificacaoLead
from models.agendamento import Agendamento, StatusAgendamento
from models.nota import Nota, TipoNota
from models.user import User


class TestRelatoriosAPI:
    """Testes para as APIs de relatórios e dashboard"""

    def test_dashboard_metricas_gerais(self, client, auth_headers, app):
        """Teste métricas gerais do dashboard"""
        # Criar dados de teste
        with app.app_context():
            from app import db
            user = User.query.first()
            
            # Criar leads em diferentes status
            lead_novo = Lead(
                nome='Lead Novo',
                email='novo@test.com',
                telefone='11999999999',
                status=StatusLead.NOVO,
                responsavel_id=user.id
            )
            lead_qualificado = Lead(
                nome='Lead Qualificado',
                email='qualificado@test.com',
                telefone='11888888888',
                status=StatusLead.QUALIFICADO,
                qualificacao=QualificacaoLead.QUENTE,
                responsavel_id=user.id
            )
            lead_convertido = Lead(
                nome='Lead Convertido',
                email='convertido@test.com',
                telefone='11777777777',
                status=StatusLead.CONVERTIDO,
                responsavel_id=user.id
            )
            
            db.session.add_all([lead_novo, lead_qualificado, lead_convertido])
            db.session.commit()
        
        response = client.get('/api/dashboard/metricas', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Verificar estrutura das métricas
        assert 'total_leads' in json_data
        assert 'leads_novos' in json_data
        assert 'leads_qualificados' in json_data
        assert 'leads_convertidos' in json_data
        assert 'taxa_conversao' in json_data
        assert 'agendamentos_hoje' in json_data
        assert 'notas_hoje' in json_data
        
        # Verificar valores
        assert json_data['total_leads'] >= 3
        assert json_data['leads_novos'] >= 1
        assert json_data['leads_qualificados'] >= 1
        assert json_data['leads_convertidos'] >= 1
        assert isinstance(json_data['taxa_conversao'], (int, float))

    def test_relatorio_funil_vendas(self, client, auth_headers, app):
        """Teste relatório do funil de vendas"""
        response = client.get('/api/relatorios/funil', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Verificar estrutura do funil
        assert 'funil' in json_data
        assert 'total_leads' in json_data
        
        funil = json_data['funil']
        assert 'NOVO' in funil
        assert 'QUALIFICADO' in funil
        assert 'PROPOSTA' in funil
        assert 'NEGOCIACAO' in funil
        assert 'CONVERTIDO' in funil
        assert 'PERDIDO' in funil
        
        # Verificar se cada status tem as informações necessárias
        for status, dados in funil.items():
            assert 'quantidade' in dados
            assert 'percentual' in dados
            assert isinstance(dados['quantidade'], int)
            assert isinstance(dados['percentual'], (int, float))

    def test_relatorio_funil_com_periodo(self, client, auth_headers):
        """Teste relatório do funil com filtro de período"""
        data_inicio = (datetime.now() - timedelta(days=30)).date().isoformat()
        data_fim = datetime.now().date().isoformat()
        
        response = client.get(
            f'/api/relatorios/funil?data_inicio={data_inicio}&data_fim={data_fim}',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert 'funil' in json_data
        assert 'periodo' in json_data
        assert json_data['periodo']['inicio'] == data_inicio
        assert json_data['periodo']['fim'] == data_fim

    def test_relatorio_performance_vendedores(self, client, auth_headers, app):
        """Teste relatório de performance dos vendedores"""
        response = client.get('/api/relatorios/vendedores', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'vendedores' in json_data
        assert isinstance(json_data['vendedores'], list)
        
        # Se houver vendedores, verificar estrutura
        if json_data['vendedores']:
            vendedor = json_data['vendedores'][0]
            assert 'id' in vendedor
            assert 'nome' in vendedor
            assert 'email' in vendedor
            assert 'total_leads' in vendedor
            assert 'leads_convertidos' in vendedor
            assert 'taxa_conversao' in vendedor
            assert 'agendamentos_realizados' in vendedor
            assert 'notas_criadas' in vendedor

    def test_relatorio_leads_por_origem(self, client, auth_headers, app):
        """Teste relatório de leads por origem"""
        # Criar leads com diferentes origens
        with app.app_context():
            from app import db
            user = User.query.first()
            
            lead_site = Lead(
                nome='Lead Site',
                email='site@test.com',
                telefone='11999999999',
                origem='Site',
                responsavel_id=user.id
            )
            lead_facebook = Lead(
                nome='Lead Facebook',
                email='facebook@test.com',
                telefone='11888888888',
                origem='Facebook',
                responsavel_id=user.id
            )
            
            db.session.add_all([lead_site, lead_facebook])
            db.session.commit()
        
        response = client.get('/api/relatorios/leads/origem', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'origens' in json_data
        assert isinstance(json_data['origens'], dict)
        
        # Verificar se as origens criadas estão presentes
        origens = json_data['origens']
        assert 'Site' in origens or 'Facebook' in origens
        
        # Verificar estrutura dos dados de origem
        for origem, dados in origens.items():
            assert 'quantidade' in dados
            assert 'percentual' in dados

    def test_relatorio_conversao_temporal(self, client, auth_headers):
        """Teste relatório de conversão temporal"""
        response = client.get('/api/relatorios/conversao/temporal', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'conversoes' in json_data
        assert isinstance(json_data['conversoes'], list)
        
        # Se houver dados, verificar estrutura
        if json_data['conversoes']:
            conversao = json_data['conversoes'][0]
            assert 'data' in conversao
            assert 'leads_criados' in conversao
            assert 'leads_convertidos' in conversao
            assert 'taxa_conversao' in conversao

    def test_relatorio_agendamentos_status(self, client, auth_headers, app):
        """Teste relatório de agendamentos por status"""
        # Criar agendamentos com diferentes status
        with app.app_context():
            from app import db
            user = User.query.first()
            lead = Lead.query.first()
            
            agendamento_agendado = Agendamento(
                lead_id=lead.id,
                responsavel_id=user.id,
                data_agendamento=datetime.now() + timedelta(days=1),
                tipo='Reunião',
                descricao='Reunião agendada',
                status=StatusAgendamento.AGENDADO
            )
            agendamento_realizado = Agendamento(
                lead_id=lead.id,
                responsavel_id=user.id,
                data_agendamento=datetime.now() - timedelta(days=1),
                tipo='Ligação',
                descricao='Ligação realizada',
                status=StatusAgendamento.REALIZADO
            )
            
            db.session.add_all([agendamento_agendado, agendamento_realizado])
            db.session.commit()
        
        response = client.get('/api/relatorios/agendamentos/status', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'agendamentos' in json_data
        agendamentos = json_data['agendamentos']
        
        assert 'AGENDADO' in agendamentos
        assert 'REALIZADO' in agendamentos
        assert 'CANCELADO' in agendamentos
        
        # Verificar estrutura
        for status, dados in agendamentos.items():
            assert 'quantidade' in dados
            assert 'percentual' in dados

    def test_relatorio_notas_por_tipo(self, client, auth_headers, app):
        """Teste relatório de notas por tipo"""
        response = client.get('/api/relatorios/notas/tipos', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'tipos' in json_data
        tipos = json_data['tipos']
        
        # Verificar se os tipos de nota estão presentes
        tipos_esperados = ['LIGACAO', 'EMAIL', 'REUNIAO', 'WHATSAPP', 'OBSERVACAO']
        for tipo in tipos_esperados:
            if tipo in tipos:
                assert 'quantidade' in tipos[tipo]
                assert 'percentual' in tipos[tipo]

    def test_relatorio_leads_qualificacao(self, client, auth_headers, app):
        """Teste relatório de leads por qualificação"""
        # Criar leads com diferentes qualificações
        with app.app_context():
            from app import db
            user = User.query.first()
            
            lead_quente = Lead(
                nome='Lead Quente',
                email='quente@test.com',
                telefone='11999999999',
                qualificacao=QualificacaoLead.QUENTE,
                responsavel_id=user.id
            )
            lead_morno = Lead(
                nome='Lead Morno',
                email='morno@test.com',
                telefone='11888888888',
                qualificacao=QualificacaoLead.MORNO,
                responsavel_id=user.id
            )
            
            db.session.add_all([lead_quente, lead_morno])
            db.session.commit()
        
        response = client.get('/api/relatorios/leads/qualificacao', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'qualificacoes' in json_data
        qualificacoes = json_data['qualificacoes']
        
        # Verificar estrutura
        for qualificacao, dados in qualificacoes.items():
            assert 'quantidade' in dados
            assert 'percentual' in dados

    def test_relatorio_tempo_medio_conversao(self, client, auth_headers, app):
        """Teste relatório de tempo médio de conversão"""
        response = client.get('/api/relatorios/tempo-conversao', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'tempo_medio_dias' in json_data
        assert 'leads_convertidos' in json_data
        assert 'detalhes_por_origem' in json_data
        
        assert isinstance(json_data['tempo_medio_dias'], (int, float, type(None)))
        assert isinstance(json_data['leads_convertidos'], int)
        assert isinstance(json_data['detalhes_por_origem'], dict)

    def test_relatorio_atividades_recentes(self, client, auth_headers):
        """Teste relatório de atividades recentes"""
        response = client.get('/api/relatorios/atividades-recentes', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'atividades' in json_data
        assert isinstance(json_data['atividades'], list)
        
        # Se houver atividades, verificar estrutura
        if json_data['atividades']:
            atividade = json_data['atividades'][0]
            assert 'tipo' in atividade
            assert 'descricao' in atividade
            assert 'data' in atividade
            assert 'usuario' in atividade
            assert 'lead' in atividade

    def test_relatorio_metas_vendedores(self, client, auth_headers):
        """Teste relatório de metas dos vendedores"""
        response = client.get('/api/relatorios/metas', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'metas' in json_data
        assert isinstance(json_data['metas'], list)
        
        # Se houver metas, verificar estrutura
        if json_data['metas']:
            meta = json_data['metas'][0]
            assert 'vendedor' in meta
            assert 'meta_leads' in meta
            assert 'leads_atingidos' in meta
            assert 'percentual_atingido' in meta
            assert 'meta_conversoes' in meta
            assert 'conversoes_atingidas' in meta

    def test_relatorio_sem_autenticacao(self, client):
        """Teste acesso a relatórios sem autenticação"""
        endpoints = [
            '/api/dashboard/metricas',
            '/api/relatorios/funil',
            '/api/relatorios/vendedores',
            '/api/relatorios/leads/origem'
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 401

    def test_relatorio_filtro_data_invalida(self, client, auth_headers):
        """Teste relatório com filtro de data inválida"""
        response = client.get(
            '/api/relatorios/funil?data_inicio=2024-13-01&data_fim=2024-12-31',
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert 'Data inválida' in response.get_json()['message']

    def test_relatorio_periodo_futuro(self, client, auth_headers):
        """Teste relatório com período futuro"""
        data_inicio = (datetime.now() + timedelta(days=1)).date().isoformat()
        data_fim = (datetime.now() + timedelta(days=30)).date().isoformat()
        
        response = client.get(
            f'/api/relatorios/funil?data_inicio={data_inicio}&data_fim={data_fim}',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        # Deve retornar dados vazios ou com valores zero
        assert 'funil' in json_data
        assert json_data['total_leads'] == 0

    def test_exportar_relatorio_csv(self, client, auth_headers):
        """Teste exportação de relatório em CSV"""
        response = client.get('/api/relatorios/leads/exportar?formato=csv', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.content_type == 'text/csv; charset=utf-8'
        assert 'attachment' in response.headers.get('Content-Disposition', '')

    def test_exportar_relatorio_excel(self, client, auth_headers):
        """Teste exportação de relatório em Excel"""
        response = client.get('/api/relatorios/leads/exportar?formato=xlsx', headers=auth_headers)
        
        assert response.status_code == 200
        assert 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' in response.content_type
        assert 'attachment' in response.headers.get('Content-Disposition', '')

    def test_dashboard_widgets_personalizados(self, client, auth_headers):
        """Teste widgets personalizados do dashboard"""
        response = client.get('/api/dashboard/widgets', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'widgets' in json_data
        widgets = json_data['widgets']
        
        # Verificar widgets esperados
        widgets_esperados = ['leads_hoje', 'conversoes_semana', 'agendamentos_pendentes', 'top_vendedores']
        for widget in widgets_esperados:
            if widget in widgets:
                assert 'titulo' in widgets[widget]
                assert 'valor' in widgets[widget]
                assert 'tipo' in widgets[widget]

    def test_relatorio_comparativo_periodos(self, client, auth_headers):
        """Teste relatório comparativo entre períodos"""
        response = client.get('/api/relatorios/comparativo?periodo_atual=30&periodo_anterior=30', headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        
        assert 'periodo_atual' in json_data
        assert 'periodo_anterior' in json_data
        assert 'comparacao' in json_data
        
        comparacao = json_data['comparacao']
        assert 'leads' in comparacao
        assert 'conversoes' in comparacao
        assert 'agendamentos' in comparacao
        
        # Verificar estrutura da comparação
        for metrica, dados in comparacao.items():
            assert 'atual' in dados
            assert 'anterior' in dados
            assert 'variacao_percentual' in dados
            assert 'tendencia' in dados  # 'crescimento', 'declinio', 'estavel'