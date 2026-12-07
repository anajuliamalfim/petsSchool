import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError, IntegrityError

from database import executar_sql
from schemas import TutorEntrada, PetEntrada

app = FastAPI(title="API de Tutores e Pets")

# Permite que o Vue (Vite) acesse a API durante o desenvolvimento.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").exception("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "cpfCnpj": tutor["cpf_cnpj"] or "",
        "cpf_cnpj": tutor["cpf_cnpj"] or "",
        "email": tutor["email"] or "",
        "dataNascimento": (
            tutor["data_nascimento"].isoformat()
            if tutor["data_nascimento"] else None
        ),
        "endereco": {
            "cep": tutor["cep"] or "",
            "rua": tutor["rua"] or "",
            "numero": tutor["numero"] or "",
            "bairro": tutor["bairro"] or "",
            "cidade": tutor["cidade"] or "",
            "estado": tutor["estado"] or "",
        },
    }


def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "tutorId": pet["tutor_id"],
    }


# LISTAR TUTORES
@app.get("/tutores")
def listar_tutores():
    sql = """
        SELECT id, nome, telefone, cpf_cnpj, email, data_nascimento,
               cep, rua, numero, bairro, cidade, estado
        FROM tutores
        ORDER BY id
    """
    tutores = executar_sql(sql)
    return [representar_tutor(tutor) for tutor in tutores]


# CONSULTAR TUTOR POR ID
@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = """
        SELECT id, nome, telefone, cpf_cnpj, email, data_nascimento,
               cep, rua, numero, bairro, cidade, estado
        FROM tutores
        WHERE id = %s
    """
    tutores = executar_sql(sql, (tutor_id,))

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    return representar_tutor(tutores[0])


# CRIAR TUTOR
@app.post("/tutores", status_code=201)
def criar_tutor(tutor: TutorEntrada, response: Response):
    endereco = tutor.endereco

    sql = """
        INSERT INTO tutores
        (nome, telefone, cpf_cnpj, email, data_nascimento,
         cep, rua, numero, bairro, cidade, estado)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    parametros = (
        tutor.nome,
        tutor.telefone,
        tutor.cpf_cnpj,
        tutor.email,
        tutor.dataNascimento,
        endereco.cep if endereco else None,
        endereco.rua if endereco else None,
        endereco.numero if endereco else None,
        endereco.bairro if endereco else None,
        endereco.cidade if endereco else None,
        endereco.estado if endereco else None,
    )

    resultado = executar_sql(sql, parametros, escrita=True)
    tutor_id = resultado["id_gerado"]
    response.headers["Location"] = f"/tutores/{tutor_id}"

    return {
        "id": tutor_id,
        "nome": tutor.nome,
        "telefone": tutor.telefone,
        "cpfCnpj": tutor.cpf_cnpj or "",
        "cpf_cnpj": tutor.cpf_cnpj or "",
        "email": tutor.email or "",
        "dataNascimento": (
            tutor.dataNascimento.isoformat() if tutor.dataNascimento else None
        ),
        "endereco": (
            endereco.model_dump() if endereco else {}
        ),
    }


# LISTAR PETS (também permite filtrar por tutorId)
@app.get("/pets")
def listar_pets(tutorId: int | None = Query(default=None, gt=0)):
    sql = "SELECT id, nome, especie, tutor_id FROM pets"
    parametros = ()

    if tutorId is not None:
        sql += " WHERE tutor_id = %s"
        parametros = (tutorId,)

    sql += " ORDER BY id"
    pets = executar_sql(sql, parametros)
    return [representar_pet(pet) for pet in pets]


# CONSULTAR PET POR ID
@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = """
        SELECT id, nome, especie, tutor_id
        FROM pets
        WHERE id = %s
    """
    pets = executar_sql(sql, (pet_id,))

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    return representar_pet(pets[0])


# CRIAR PET
@app.post("/pets", status_code=201)
def criar_pet(pet: PetEntrada, response: Response):
    tutor = executar_sql(
        "SELECT id FROM tutores WHERE id = %s",
        (pet.tutorId,),
    )

    if not tutor:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    sql = """
        INSERT INTO pets (nome, especie, tutor_id)
        VALUES (%s, %s, %s)
    """
    resultado = executar_sql(
        sql,
        (pet.nome, pet.especie, pet.tutorId),
        escrita=True,
    )
    pet_id = resultado["id_gerado"]
    response.headers["Location"] = f"/pets/{pet_id}"

    return {
        "id": pet_id,
        "nome": pet.nome,
        "especie": pet.especie,
        "tutorId": pet.tutorId,
    }


# EXCLUIR PET
@app.delete("/pets/{pet_id}")
def excluir_pet(pet_id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"
    resultado = executar_sql(sql, (pet_id,), escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    return {"id": pet_id, "mensagem": "Pet excluído com sucesso."}


# EXCLUIR TUTOR
@app.delete("/tutores/{tutor_id}")
def excluir_tutor(tutor_id: int = Path(gt=0)):
    try:
        resultado = executar_sql(
            "DELETE FROM tutores WHERE id = %s",
            (tutor_id,),
            escrita=True,
        )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Este tutor possui pets vinculados. Exclua ou transfira os pets antes.",
        )

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    return {"id": tutor_id, "mensagem": "Tutor excluído com sucesso."}
