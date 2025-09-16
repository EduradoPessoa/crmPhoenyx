# 🧪 Suíte de Testes - crmPhoenyx

Este diretório contém uma cobertura completa de testes para todas as APIs do sistema crmPhoenyx. A suíte de testes foi desenvolvida usando pytest e inclui testes unitários, de integração e validações abrangentes.

## 📁 Estrutura dos Testes

```
tests/
├── conftest.py              # Configurações e fixtures compartilhadas
├── test_auth.py             # Testes de autenticação (login, refresh token)
├── test_users.py            # Testes de APIs de usuários (CRUD)
├── test_leads.py            # Testes de APIs de leads (CRUD + qualificação)
├── test_agendamentos.py     # Testes de APIs de agendamentos
├── test_notas.py            # Testes de APIs de notas/interações
├── test_relatorios.py       # Testes de APIs de relatórios e dashboard
└── README.md                # Este arquivo
```

## 🚀 Como Executar os Testes

### Pré-requisitos

1. **Instalar dependências de teste:**
   ```bash
   pip install -r requirements-test.txt
   ```

2. **Configurar banco de dados de teste:**
   - O pytest criará automaticamente um banco temporário para os testes
   - Certifique-se de que o PostgreSQL está rodando

### Métodos de Execução

#### 1. Usando o Script Automatizado (Recomendado)

```bash
# Verificar ambiente de teste
python run_tests.py --check

# Instalar dependências
python run_tests.py --install-deps

# Executar todos os testes
python run_tests.py --all

# Executar todos os testes com cobertura
python run_tests.py --all --coverage

# Executar testes de um módulo específico
python run_tests.py --module auth
python run_tests.py --module users
python run_tests.py --module leads

# Executar com verbosidade
python run_tests.py --all --verbose

# Gerar apenas relatório de cobertura
python run_tests.py --coverage-only
```

#### 2. Usando pytest Diretamente

```bash
# Executar todos os testes
pytest tests/

# Executar com verbosidade
pytest tests/ -v

# Executar testes específicos
pytest tests/test_auth.py
pytest tests/test_users.py

# Executar com cobertura
pytest tests/ --cov=. --cov-report=html

# Executar testes por marcadores
pytest tests/ -m unit
pytest tests/ -m integration
```

## 📊 Relatórios de Cobertura

Após executar os testes com cobertura, você pode visualizar:

- **Relatório no terminal:** Exibido automaticamente
- **Relatório HTML:** Abra `htmlcov/index.html` no navegador
- **Relatório XML:** Arquivo `coverage.xml` para integração com CI/CD

## 🏷️ Marcadores de Teste

Os testes são organizados com marcadores para facilitar a execução seletiva:

- `@pytest.mark.unit` - Testes unitários
- `@pytest.mark.integration` - Testes de integração
- `@pytest.mark.performance` - Testes de performance
- `@pytest.mark.slow` - Testes que demoram mais para executar

## 📋 Cobertura de Testes por Módulo

### 🔐 Autenticação (`test_auth.py`)
- ✅ Login com credenciais válidas
- ✅ Login com credenciais inválidas
- ✅ Refresh token válido e inválido
- ✅ Acesso a rotas protegidas
- ✅ Validação de JWT tokens
- ✅ Case insensitive para email

### 👥 Usuários (`test_users.py`)
- ✅ CRUD completo de usuários
- ✅ Validação de email único
- ✅ Validação de senha forte
- ✅ Filtros e paginação
- ✅ Autorização por roles
- ✅ Hash de senhas

### 🎯 Leads (`test_leads.py`)
- ✅ CRUD completo de leads
- ✅ Qualificação de leads
- ✅ Movimentação no funil
- ✅ Filtros avançados
- ✅ Estatísticas de leads
- ✅ Validações de dados

### 📅 Agendamentos (`test_agendamentos.py`)
- ✅ CRUD completo de agendamentos
- ✅ Validações de data/hora
- ✅ Status de agendamentos
- ✅ Reagendamento
- ✅ Filtros por período
- ✅ Conflitos de horário

### 📝 Notas (`test_notas.py`)
- ✅ CRUD completo de notas
- ✅ Tipos de interação
- ✅ Associação com leads
- ✅ Filtros por tipo e data
- ✅ Busca por conteúdo
- ✅ Estatísticas de notas

### 📊 Relatórios (`test_relatorios.py`)
- ✅ Dashboard com métricas gerais
- ✅ Funil de vendas
- ✅ Performance de vendedores
- ✅ Relatórios por origem
- ✅ Conversão temporal
- ✅ Exportação (CSV/Excel)
- ✅ Comparativos entre períodos

## 🔧 Configurações de Teste

### Fixtures Disponíveis

O arquivo `conftest.py` fornece fixtures reutilizáveis:

- `app` - Instância da aplicação Flask
- `client` - Cliente de teste Flask
- `db` - Sessão de banco de dados
- `auth_headers` - Headers de autenticação
- `sample_user` - Usuário de exemplo
- `sample_lead` - Lead de exemplo
- `sample_agendamento` - Agendamento de exemplo
- `sample_nota` - Nota de exemplo

### Configurações do pytest

O arquivo `pytest.ini` define:

- Padrões de descoberta de testes
- Marcadores personalizados
- Opções de execução
- Configurações de cobertura

## 🐛 Debugging de Testes

### Executar um teste específico
```bash
pytest tests/test_auth.py::TestAuthAPI::test_login_sucesso -v
```

### Parar no primeiro erro
```bash
pytest tests/ -x
```

### Mostrar prints durante os testes
```bash
pytest tests/ -s
```

### Executar com debugger
```bash
pytest tests/ --pdb
```

## 📈 Métricas de Qualidade

### Cobertura Esperada
- **Meta:** > 90% de cobertura de código
- **APIs:** 100% dos endpoints testados
- **Cenários:** Casos de sucesso e erro
- **Validações:** Todos os campos obrigatórios

### Tipos de Teste
- **Funcionais:** Verificam se as funcionalidades funcionam corretamente
- **Validação:** Testam validações de entrada e regras de negócio
- **Autorização:** Verificam controle de acesso e permissões
- **Integração:** Testam interação entre componentes

## 🚨 Troubleshooting

### Problemas Comuns

1. **Erro de conexão com banco:**
   ```
   Solução: Verificar se PostgreSQL está rodando
   ```

2. **Dependências não instaladas:**
   ```bash
   pip install -r requirements-test.txt
   ```

3. **Testes falhando por dados existentes:**
   ```
   Solução: Os testes usam banco temporário, não deveria acontecer
   ```

4. **Erro de importação:**
   ```
   Solução: Verificar se está no diretório raiz do projeto
   ```

### Logs de Debug

Para habilitar logs detalhados durante os testes:

```bash
pytest tests/ --log-cli-level=DEBUG
```

## 🔄 Integração Contínua

Para usar em pipelines de CI/CD:

```yaml
# Exemplo para GitHub Actions
- name: Run Tests
  run: |
    pip install -r requirements-test.txt
    python run_tests.py --all --coverage
    
- name: Upload Coverage
  uses: codecov/codecov-action@v1
  with:
    file: ./coverage.xml
```

## 📚 Recursos Adicionais

- [Documentação do pytest](https://docs.pytest.org/)
- [pytest-flask](https://pytest-flask.readthedocs.io/)
- [pytest-cov](https://pytest-cov.readthedocs.io/)
- [Factory Boy](https://factoryboy.readthedocs.io/)

## 🤝 Contribuindo

Ao adicionar novos testes:

1. Siga o padrão de nomenclatura: `test_<funcionalidade>.py`
2. Use fixtures quando possível
3. Teste casos de sucesso e erro
4. Adicione docstrings descritivas
5. Mantenha testes independentes
6. Execute a suíte completa antes de commit

---

**Desenvolvido para o crmPhoenyx** 🚀