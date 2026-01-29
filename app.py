from flask import Flask, render_template, request, redirect, url_for
from datetime import date

from repository.tarea_repository import TareaRepository
from services.tarea_service import TareaService

app = Flask(__name__)

repo = TareaRepository()
service = TareaService(repo)

hoy = date.today().isoformat()


@app.route('/')
def index():
    tareas = repo.obtener_todas()
    return render_template('index.html', tareas=tareas, hoy=hoy)


@app.route('/add', methods=['POST'])
def add():
    titulo = request.form.get('task', '').strip()
    desc = request.form.get('desc', '').strip()
    fechaIn = request.form.get('fechaIn')

    if not service.validar_tarea(titulo, desc, fechaIn):
        return redirect(url_for('index'))

    service.crear_tarea(titulo, desc, fechaIn)
    return redirect(url_for('index'))


@app.route('/delete/<int:tarea_id>')
def delete(tarea_id):
    repo.eliminar(tarea_id)
    return redirect(url_for('index'))


@app.route('/estado/<int:tarea_id>')
def estado(tarea_id):
    tarea = repo.obtener_por_id(tarea_id)
    if tarea:
        service.cambiar_estado(tarea)
    return redirect(url_for('index'))


@app.route('/edit/<int:tarea_id>', methods=['GET', 'POST'])
def edit(tarea_id):
    tarea = repo.obtener_por_id(tarea_id)
    if not tarea:
        return redirect(url_for('index'))

    if request.method == 'POST':
        titulo = request.form.get('task', '').strip()
        desc = request.form.get('desc', '').strip()
        estado = request.form.get('est')
        fechaIn = request.form.get('fechaIn')

        service.editar_tarea(tarea, titulo, desc, estado, fechaIn)
        return redirect(url_for('index'))

    return render_template('edit.html', task=tarea, hoy=hoy)


@app.route('/read/<int:tarea_id>')
def read(tarea_id):
    tarea = repo.obtener_por_id(tarea_id)
    if tarea:
        return render_template('read.html', tarea=tarea)
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
