import os

# Estrutura do Projeto e Conteúdo dos Arquivos
files = {
    "requirements.txt": """flask
flask-sqlalchemy
flask-migrate
flask-restful
flask-marshmallow
marshmallow-sqlalchemy
flask-cors
flasgger
python-dotenv
mysqlclient
""",

    "app.py": """from src import app

if __name__ == '__main__':
    app.run(debug=True)
""",

    ".env": """FLASK_APP=app.py
FLASK_ENV=development
""",

    "src/__init__.py": """from flask import Flask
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
""",

    "src/models.py": """from src import db

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.String(200))
    # Relacionamento: Um curso tem vários alunos
    alunos = db.relationship('Aluno', backref='curso', lazy=True)

    def __repr__(self):
        return f'<Curso {self.nome}>'

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    matricula = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True)
    # Chave Estrangeira
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)

    def __repr__(self):
        return f'<Aluno {self.nome}>'
""",

    "src/schemas.py": """from src import ma
from src.models import Aluno, Curso

class AlunoSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Aluno
        load_instance = True
        include_fk = True

class CursoSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Curso
        load_instance = True
    # Mostra lista de alunos aninhada (Opcional)
    alunos = ma.Nested(AlunoSchema, many=True, exclude=('curso_id',))
""",

    "src/resources.py": """from flask import request
from flask_restful import Resource
from src import db
from src.models import Curso, Aluno
from src.schemas import CursoSchema, AlunoSchema

curso_schema = CursoSchema()
cursos_schema = CursoSchema(many=True)
aluno_schema = AlunoSchema()
alunos_schema = AlunoSchema(many=True)

# --- RECURSOS DE CURSO ---
class CursoListResource(Resource):
    def get(self):
        \"\"\"Lista todos os cursos
        ---
        tags:
          - Cursos
        responses:
          200:
            description: Lista de cursos recuperada
        \"\"\"
        cursos = Curso.query.all()
        return cursos_schema.dump(cursos), 200

    def post(self):
        \"\"\"Cria um novo curso
        ---
        tags:
          - Cursos
        parameters:
          - in: body
            name: body
            schema:
              id: Curso
              required:
                - nome
              properties:
                nome:
                  type: string
                descricao:
                  type: string
        \"\"\"
        json_data = request.get_json()
        novo_curso = curso_schema.load(json_data)
        db.session.add(novo_curso)
        db.session.commit()
        return curso_schema.dump(novo_curso), 201

class CursoResource(Resource):
    def get(self, id):
        curso = Curso.query.get_or_404(id)
        return curso_schema.dump(curso), 200

    def delete(self, id):
        curso = Curso.query.get_or_404(id)
        db.session.delete(curso)
        db.session.commit()
        return {'message': 'Curso deletado com sucesso'}, 204

# --- RECURSOS DE ALUNO ---
class AlunoListResource(Resource):
    def get(self):
        \"\"\"Lista todos os alunos
        ---
        tags:
          - Alunos
        \"\"\"
        alunos = Aluno.query.all()
        return alunos_schema.dump(alunos), 200

    def post(self):
        \"\"\"Matricula um novo aluno
        ---
        tags:
          - Alunos
        parameters:
          - in: body
            name: body
            schema:
              id: Aluno
              required:
                - nome
                - matricula
                - curso_id
              properties:
                nome:
                  type: string
                matricula:
                  type: string
                email:
                  type: string
                curso_id:
                  type: integer
        \"\"\"
        json_data = request.get_json()
        try:
            novo_aluno = aluno_schema.load(json_data)
            db.session.add(novo_aluno)
            db.session.commit()
            return aluno_schema.dump(novo_aluno), 201
        except Exception as e:
            return {'message': str(e)}, 400

class AlunoResource(Resource):
    def get(self, id):
        aluno = Aluno.query.get_or_404(id)
        return aluno_schema.dump(aluno), 200
    
    def delete(self, id):
        aluno = Aluno.query.get_or_404(id)
        db.session.delete(aluno)
        db.session.commit()
        return {'message': 'Aluno removido'}, 204
"""
}

def create_structure():
    # Cria a pasta src se não existir
    if not os.path.exists('src'):
        os.makedirs('src')
        print("Pasta 'src' criada.")

    # Cria cada arquivo
    for filename, content in files.items():
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Arquivo '{filename}' gerado com sucesso.")

    print("\\n--- PROJETO SGU PRONTO ---")
    print("Execute agora no terminal:")
    print("1. pip install -r requirements.txt")
    print("2. flask db init")
    print("3. flask db migrate -m 'Inicial'")
    print("4. flask db upgrade")
    print("5. python app.py")

if __name__ == "__main__":
    create_structure()
    import os

# Estrutura do Projeto e Conteúdo dos Arquivos
files = {
    "requirements.txt": """flask
flask-sqlalchemy
flask-migrate
flask-restful
flask-marshmallow
marshmallow-sqlalchemy
flask-cors
flasgger
python-dotenv
mysqlclient
""",

    "app.py": """from src import app

if __name__ == '__main__':
    app.run(debug=True)
""",

    ".env": """FLASK_APP=app.py
FLASK_ENV=development
""",

    "src/__init__.py": """from flask import Flask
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
""",

    "src/models.py": """from src import db

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.String(200))
    # Relacionamento: Um curso tem vários alunos
    alunos = db.relationship('Aluno', backref='curso', lazy=True)

    def __repr__(self):
        return f'<Curso {self.nome}>'

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    matricula = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True)
    # Chave Estrangeira
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)

    def __repr__(self):
        return f'<Aluno {self.nome}>'
""",

    "src/schemas.py": """from src import ma
from src.models import Aluno, Curso

class AlunoSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Aluno
        load_instance = True
        include_fk = True

class CursoSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Curso
        load_instance = True
    # Mostra lista de alunos aninhada (Opcional)
    alunos = ma.Nested(AlunoSchema, many=True, exclude=('curso_id',))
""",

    "src/resources.py": """from flask import request
from flask_restful import Resource
from src import db
from src.models import Curso, Aluno
from src.schemas import CursoSchema, AlunoSchema

curso_schema = CursoSchema()
cursos_schema = CursoSchema(many=True)
aluno_schema = AlunoSchema()
alunos_schema = AlunoSchema(many=True)

# --- RECURSOS DE CURSO ---
class CursoListResource(Resource):
    def get(self):
        \"\"\"Lista todos os cursos
        ---
        tags:
          - Cursos
        responses:
          200:
            description: Lista de cursos recuperada
        \"\"\"
        cursos = Curso.query.all()
        return cursos_schema.dump(cursos), 200

    def post(self):
        \"\"\"Cria um novo curso
        ---
        tags:
          - Cursos
        parameters:
          - in: body
            name: body
            schema:
              id: Curso
              required:
                - nome
              properties:
                nome:
                  type: string
                descricao:
                  type: string
        \"\"\"
        json_data = request.get_json()
        novo_curso = curso_schema.load(json_data)
        db.session.add(novo_curso)
        db.session.commit()
        return curso_schema.dump(novo_curso), 201

class CursoResource(Resource):
    def get(self, id):
        curso = Curso.query.get_or_404(id)
        return curso_schema.dump(curso), 200

    def delete(self, id):
        curso = Curso.query.get_or_404(id)
        db.session.delete(curso)
        db.session.commit()
        return {'message': 'Curso deletado com sucesso'}, 204

# --- RECURSOS DE ALUNO ---
class AlunoListResource(Resource):
    def get(self):
        \"\"\"Lista todos os alunos
        ---
        tags:
          - Alunos
        \"\"\"
        alunos = Aluno.query.all()
        return alunos_schema.dump(alunos), 200

    def post(self):
        \"\"\"Matricula um novo aluno
        ---
        tags:
          - Alunos
        parameters:
          - in: body
            name: body
            schema:
              id: Aluno
              required:
                - nome
                - matricula
                - curso_id
              properties:
                nome:
                  type: string
                matricula:
                  type: string
                email:
                  type: string
                curso_id:
                  type: integer
        \"\"\"
        json_data = request.get_json()
        try:
            novo_aluno = aluno_schema.load(json_data)
            db.session.add(novo_aluno)
            db.session.commit()
            return aluno_schema.dump(novo_aluno), 201
        except Exception as e:
            return {'message': str(e)}, 400

class AlunoResource(Resource):
    def get(self, id):
        aluno = Aluno.query.get_or_404(id)
        return aluno_schema.dump(aluno), 200
    
    def delete(self, id):
        aluno = Aluno.query.get_or_404(id)
        db.session.delete(aluno)
        db.session.commit()
        return {'message': 'Aluno removido'}, 204
"""
}

def create_structure():
    # Cria a pasta src se não existir
    if not os.path.exists('src'):
        os.makedirs('src')
        print("Pasta 'src' criada.")

    # Cria cada arquivo
    for filename, content in files.items():
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Arquivo '{filename}' gerado com sucesso.")

    print("\\n--- PROJETO SGU PRONTO ---")
    print("Execute agora no terminal:")
    print("1. pip install -r requirements.txt")
    print("2. flask db init")
    print("3. flask db migrate -m 'Inicial'")
    print("4. flask db upgrade")
    print("5. python app.py")

if __name__ == "__main__":
    create_structure()