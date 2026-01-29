from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import date
import sqlite3

app = Flask(__name__)
conn = sqlite3.connect('ejemplo.db', check_same_thread=False)

tareas = []

MAX_T = 25
MAX_D = 300
hoy = date.today().isoformat()


# MODELO

class Tarea:
    def __init__(self, id, titulo, descripcion, estado, fechaIn, fechaFi):
        self.id = id
        self.titulo = titulo
        self.descripcion = descripcion
        self.estado = estado
        self.fechaIn = fechaIn
        self.fechaFi = fechaFi



# UTILIDADES

def buscar_tarea_por_id(id):
    for tarea in tareas:
        if tarea.id == id:
            return tarea
    return None


def actualizar():
    tareas.clear()
    cursor = conn.execute("SELECT * FROM tareas")
    for row in cursor:
        tareas.append(
            Tarea(
                row[0],  # id
                row[1],  # titulo
                row[2],  # descripcion
                row[3],  # estado
                row[4],  # fechaIn
                row[5],  # fechaFi
            )
        )
    print("Tareas cargadas:", len(tareas))


actualizar()


# RUTAS

@app.route('/')
def index():
    return render_template('index.html', tareas=tareas, hoy=hoy)


@app.route('/add', methods=['POST'])
def add():
    titulo = request.form.get('task', '').strip()
    desc = request.form.get('desc', '').strip()
    fechaIn = request.form.get('fechaIn')

    if not titulo or not desc:
        return redirect(url_for('index'))

    if len(titulo) > MAX_T or len(desc) > MAX_D:
        return redirect(url_for('index'))

    if fechaIn < hoy:
        return redirect(url_for('index'))

    estado = "sin iniciar"

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tareas (titulo, descripcion, estado, fechaIn, fechaFi) VALUES (?,?,?,?,?)",
        (titulo, desc, estado, fechaIn, "")
    )
    conn.commit()

    id = cursor.lastrowid
    tareas.append(Tarea(id, titulo, desc, estado, fechaIn, ""))

    return redirect(url_for('index'))


@app.route('/delete/<int:tarea_id>')
def delete(tarea_id):
    tarea = buscar_tarea_por_id(tarea_id)
    if tarea:
        tareas.remove(tarea)
        conn.execute("DELETE FROM tareas WHERE id = ?", (tarea_id))
        conn.commit()
    return redirect(url_for('index'))


@app.route('/estado/<int:tarea_id>')
def estado(tarea_id):
    tarea = buscar_tarea_por_id(tarea_id)
    if not tarea:
        return redirect(url_for('index'))

    if tarea.estado == "sin iniciar":
        if tarea.fechaIn <= hoy:
            tarea.estado = "en proceso"
            conn.execute(
                "UPDATE tareas SET estado = ? WHERE id = ?",
                (tarea.estado, tarea.id)
            )
            conn.commit()
            
        return redirect(url_for('index'))
    
    if tarea.estado == "en proceso":
        if tarea.fechaIn <= hoy:
            tarea.estado = "finalizado"
            tarea.fechaFi = hoy
            conn.execute(
                "UPDATE tareas SET estado = ?, fechaFi = ? WHERE id = ?",
                (tarea.estado, tarea.fechaFi, tarea.id)
            )
            conn.commit()
            
        return redirect(url_for('index'))

    return jsonify({
        "error": "Fechas incorrectas",
        "message": "La fecha de inicio es posterior a la actual"
    })


@app.route('/edit/<int:tarea_id>', methods=['GET', 'POST'])
def edit(tarea_id):
    tarea = buscar_tarea_por_id(tarea_id)
    if not tarea:
        return redirect(url_for('index'))

    estados_validos = ["sin iniciar", "en proceso", "finalizado"]

    if request.method == 'POST':
        titulo = request.form.get('task', '').strip()
        desc = request.form.get('desc', '').strip()
        estado = request.form.get('est')
        fechaIn = request.form.get('fechaIn')

        if estado not in estados_validos:
            return redirect(url_for('index'))

        if len(titulo) > MAX_T or len(desc) > MAX_D:
            return redirect(url_for('index'))

        tarea.titulo = titulo
        tarea.descripcion = desc
        tarea.estado = estado
        tarea.fechaIn = fechaIn

        conn.execute(
            """UPDATE tareas
               SET titulo = ?, descripcion = ?, estado = ?, fechaIn = ?
               WHERE id = ?""",
            (titulo, desc, estado, fechaIn, tarea.id)
        )
        conn.commit()

        return redirect(url_for('index'))

    return render_template('edit.html', task=tarea, hoy=hoy)


@app.route('/read/<int:tarea_id>')
def read(tarea_id):
    tarea = buscar_tarea_por_id(tarea_id)
    if tarea:
        return render_template('read.html', tarea=tarea)
    return redirect(url_for('index'))



# MAIN

if __name__ == '__main__':
    app.run(debug=True)
