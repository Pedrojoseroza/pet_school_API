
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

class PetEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_pet: str = Field(min_length=1, max_length=50)
    especie: str = Field(min_length=1, max_length=20)
    tutor_id: int = Field(gt=0)

class TutorEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_tutor: str = Field(min_length=1, max_length=25)
    telefone: str = Field(min_length=11, max_length=11, UNIQUE=True)
    cpf: str = Field(min_length=11, max_length=11, UNIQUE=True)
    data: date

class PetAtualizacaoParcial(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_pet: str | None = Field( default=None, min_length=1, max_length=50)
    especie: str | None = Field( default=None, min_length=1, max_length=20)
    

    @field_validator("nome_pet", "especie")
    @classmethod
    def rejeitar_nulo(cls, valor):
        if valor is None:
            raise ValueError("O campo pode ser omitido, mas não pode ser null")
        return valor


class TutorAtualizacaoParcial(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_tutor: str | None = Field(default=None ,min_length=1, max_length=25)
    telefone: str | None = Field(default=None ,min_length=11, max_length=11, UNIQUE=True)
    cpf: str | None = Field(default=None ,min_length=11, max_length=11, UNIQUE=True)
    data: date | None = Field(default=None)
 

    @field_validator("nome_tutor", "telefone", "cpf", "data")
    @classmethod
    def rejeitar_nulo(cls, valor):
        if valor is None:
            raise ValueError("O campo pode ser omitido, mas não pode ser null")
        return valor

