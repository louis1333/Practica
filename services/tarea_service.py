from datetime import date
from models.tarea import Tarea


class TareaService:
    MAX_T = 25
    MAX_D = 300
    ESTADOS_VALIDOS = ["sin iniciar", "en proceso", "finalizado"]

    def __init__(self, repository):
        self.repo = repository

    def validar_tarea(self, titulo, descripcion, fechaIn):
        hoy = date.today().isoformat()

        if not titulo or not descripcion:
            return False

        if len(titulo) > self.MAX_T or len(descripcion) > self.MAX_D:
            return False

        if fechaIn < hoy:
            return False

        return True

    def crear_tarea(self, titulo, descripcion, fechaIn):
        tarea = Tarea(
            id=None,
            titulo=titulo,
            descripcion=descripcion,
            estado="sin iniciar",
            fechaIn=fechaIn,
            fechaFi=""
        )
        return self.repo.insertar(tarea)

    def cambiar_estado(self, tarea):
        hoy = date.today().isoformat()

        if tarea.estado == "sin iniciar":
            tarea.estado = "en proceso"

        elif tarea.estado == "en proceso":
            tarea.estado = "finalizado"
            tarea.fechaFi = hoy

        self.repo.actualizar(tarea)

    def editar_tarea(self, tarea, titulo, descripcion, estado, fechaIn):
        if estado not in self.ESTADOS_VALIDOS:
            return False

        if len(titulo) > self.MAX_T or len(descripcion) > self.MAX_D:
            return False

        tarea.titulo = titulo
        tarea.descripcion = descripcion
        tarea.estado = estado
        tarea.fechaIn = fechaIn

        self.repo.actualizar(tarea)
        return True
