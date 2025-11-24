from src import ma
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
