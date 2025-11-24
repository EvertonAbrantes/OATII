from flask import request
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
        """Lista todos os cursos
        ---
        tags:
          - Cursos
        responses:
          200:
            description: Lista de cursos recuperada
        """
        cursos = Curso.query.all()
        return cursos_schema.dump(cursos), 200

    def post(self):
        """Cria um novo curso
        ---
        tags:
          - Cursos
        parameters:
          - in: body
            name: body
            schema:
              type: object
              required:
                - nome
              properties:
                nome:
                  type: string
                descricao:
                  type: string
        """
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
        """Lista todos os alunos
        ---
        tags:
          - Alunos
        """
        alunos = Aluno.query.all()
        return alunos_schema.dump(alunos), 200

    def post(self):
        """Matricula um novo aluno
        ---
        tags:
          - Alunos
        parameters:
          - in: body
            name: body
            schema:
              type: object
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
        """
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
    
    from flask import request
from flask_restful import Resource
from src.models import Curso, Aluno
from src.schemas import CursoSchema, AlunoSchema, TarefaSchema 
import src.services as tarefa_service

tarefa_schema = TarefaSchema()
tarefas_schema = TarefaSchema(many=True)

class TarefaListResource(Resource):
    def get(self):
      
        tarefas = tarefa_service.listar_tarefas()
        return tarefas_schema.dump(tarefas), 200

    def post(self):
        json_data = request.get_json()
        try:
            nova_tarefa = tarefa_service.criar_tarefa(json_data, tarefa_schema)
            return tarefa_schema.dump(nova_tarefa), 201
        except Exception as e:
            return {'message': str(e)}, 400

class TarefaResource(Resource):
    def get(self, id):
        tarefa = tarefa_service.buscar_tarefa(id)
        return tarefa_schema.dump(tarefa), 200

    def put(self, id):
        json_data = request.get_json()
        tarefa = tarefa_service.atualizar_tarefa(id, json_data)
        return tarefa_schema.dump(tarefa), 200

    def delete(self, id):
        tarefa_service.deletar_tarefa(id)
        return {'message': 'Tarefa deletada'}, 204