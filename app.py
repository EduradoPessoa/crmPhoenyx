from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from datetime import timedelta
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

from database import db

# Inicializar extensões
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configurações
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:postgres@localhost:5432/crmPhoenyx'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)
    
    # Inicializar extensões
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    # Registrar blueprints
    from routes.auth_routes import auth_bp
    from routes.user_routes import user_bp
    from routes.lead_routes import lead_bp
    from routes.agendamento_routes import agendamento_bp
    from routes.relatorio_routes import relatorio_bp
    from routes.nota_routes import nota_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/usuarios')
    app.register_blueprint(lead_bp, url_prefix='/leads')
    app.register_blueprint(agendamento_bp, url_prefix='/agendamentos')
    app.register_blueprint(relatorio_bp, url_prefix='/relatorios')
    app.register_blueprint(nota_bp, url_prefix='/notas')
    
    # Criar tabelas
    with app.app_context():
        db.create_all()
    
    @app.route('/')
    def health_check():
        return {'status': 'CRM Phoenyx API is running', 'version': '1.0.0'}
    
    return app

# Criar instância global para importação
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)