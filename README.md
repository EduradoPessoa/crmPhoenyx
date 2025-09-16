# 🚀 crmPhoenyx

Sistema de CRM (Customer Relationship Management) moderno e completo desenvolvido em Python com Flask.

## 📋 Sobre o Projeto

O crmPhoenyx é uma solução completa de CRM que oferece:

- 👥 **Gestão de Usuários**: Sistema completo de autenticação e autorização
- 🎯 **Gestão de Leads**: Controle total do funil de vendas
- 📅 **Agendamentos**: Sistema de agendamento integrado
- 📊 **Relatórios**: Dashboards e relatórios detalhados
- 📝 **Notas**: Sistema de anotações e observações
- 🔐 **Segurança**: Autenticação JWT e controle de acesso

## 🛠️ Tecnologias Utilizadas

- **Backend**: Python 3.8+, Flask
- **Banco de Dados**: PostgreSQL
- **Autenticação**: JWT (JSON Web Tokens)
- **ORM**: SQLAlchemy
- **Testes**: pytest
- **Documentação**: OpenAPI 3.0

## 📦 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- PostgreSQL 12 ou superior
- pip (gerenciador de pacotes Python)

### Passos para Instalação

1. **Clone o repositório**
   ```bash
   git clone https://github.com/seu-usuario/crmPhoenyx.git
   cd crmPhoenyx
   ```

2. **Crie um ambiente virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure o banco de dados**
   ```bash
   # Crie um banco PostgreSQL chamado 'crmphoenyx'
   createdb crmphoenyx
   ```

5. **Configure as variáveis de ambiente**
   ```bash
   # Crie um arquivo .env na raiz do projeto
   cp .env.example .env
   
   # Edite o arquivo .env com suas configurações
   ```

6. **Execute as migrações**
   ```bash
   python create_tables.py
   ```

7. **Inicie o servidor**
   ```bash
   python app.py
   ```

## 🚀 Uso

### API Endpoints

O sistema oferece uma API RESTful completa. Consulte a documentação OpenAPI em:
- **Arquivo**: `openapi.yaml`
- **Swagger UI**: `http://localhost:5000/docs` (quando disponível)

### Principais Endpoints

#### Autenticação
- `POST /api/auth/login` - Login do usuário
- `POST /api/auth/refresh` - Renovar token
- `GET /api/auth/me` - Dados do usuário atual

#### Usuários
- `GET /api/users` - Listar usuários
- `POST /api/users` - Criar usuário
- `GET /api/users/{id}` - Obter usuário
- `PUT /api/users/{id}` - Atualizar usuário
- `DELETE /api/users/{id}` - Excluir usuário

#### Leads
- `GET /api/leads` - Listar leads
- `POST /api/leads` - Criar lead
- `GET /api/leads/{id}` - Obter lead
- `PUT /api/leads/{id}` - Atualizar lead
- `POST /api/leads/{id}/qualificar` - Qualificar lead
- `POST /api/leads/{id}/mover-funil` - Mover no funil

## 🧪 Testes

O projeto inclui uma suíte completa de testes:

```bash
# Executar todos os testes
python run_tests.py --all

# Executar testes com cobertura
python run_tests.py --all --coverage

# Executar testes de um módulo específico
python run_tests.py --module auth

# Executar teste específico
python run_tests.py --test test_login_success
```

### Cobertura de Testes

O projeto mantém uma cobertura de testes abrangente:
- Testes unitários para todos os modelos
- Testes de integração para todas as APIs
- Testes de autenticação e autorização
- Validação de dados e regras de negócio

## 📁 Estrutura do Projeto

```
crmPhoenyx/
├── models/              # Modelos de dados
│   ├── user.py         # Modelo de usuário
│   ├── lead.py         # Modelo de lead
│   ├── agendamento.py  # Modelo de agendamento
│   └── nota.py         # Modelo de nota
├── routes/              # Rotas da API
│   ├── auth_routes.py  # Rotas de autenticação
│   ├── user_routes.py  # Rotas de usuários
│   ├── lead_routes.py  # Rotas de leads
│   └── ...
├── tests/               # Testes automatizados
│   ├── test_auth.py    # Testes de autenticação
│   ├── test_users.py   # Testes de usuários
│   └── ...
├── app.py              # Aplicação principal
├── database.py         # Configuração do banco
├── create_tables.py    # Script de criação de tabelas
├── run_tests.py        # Script de execução de testes
├── openapi.yaml        # Documentação da API
└── requirements.txt    # Dependências
```

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Banco de Dados
DATABASE_URL=postgresql://usuario:senha@localhost/crmphoenyx

# JWT
JWT_SECRET_KEY=sua_chave_secreta_muito_segura
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
```

## 👥 Tipos de Usuário

- **Admin**: Acesso completo ao sistema
- **Gerente**: Gerenciamento de equipe e relatórios
- **Vendedor**: Gestão de leads e vendas
- **Consultor**: Consulta e suporte a clientes

## 📊 Funcionalidades

### Gestão de Leads
- Criação e edição de leads
- Funil de vendas configurável
- Qualificação de leads
- Histórico de interações
- Relatórios de conversão

### Sistema de Usuários
- Autenticação segura
- Controle de acesso por perfil
- Gestão de equipes
- Histórico de atividades

### Agendamentos
- Calendário integrado
- Notificações automáticas
- Sincronização com leads
- Relatórios de produtividade

## 🤝 Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 📞 Suporte

Para suporte e dúvidas:
- Email: suporte@crmphoenyx.com
- Issues: [GitHub Issues](https://github.com/seu-usuario/crmPhoenyx/issues)

## 🎯 Roadmap

- [ ] Interface web (React/Vue.js)
- [ ] Integração com email marketing
- [ ] API de webhooks
- [ ] Relatórios avançados
- [ ] Integração com WhatsApp
- [ ] App mobile

---

**Desenvolvido com ❤️ pela equipe crmPhoenyx**