# 🚀 Configuração do Projeto no GitHub - crmPhoenyx

## ⚠️ Pré-requisito: Instalar Git

O Git não está instalado no seu sistema. Siga os passos abaixo:

### 1. Baixar e Instalar Git

**Opção A: Download Oficial**
- Acesse: https://git-scm.com/download/windows
- Baixe a versão mais recente
- Execute o instalador com as configurações padrão

**Opção B: Via Chocolatey (se instalado)**
```powershell
choco install git
```

**Opção C: Via Winget**
```powershell
winget install --id Git.Git -e --source winget
```

### 2. Verificar Instalação
Após instalar, abra um novo terminal e execute:
```bash
git --version
```

## 🔧 Configuração Inicial do Git

Configurações obrigatórias (substitua pelos seus dados):
```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

## 📁 Configurar Repositório Local

Execute os comandos abaixo no diretório do projeto (`d:\dev\crmPhoenyx`):

### 1. Inicializar Repositório
```bash
git init
```

### 2. Adicionar Arquivos
```bash
git add .
```

### 3. Commit Inicial
```bash
git commit -m "Initial commit: crmPhoenyx - Sistema CRM completo"
```

## 🌐 Criar Repositório no GitHub

### Opção A: Via Interface Web (Recomendado)

1. **Acesse:** https://github.com/new
2. **Nome do repositório:** `crmPhoenyx`
3. **Descrição:** `Sistema CRM completo desenvolvido em Python/Flask com PostgreSQL`
4. **Visibilidade:** Público ou Privado (sua escolha)
5. **NÃO marque:** "Add a README file", "Add .gitignore", "Choose a license"
6. **Clique:** "Create repository"

### Opção B: Via GitHub CLI (se instalado)
```bash
gh repo create crmPhoenyx --public --description "Sistema CRM completo desenvolvido em Python/Flask com PostgreSQL"
```

## 🔗 Conectar Repositório Local ao GitHub

Após criar o repositório no GitHub, execute:

```bash
# Adicionar remote origin (substitua SEU_USUARIO pelo seu username)
git remote add origin https://github.com/SEU_USUARIO/crmPhoenyx.git

# Renomear branch principal para main (padrão atual)
git branch -M main

# Fazer push inicial
git push -u origin main
```

## 📋 Comandos Resumidos

Após instalar o Git, execute em sequência:

```bash
# Navegar para o diretório (se não estiver)
cd d:\dev\crmPhoenyx

# Configurar Git (primeira vez)
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"

# Inicializar repositório
git init

# Adicionar todos os arquivos
git add .

# Commit inicial
git commit -m "Initial commit: crmPhoenyx - Sistema CRM completo"

# Conectar ao GitHub (após criar repositório)
git remote add origin https://github.com/SEU_USUARIO/crmPhoenyx.git
git branch -M main
git push -u origin main
```

## 🎯 Estrutura do Projeto no GitHub

O repositório conterá:

```
crmPhoenyx/
├── 📄 README.md              # Documentação principal
├── 📄 .gitignore             # Arquivos ignorados
├── 📄 .env.example           # Exemplo de variáveis de ambiente
├── 📄 openapi.yaml           # Documentação da API
├── 📄 curl_commands.md       # Comandos para teste
├── 🐍 app.py                 # Aplicação principal
├── 📁 models/                # Modelos do banco de dados
├── 📁 routes/                # Rotas da API
├── 📁 utils/                 # Utilitários
└── 📁 tests/                 # Testes automatizados
```

## 🔄 Comandos Úteis para o Futuro

### Adicionar mudanças
```bash
git add .
git commit -m "Descrição das mudanças"
git push
```

### Verificar status
```bash
git status
```

### Ver histórico
```bash
git log --oneline
```

### Criar branch para nova feature
```bash
git checkout -b feature/nova-funcionalidade
```

## 🆘 Solução de Problemas

### Erro de Autenticação
Se houver erro de autenticação, configure um Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Selecione escopo "repo"
4. Use o token como senha

### Erro de Remote já existe
```bash
git remote remove origin
git remote add origin https://github.com/SEU_USUARIO/crmPhoenyx.git
```

---

**💡 Dica:** Após configurar, o projeto estará disponível em:
`https://github.com/SEU_USUARIO/crmPhoenyx`