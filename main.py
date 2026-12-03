import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from database import executar_sql
from schemas import (
    PetAtualizacaoParcial,
    PetEntrada,
    TutorAtualizacaoParcial,
    TutorEntrada,
)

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
    sql = "SELECT id_tutor, nome_tutor, telefone, cpf, data FROM tutor"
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
        INSERT INTO pet (nome_pet, especie, tutor_id_tutor)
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
                pet.nome_pet,
            ],
        },
    }


@app.post("/tutores", status_code=201)
def criar_tutor(tutor: TutorEntrada, response: Response):
    sql = """
        INSERT INTO tutor (nome_tutor, telefone, cpf, data)
        VALUES (%s, %s, %s, %s)
    """.strip()

    parametros = (tutor.nome_tutor, tutor.telefone, tutor.cpf, tutor.data)
    resultado = executar_sql(sql, parametros, escrita=True)
    tutor_id = resultado["id_gerado"]

    response.headers["Location"] = f"/tutores/{tutor_id}"

    return {
        "dados": {
            "id": tutor_id,
            "nome": tutor.nome_tutor,
            "telefone": tutor.telefone,
            "cpf": tutor.cpf,
            "data": tutor.data
        },
        "didatica": {
            "sql": sql,
            "parametros": [
                tutor.nome_tutor,
            ],
        },
    }

@app.put("/pets/{pet_id}")
def substituir_pet(
    pet: PetEntrada,
    pet_id: int = Path(gt=0),
):
    sql_select = "SELECT id_pet, nome_pet, especie, tutor_id_tutor FROM pet WHERE id_pet = %s"
    parametros_select = (pet_id,)
    existentes = executar_sql(sql_select, parametros_select)

    if not existentes:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    sql_update = """
        UPDATE pet
        SET nome_pet = %s, especie = %s
        WHERE id_pet = %s
    """.strip()

    parametros_update = (
        pet.nome_pet,
        pet.especie,
        pet_id,
    )

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select)

    if not atualizados:
        raise HTTPException(status_code=404, detail="pet não encontrado")

    return {
        "dados": representar_pet(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": [pet_id]},
                {
                    "sql": sql_update,
                    "parametros": [
                        pet.nome_pet,
                        pet.especie,
                    ],
                },
                {"sql": sql_select, "parametros": [pet_id]},
            ]
        },
    }  


@app.put("/tutores/{tutor_id}")
def substituir_tutor(
    tutor: TutorEntrada,
    tutor_id: int = Path(gt=0),
):
    sql_select = "SELECT id_tutor, nome_tutor, telefone, cpf, data FROM tutor WHERE id_tutor = %s;"
    parametros_select = (tutor_id, )
    existentes = executar_sql(sql_select, parametros_select)

    if not existentes:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql_update = """
        UPDATE tutor
        SET nome_tutor = %s, telefone = %s, cpf = %s, data = %s
        WHERE id_tutor = %s
    """.strip()

    parametros_update = (
        tutor.nome_tutor,
        tutor.telefone,
        tutor.cpf, 
        tutor.data,
        tutor_id, 
    )

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select)

    if not atualizados:
        raise HTTPException(status_code=404, detail="tutor não encontrado")

    return {
        "dados": representar_tutor(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": [tutor_id]},
                {
                    "sql": sql_update,
                    "parametros": [
                        tutor.nome_tutor,
                        tutor.telefone,
                    ],
                },
                {"sql": sql_select, "parametros": [tutor_id]},
            ]
        },
    }  

@app.delete("/pets/{pet_id}")
def excluir_pet(pet_id: int = Path(gt=0)):
    sql = "DELETE FROM pet WHERE id_pet = %s"
    parametros = (pet_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="pet não encontrado")

    return {
        "dados": {
            "id": pet_id,
            "mensagem": "pet excluído",
        },
        "didatica": {
            "sql": sql,
            "parametros": [pet_id],
        },
    } 


@app.delete("/tutores/{tutor_id}")
def excluir_tutor(tutor_id: int = Path(gt=0)):
    sql = "DELETE FROM tutor WHERE id_tutor = %s"
    parametros = (tutor_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="tutor não encontrado")

    return {
        "dados": {
            "id": tutor_id,
            "mensagem": "tutor excluído",
        },
        "didatica": {
            "sql": sql,
            "parametros": [tutor_id],
        },
    } 

@app.patch("/pets/{pet_id}")
def alterar_pet_parcialmente(
    pet: PetAtualizacaoParcial,
    pet_id: int = Path(gt=0),
):
    alteracoes = pet.model_dump(exclude_unset=True)

    if not alteracoes:
        raise HTTPException(status_code=400, detail="Envie ao menos um campo")

    sql_select = "SELECT id_pet, nome_pet, especie, tutor_id_tutor FROM pet WHERE id_pet = %s"
    existentes = executar_sql(sql_select, (pet_id,))

    if not existentes:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    campos = []
    valores = []

    for campo in ("nome_pet", "especie"):
        if campo in alteracoes:
            campos.append(f"{campo} = %s")
            valores.append(alteracoes[campo])

    sql_update = "UPDATE pet SET " + ", ".join(campos) + " WHERE id_pet = %s"
    parametros_update = tuple(valores) + (pet_id,)

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, (pet_id,))

    return {
        "dados": representar_pet(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": [pet_id]},
                {"sql": sql_update, "parametros": list(parametros_update)},
                {"sql": sql_select, "parametros": [pet_id]},
            ]
        },
    }


@app.patch("/tutores/{tutor_id}")
def alterar_tutor_parcialmente(
    tutor: TutorAtualizacaoParcial,
    tutor_id: int = Path(gt=0),
):
    alteracoes = tutor.model_dump(exclude_unset=True)

    if not alteracoes:
        raise HTTPException(status_code=400, detail="Envie ao menos um campo")

    sql_select = "SELECT id_tutor, nome_tutor, telefone, cpf, data FROM tutor WHERE id_tutor = %s"
    existentes = executar_sql(sql_select, (tutor_id,))

    if not existentes:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    campos = []
    valores = []

    for campo in ("nome_tutor", "telefone", "cpf", "data"):
        if campo in alteracoes:
            campos.append(f"{campo} = %s")
            valores.append(alteracoes[campo])

    sql_update = "UPDATE tutor SET " + ", ".join(campos) + " WHERE id_tutor = %s"
    parametros_update = tuple(valores) + (tutor_id,)

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, (tutor_id,))

    return {
        "dados": representar_tutor(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": [tutor_id]},
                {"sql": sql_update, "parametros": list(parametros_update)},
                {"sql": sql_select, "parametros": [tutor_id]},
            ]
        },
    }