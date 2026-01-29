import sqlite3
from models.tarea import Tarea


class TareaRepository:
    def __init__(self, db_path="ejemplo.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)

    def obtener_todas(self):
        tareas = []
        cursor = self.conn.execute("SELECT * FROM tareas")
        for row in cursor:
            tareas.append(Tarea(
                row[0], row[1], row[2], row[3], row[4], row[5]
            ))
        return tareas

    def obtener_por_id(self, tarea_id):
        cursor = self.conn.execute(
            "SELECT * FROM tareas WHERE id = ?", (tarea_id,)
        )
        row = cursor.fetchone()
        if row:
            return Tarea(*row)
        return None

    def insertar(self, tarea):
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO tareas 
               (titulo, descripcion, estado, fechaIn, fechaFi)
               VALUES (?,?,?,?,?)""",
            (tarea.titulo, tarea.descripcion,
             tarea.estado, tarea.fechaIn, tarea.fechaFi)
        )
        self.conn.commit()
        tarea.id = cursor.lastrowid
        return tarea

    def eliminar(self, tarea_id):
        self.conn.execute(
            "DELETE FROM tareas WHERE id = ?", (tarea_id,)
        )
        self.conn.commit()

    def actualizar(self, tarea):
        self.conn.execute(
            """UPDATE tareas
               SET titulo = ?, descripcion = ?, estado = ?, 
                   fechaIn = ?, fechaFi = ?
               WHERE id = ?""",
            (tarea.titulo, tarea.descripcion, tarea.estado,
             tarea.fechaIn, tarea.fechaFi, tarea.id)
        )
        self.conn.commit()
