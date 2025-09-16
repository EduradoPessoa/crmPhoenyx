# 🧪 Comandos cURL para Teste das APIs - crmPhoenyx

Este arquivo contém comandos cURL prontos para testar todas as APIs do sistema crmPhoenyx. Você pode copiar e colar diretamente no Postman ou executar no terminal.

## 🔐 Autenticação

### 1. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@crmphoenyx.com",
    "senha": "senha123"
  }'
```

### 2. Renovar Token
```bash
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_REFRESH_TOKEN_AQUI"
```

### 3. Obter Dados do Usuário Atual
```bash
curl -X GET http://localhost:5000/api/auth/me \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

## 👥 Usuários

### 4. Criar Novo Usuário
```bash
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "nome": "João Silva",
    "email": "joao@empresa.com",
    "senha": "senha123",
    "tipo": "vendedor",
    "telefone": "(11) 99999-9999",
    "departamento": "Vendas",
    "ativo": true
  }'
```

### 5. Listar Usuários
```bash
curl -X GET http://localhost:5000/api/users \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 6. Listar Usuários com Filtros
```bash
curl -X GET "http://localhost:5000/api/users?tipo=vendedor&ativo=true&page=1&per_page=10" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 7. Obter Usuário por ID
```bash
curl -X GET http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 8. Atualizar Usuário
```bash
curl -X PUT http://localhost:5000/api/users/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "nome": "João Silva Santos",
    "email": "joao.santos@empresa.com",
    "tipo": "gerente",
    "telefone": "(11) 88888-8888",
    "departamento": "Vendas",
    "ativo": true
  }'
```

### 9. Excluir Usuário
```bash
curl -X DELETE http://localhost:5000/api/users/1 \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

## 🎯 Leads

### 10. Criar Novo Lead
```bash
curl -X POST http://localhost:5000/api/leads \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "nome": "Maria Santos",
    "email": "maria@empresa.com",
    "telefone": "(11) 88888-8888",
    "empresa": "Empresa ABC",
    "cargo": "Gerente de Vendas",
    "origem": "website",
    "observacoes": "Lead interessado em nossos produtos"
  }'
```

### 11. Listar Leads
```bash
curl -X GET http://localhost:5000/api/leads \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 12. Listar Leads com Filtros
```bash
curl -X GET "http://localhost:5000/api/leads?status=novo&origem=website&page=1&per_page=20" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 13. Obter Lead por ID
```bash
curl -X GET http://localhost:5000/api/leads/1 \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

### 14. Atualizar Lead
```bash
curl -X PUT http://localhost:5000/api/leads/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "nome": "Maria Santos Silva",
    "email": "maria.silva@empresa.com",
    "telefone": "(11) 77777-7777",
    "empresa": "Empresa ABC Ltda",
    "cargo": "Diretora de Vendas",
    "origem": "indicacao",
    "observacoes": "Lead muito interessado, agendar reunião"
  }'
```

### 15. Qualificar Lead
```bash
curl -X POST http://localhost:5000/api/leads/1/qualificar \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "qualificacao": "alto",
    "observacoes": "Lead com alto potencial de conversão"
  }'
```

### 16. Mover Lead no Funil
```bash
curl -X POST http://localhost:5000/api/leads/1/mover-funil \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "novo_status": "qualificado",
    "observacoes": "Lead passou para etapa de qualificação"
  }'
```

### 17. Obter Tempo no Funil
```bash
curl -X GET http://localhost:5000/api/leads/1/tempo-funil \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

## 📋 Exemplos de Uso no Postman

### Configuração de Ambiente
Crie um ambiente no Postman com as seguintes variáveis:

```json
{
  "base_url": "http://localhost:5000/api",
  "access_token": "",
  "refresh_token": ""
}
```

### Fluxo de Teste Recomendado

1. **Faça login** (comando #1) e copie os tokens retornados
2. **Configure os tokens** nas variáveis de ambiente
3. **Teste a autenticação** (comando #3)
4. **Crie usuários** (comando #4)
5. **Crie leads** (comando #10)
6. **Teste as operações CRUD** para cada recurso
7. **Teste os filtros e paginação**
8. **Teste as operações específicas** (qualificar, mover funil)

## 🔧 Dicas para Uso

### Substituir Tokens
Após fazer login, substitua `SEU_ACCESS_TOKEN_AQUI` pelo token retornado:
```bash
# Exemplo de token
eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### Testar Diferentes Cenários

#### Teste de Erro 400 (Dados Inválidos)
```bash
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI" \
  -d '{
    "nome": "",
    "email": "email_invalido"
  }'
```

#### Teste de Erro 401 (Token Inválido)
```bash
curl -X GET http://localhost:5000/api/users \
  -H "Authorization: Bearer token_invalido"
```

#### Teste de Erro 404 (Recurso Não Encontrado)
```bash
curl -X GET http://localhost:5000/api/users/999999 \
  -H "Authorization: Bearer SEU_ACCESS_TOKEN_AQUI"
```

## 📊 Valores de Enum para Testes

### Tipos de Usuário
- `admin`
- `vendedor`
- `consultor`
- `gerente`

### Status de Lead
- `novo`
- `contatado`
- `qualificado`
- `proposta`
- `negociacao`
- `fechado_ganho`
- `fechado_perdido`

### Origem de Lead
- `website`
- `email`
- `telefone`
- `redes_sociais`
- `indicacao`
- `evento`
- `publicidade`
- `outros`

### Nível de Qualificação
- `baixo`
- `medio`
- `alto`
- `muito_alto`

---

**💡 Dica**: Para usar no Postman, importe como coleção ou copie os comandos individuais. Lembre-se de configurar as variáveis de ambiente para facilitar os testes!