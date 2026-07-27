from pydantic import BaseModel, Field
from typing import List

class ImageDetails(BaseModel):
    titulo: str = Field(..., description="Define el título de la imagen analizada")
    descripcion: str = Field(..., description="Define la descripción de la imagen analizada")
    etiquetas: List[str] = Field(..., description="Define las etiquetas de la imagen analizada")