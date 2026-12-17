from dataclasses import dataclass
import re

PROJECTS = {"dev": "seu-projeto-dev", "hml": "seu-projeto-hml", "prod": "seu-projeto-prod"}

@dataclass(frozen=True)
class Settings:
    environment: str
    project: str
    dataset: str

def validate_settings(data):
    if set(data) != {"environment", "project", "dataset"}:
        raise ValueError("Campos de configuracao inesperados ou ausentes")
    environment = data["environment"]
    if environment not in PROJECTS or data["project"] != PROJECTS[environment]:
        raise ValueError("Projeto incompativel com o ambiente")
    if not isinstance(data["dataset"], str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", data["dataset"]):
        raise ValueError("Dataset invalido")
    return Settings(**data)
