from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class EnderecoTutor(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    cep: str | None = Field(default=None, max_length=9)
    rua: str | None = Field(default=None, max_length=150)
    numero: str | None = Field(default=None, max_length=20)
    bairro: str | None = Field(default=None, max_length=100)
    cidade: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, max_length=2)


class TutorEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome: str = Field(min_length=1, max_length=120)
    telefone: str = Field(min_length=10, max_length=15)
    cpf_cnpj: str | None = Field(default=None, max_length=14)
    email: str | None = Field(default=None, max_length=150)
    dataNascimento: date | None = None
    endereco: EnderecoTutor | None = None


class PetEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome: str = Field(min_length=1, max_length=100)
    especie: str = Field(min_length=1, max_length=50)
    tutorId: int = Field(gt=0)
