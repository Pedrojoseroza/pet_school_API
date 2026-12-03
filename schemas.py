
from datetime import date

from pydantic import BaseModel, ConfigDict, Field

class PetEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_pet: str = Field(min_length=1, max_length=50)
    especie: str = Field(min_length=1, max_length=20)
    tutor_id: int = Field(gt=0)

class TutorEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_tutor: str = Field(min_length=1, max_length=25)
    telefone: str = Field(min_length=11, max_length=11, UNIQUE=True)
    cpf: str = Field(min_length=11, max_legth=11, UNIQUE=True)
    data: date