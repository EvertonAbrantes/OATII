from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_restful import Api
from flask_cors import CORS
from flasgger import Swagger

# Inicializando as instâncias
db = SQLAlchemy()
ma = Marshmallow()
migrate = Migrate()

def create_app():
    app = Flask(__name__)

    # Configuração do Banco de Dados (SQLite para facilitar, mude para MySQL se precisar)
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///sgu_database.db"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializando Libs
    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    # Configuração do Swagger (Documentação)
    app.config['SWAGGER'] = {
        'title': 'SGU API - Sistema de Gerenciamento Universitário',
        'uiversion': 3
    }
    Swagger(app)

    # Registrando as Rotas (Resources)
    api = Api(app)
    from src.resources import CursoResource, CursoListResource, AlunoResource, AlunoListResource
    
    api.add_resource(CursoListResource, '/cursos')
    api.add_resource(CursoResource, '/cursos/<int:id>')
    api.add_resource(AlunoListResource, '/alunos')
    api.add_resource(AlunoResource, '/alunos/<int:id>')

    return app

app = create_app()
