import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from database import executar_sql
from schemas import PetEntrada, TutorEntrada

app = FastAPI(title="API da pet-school")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_pet(pet):
    return {
        "id": pet["id_pet"],
        "nome": pet["nome_pet"],
        "especie": pet["especie"],
        "tutor_id": pet["tutor_id_tutor"],
    }

@app.get("/pets")
def listar_pets():
    sql = "SELECT id_pet, nome_pet, especie, tutor_id_tutor FROM pet"
    pets = executar_sql(sql)

    return {
        "dados": [representar_pet(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }


def representar_tutor(tutor):
    return {
        "id_tutor": tutor["id_tutor"],
        "nome_tutor": tutor["nome_tutor"],
        "telefone": tutor["telefone"],
        "cpf": tutor["cpf"],
        "data": tutor["data"],
    }

@app.get("/tutor")
def listar_tutor():
    sql = "SELECT id_tutor, nome_tutor, telefone, cpf FROM tutor"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }

@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT id_pet, nome_pet, especie, tutor_id_tutor FROM pet WHERE id_pet = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": representar_pet(pets[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT id_tutor, nome_tutor, telefone, data, cpf FROM tutor WHERE id_tutor = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": representar_tutor(tutores[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }

@app.post("/pets", status_code=201)
def criar_pet(pet: PetEntrada, response: Response):
    sql = """
        INSERT INTO pets (nome_pet, especie, tutor_id_tutor)
        VALUES (%s, %s, %s)
    """.strip()

    parametros = (pet.nome_pet, pet.especie, pet.tutor_id)
    resultado = executar_sql(sql, parametros, escrita=True)
    pet_id = resultado["id_gerado"]

    response.headers["Location"] = f"/pets/{pet_id}"

    return {
        "dados": {
            "id": pet_id,
            "nome": pet.nome_pet,
            "especie": pet.especie,
            "tutor_id": pet.tutor_id
        },
        "didatica": {
            "sql": sql,
            "parametros": [
                pet.nome,,
            ],
        },
    }