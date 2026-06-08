# app.py - Arquivo principal do sistema de matrícula
# Feito por: Aluno do 2º ano do Ensino Médio
# Descrição: Sistema para cadastrar alunos e fazer matrículas em cursos

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date

# Criando o app Flask
app = Flask(__name__)
app.secret_key = "chave_secreta_123"  # Necessário para usar o flash

# Nome do banco de dados
BANCO = "database.db"


# Função que cria as tabelas no banco de dados
def criar_banco():
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    # Criando a tabela de alunos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            idade INTEGER NOT NULL,
            turma TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    # Criando a tabela de matrículas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matriculas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            curso TEXT NOT NULL,
            data_matricula TEXT NOT NULL,
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        )
    """)

    conexao.commit()
    conexao.close()


# Página inicial com o resumo
@app.route("/")
def index():
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    # Pegando a quantidade de alunos cadastrados
    cursor.execute("SELECT COUNT(*) FROM alunos")
    total_alunos = cursor.fetchone()[0]

    # Pegando a quantidade de matrículas
    cursor.execute("SELECT COUNT(*) FROM matriculas")
    total_matriculas = cursor.fetchone()[0]

    # Pegando os últimos 5 alunos cadastrados
    cursor.execute("SELECT nome, turma FROM alunos ORDER BY id DESC LIMIT 5")
    ultimos_alunos = cursor.fetchall()

    conexao.close()

    return render_template("index.html",
                           total_alunos=total_alunos,
                           total_matriculas=total_matriculas,
                           ultimos_alunos=ultimos_alunos)


# Página para cadastrar um novo aluno
@app.route("/cadastrar", methods=["GET", "POST"])
def cadastrar_aluno():
    if request.method == "POST":
        nome = request.form["nome"]
        idade = request.form["idade"]
        turma = request.form["turma"]
        email = request.form["email"]

        # Verificando se todos os campos foram preenchidos
        if not nome or not idade or not turma or not email:
            flash("Por favor, preencha todos os campos!", "erro")
            return redirect(url_for("cadastrar_aluno"))

        # Salvando o aluno no banco
        conexao = sqlite3.connect(BANCO)
        cursor = conexao.cursor()
        cursor.execute("INSERT INTO alunos (nome, idade, turma, email) VALUES (?, ?, ?, ?)",
                       (nome, idade, turma, email))
        conexao.commit()
        conexao.close()

        flash("Aluno cadastrado com sucesso!", "sucesso")
        return redirect(url_for("listar_alunos"))

    return render_template("cadastro_aluno.html")


# Página para listar todos os alunos
@app.route("/alunos")
def listar_alunos():
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM alunos ORDER BY nome")
    lista_alunos = cursor.fetchall()
    conexao.close()

    return render_template("listar_alunos.html", alunos=lista_alunos)


# Página para editar os dados de um aluno
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar_aluno(id):
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    if request.method == "POST":
        nome = request.form["nome"]
        idade = request.form["idade"]
        turma = request.form["turma"]
        email = request.form["email"]

        # Verificando os campos
        if not nome or not idade or not turma or not email:
            flash("Preencha todos os campos!", "erro")
            return redirect(url_for("editar_aluno", id=id))

        # Atualizando no banco
        cursor.execute("UPDATE alunos SET nome=?, idade=?, turma=?, email=? WHERE id=?",
                       (nome, idade, turma, email, id))
        conexao.commit()
        conexao.close()

        flash("Dados atualizados com sucesso!", "sucesso")
        return redirect(url_for("listar_alunos"))

    # Buscando os dados do aluno para preencher o formulário
    cursor.execute("SELECT * FROM alunos WHERE id=?", (id,))
    aluno = cursor.fetchone()
    conexao.close()

    if aluno is None:
        flash("Aluno não encontrado!", "erro")
        return redirect(url_for("listar_alunos"))

    return render_template("editar_aluno.html", aluno=aluno)


# Rota para excluir um aluno
@app.route("/excluir/<int:id>")
def excluir_aluno(id):
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    # Excluindo as matrículas do aluno também
    cursor.execute("DELETE FROM matriculas WHERE aluno_id=?", (id,))
    cursor.execute("DELETE FROM alunos WHERE id=?", (id,))
    conexao.commit()
    conexao.close()

    flash("Aluno excluído com sucesso!", "sucesso")
    return redirect(url_for("listar_alunos"))


# Página para fazer matrícula
@app.route("/matricula", methods=["GET", "POST"])
def matricula():
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    if request.method == "POST":
        aluno_id = request.form["aluno_id"]
        curso = request.form["curso"]
        hoje = date.today().strftime("%d/%m/%Y")

        # Verificando os campos
        if not aluno_id or not curso:
            flash("Selecione o aluno e o curso!", "erro")
            return redirect(url_for("matricula"))

        # Verificando se o aluno já está matriculado nesse curso
        cursor.execute("SELECT * FROM matriculas WHERE aluno_id=? AND curso=?", (aluno_id, curso))
        ja_matriculado = cursor.fetchone()

        if ja_matriculado:
            flash("Este aluno já está matriculado nesse curso!", "erro")
            return redirect(url_for("matricula"))

        # Salvando a matrícula
        cursor.execute("INSERT INTO matriculas (aluno_id, curso, data_matricula) VALUES (?, ?, ?)",
                       (aluno_id, curso, hoje))
        conexao.commit()
        conexao.close()

        flash("Matrícula realizada com sucesso!", "sucesso")
        return redirect(url_for("listar_matriculas"))

    # Pegando a lista de alunos para o formulário
    cursor.execute("SELECT id, nome FROM alunos ORDER BY nome")
    lista_alunos = cursor.fetchall()
    conexao.close()

    # Lista de cursos disponíveis
    cursos = [
        "Matemática Avançada",
        "Português e Literatura",
        "Física Experimental",
        "Química Orgânica",
        "Biologia",
        "História do Brasil",
        "Geografia",
        "Inglês Intermediário",
        "Informática Básica",
        "Educação Física"
    ]

    return render_template("matricula.html", alunos=lista_alunos, cursos=cursos)


# Página para listar todas as matrículas
@app.route("/matriculas")
def listar_matriculas():
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    # Buscando as matrículas junto com o nome do aluno
    cursor.execute("""
        SELECT matriculas.id, alunos.nome, alunos.turma, matriculas.curso, matriculas.data_matricula
        FROM matriculas
        JOIN alunos ON matriculas.aluno_id = alunos.id
        ORDER BY matriculas.id DESC
    """)
    lista_matriculas = cursor.fetchall()
    conexao.close()

    return render_template("listar_matriculas.html", matriculas=lista_matriculas)


# Iniciando o sistema
if __name__ == "__main__":
    criar_banco()  # Cria o banco se não existir
    print("Sistema de Matrícula iniciado!")
    print("Acesse: http://127.0.0.1:5000")
    app.run(debug=True)
