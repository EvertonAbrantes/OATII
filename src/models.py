from src import db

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
