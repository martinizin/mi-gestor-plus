import re
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = "calidadsoftware_secret"

tasks = {}

ID_RE    = re.compile(r'^[A-Za-z]{2}\d{3}$')
ALPHA_RE = re.compile(r'^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ\s]+$')
VALID_PRIORITIES = ('ALTA', 'MEDIA', 'BAJA')


def validate_create(form):
    errors = []

    raw_id = form.get('task_id', '').strip()
    if not raw_id:
        errors.append("El ID es obligatorio.")
    elif not ID_RE.match(raw_id):
        errors.append("El ID debe tener exactamente 2 letras y 3 dígitos (ej: ID001).")
    else:
        task_id = raw_id.upper()
        if task_id in tasks:
            errors.append(f"Ya existe una tarea con el ID {task_id}.")

    title = form.get('title', '').strip()
    if not title:
        errors.append("El título es obligatorio.")
    elif len(title) > 100:
        errors.append("El título no puede superar los 100 caracteres.")
    elif not ALPHA_RE.match(title):
        errors.append("El título solo puede contener caracteres alfanuméricos.")

    description = form.get('description', '').strip()
    if not description:
        errors.append("La descripción es obligatoria.")
    elif len(description) > 250:
        errors.append("La descripción no puede superar los 250 caracteres.")
    elif not ALPHA_RE.match(description):
        errors.append("La descripción solo puede contener caracteres alfanuméricos.")

    priority = form.get('priority', '').strip().upper()
    if not priority:
        errors.append("La prioridad es obligatoria.")
    elif priority not in VALID_PRIORITIES:
        errors.append(f"La prioridad '{priority}' no es válida. Use: ALTA, MEDIA o BAJA.")

    due_date_str = form.get('due_date', '').strip()
    if not due_date_str:
        errors.append("La fecha de vencimiento es obligatoria.")
    else:
        try:
            due = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            if due <= date.today():
                errors.append("La fecha de vencimiento debe ser una fecha futura.")
        except ValueError:
            errors.append("La fecha debe tener el formato AAAA-MM-DD.")

    return errors


@app.route("/")
def index():
    sorted_tasks = sorted(tasks.values(), key=lambda t: t["created_at"], reverse=True)
    return render_template("index.html", tasks=sorted_tasks)


@app.route("/create", methods=["GET", "POST"])
def create():
    form_data = {}
    if request.method == "POST":
        form_data = request.form.to_dict()
        errors = validate_create(form_data)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("create.html", form_data=form_data, today=date.today().isoformat())

        task_id     = form_data['task_id'].strip().upper()
        title       = form_data['title'].strip()
        description = form_data['description'].strip()
        priority    = form_data['priority'].strip().upper()
        due_date    = form_data['due_date'].strip()

        tasks[task_id] = {
            "id":          task_id,
            "title":       title,
            "description": description,
            "priority":    priority,
            "due_date":    due_date,
            "created_at":  datetime.now(),
            "status":      "pendiente",
        }
        flash(f"Tarea {task_id} creada exitosamente.", "success")
        return redirect(url_for("index"))

    return render_template("create.html", form_data=form_data, today=date.today().isoformat())


@app.route("/search", methods=["GET", "POST"])
def search():
    result = None
    searched = False
    query_id = ""
    if request.method == "POST":
        query_id = request.form.get("task_id", "").strip().upper()
        searched = True
        if query_id:
            result = tasks.get(query_id)

    return render_template("search.html", result=result, searched=searched, query_id=query_id)


@app.route("/task/<task_id>")
def task_detail(task_id):
    task = tasks.get(task_id)
    if not task:
        flash(f"Tarea {task_id} no encontrada.", "danger")
        return redirect(url_for("index"))
    return render_template("task_detail.html", task=task)


@app.route("/update/<task_id>", methods=["GET", "POST"])
def update(task_id):
    task = tasks.get(task_id)
    if not task:
        flash(f"Tarea {task_id} no encontrada.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        task["title"]       = request.form.get("title", task["title"]).strip()
        task["description"] = request.form.get("description", task["description"]).strip()
        task["priority"]    = request.form.get("priority", task["priority"]).upper()
        task["due_date"]    = request.form.get("due_date", task["due_date"])
        task["status"]      = request.form.get("status", task["status"])
        flash(f"Tarea {task_id} actualizada.", "success")
        return redirect(url_for("task_detail", task_id=task_id))

    return render_template("update.html", task=task)


@app.route("/delete/<task_id>", methods=["POST"])
def delete(task_id):
    if task_id in tasks:
        del tasks[task_id]
        flash(f"Tarea {task_id} eliminada.", "warning")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
