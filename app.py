from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A6
import os

app = Flask(__name__)
app.secret_key = "queueless_secret"

DB = "queueless.db"

def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def crear_tablas():
    con = conectar()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS administradores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS turnos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_turno TEXT,
        nombre_cliente TEXT,
        institucion TEXT,
        servicio TEXT,
        encargado TEXT,
        motivo TEXT,
        estado TEXT DEFAULT 'En espera',
        fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("SELECT * FROM administradores WHERE usuario='admin'")
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO administradores(usuario,password) VALUES (?,?)",
            ("admin", "123456")
        )

    con.commit()
    con.close()

crear_tablas()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generar_turno", methods=["POST"])
def generar_turno():
    nombre = request.form["nombre"]
    institucion = request.form["institucion"]
    servicio = request.form["servicio"]
    encargado = request.form["encargado"]
    motivo = request.form["motivo"]

    con = conectar()
    cur = con.cursor()

    prefijo = servicio[:2].upper()
    cur.execute("SELECT COUNT(*) FROM turnos WHERE servicio=?", (servicio,))
    total = cur.fetchone()[0] + 1
    codigo = f"{prefijo}-{total:03d}"

    cur.execute("""
        INSERT INTO turnos 
        (codigo_turno, nombre_cliente, institucion, servicio, encargado, motivo)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (codigo, nombre, institucion, servicio, encargado, motivo))

    con.commit()
    turno_id = cur.lastrowid
    con.close()

    return redirect(f"/turno/{turno_id}")

@app.route("/turno/<int:id>")
def turno(id):
    con = conectar()
    cur = con.cursor()

    cur.execute("SELECT * FROM turnos WHERE id=?", (id,))
    turno = cur.fetchone()

    if not turno:
        con.close()
        return redirect("/")

    cur.execute("""
        SELECT COUNT(*) AS delante 
        FROM turnos 
        WHERE id < ? AND servicio=? AND estado='En espera'
    """, (id, turno["servicio"]))

    personas_delante = cur.fetchone()["delante"]
    tiempo_estimado = personas_delante * 5

    con.close()

    return render_template(
        "turno.html",
        turno=turno,
        personas_delante=personas_delante,
        tiempo_estimado=tiempo_estimado
    )

@app.route("/cancelar_turno/<int:id>")
def cancelar_turno(id):
    con = conectar()
    cur = con.cursor()
    cur.execute("UPDATE turnos SET estado='Cancelado' WHERE id=?", (id,))
    con.commit()
    con.close()
    return redirect("/")

@app.route("/ticket_pdf/<int:id>")
def ticket_pdf(id):
    con = conectar()
    cur = con.cursor()
    cur.execute("SELECT * FROM turnos WHERE id=?", (id,))
    turno = cur.fetchone()
    con.close()

    if not turno:
        return redirect("/")

    os.makedirs("tickets", exist_ok=True)
    archivo = f"tickets/ticket_{turno['codigo_turno']}.pdf"

    pdf = canvas.Canvas(archivo, pagesize=A6)
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawCentredString(150, 390, "QUEUELESS AI")

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(150, 345, turno["codigo_turno"])

    pdf.setFont("Helvetica", 10)
    y = 305

    datos = [
        f"Nombre: {turno['nombre_cliente']}",
        f"Institución: {turno['institucion']}",
        f"Servicio: {turno['servicio']}",
        f"Encargado: {turno['encargado']}",
        f"Motivo: {turno['motivo']}",
        f"Estado: {turno['estado']}",
        "Tu tiempo vale más que una fila."
    ]

    for d in datos:
        pdf.drawString(30, y, d)
        y -= 25

    pdf.save()
    return send_file(archivo, as_attachment=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]

        con = conectar()
        cur = con.cursor()

        cur.execute(
            "SELECT * FROM administradores WHERE usuario=? AND password=?",
            (usuario, password)
        )

        admin = cur.fetchone()
        con.close()

        if admin:
            session["admin"] = usuario
            return redirect("/admin")
        else:
            error = "Usuario o contraseña incorrectos"

    return render_template("login.html", error=error)

@app.route("/admin")
def admin():
    if "admin" not in session:
        return redirect("/login")

    con = conectar()
    cur = con.cursor()

    cur.execute("SELECT * FROM turnos ORDER BY id DESC")
    turnos = cur.fetchall()

    cur.execute("SELECT COUNT(*) AS total FROM turnos")
    total = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS espera FROM turnos WHERE estado='En espera'")
    espera = cur.fetchone()["espera"]

    cur.execute("SELECT COUNT(*) AS llamando FROM turnos WHERE estado='Llamando'")
    llamando = cur.fetchone()["llamando"]

    cur.execute("SELECT COUNT(*) AS atendidos FROM turnos WHERE estado='Atendido'")
    atendidos = cur.fetchone()["atendidos"]

    cur.execute("SELECT COUNT(*) AS cancelados FROM turnos WHERE estado='Cancelado'")
    cancelados = cur.fetchone()["cancelados"]

    con.close()

    return render_template(
        "admin.html",
        turnos=turnos,
        total=total,
        espera=espera,
        llamando=llamando,
        atendidos=atendidos,
        cancelados=cancelados
    )

@app.route("/llamar_siguiente")
def llamar_siguiente():
    if "admin" not in session:
        return redirect("/login")

    con = conectar()
    cur = con.cursor()

    cur.execute("UPDATE turnos SET estado='Atendido' WHERE estado='Llamando'")

    cur.execute("""
        SELECT id FROM turnos
        WHERE estado='En espera'
        ORDER BY id ASC
        LIMIT 1
    """)

    turno = cur.fetchone()

    if turno:
        cur.execute(
            "UPDATE turnos SET estado='Llamando' WHERE id=?",
            (turno["id"],)
        )

    con.commit()
    con.close()

    return redirect("/admin")

@app.route("/atender/<int:id>")
def atender(id):
    if "admin" not in session:
        return redirect("/login")

    con = conectar()
    cur = con.cursor()
    cur.execute("UPDATE turnos SET estado='Atendido' WHERE id=?", (id,))
    con.commit()
    con.close()

    return redirect("/admin")

@app.route("/cancelar/<int:id>")
def cancelar(id):
    if "admin" not in session:
        return redirect("/login")

    con = conectar()
    cur = con.cursor()
    cur.execute("UPDATE turnos SET estado='Cancelado' WHERE id=?", (id,))
    con.commit()
    con.close()

    return redirect("/admin")

@app.route("/pantalla")
def pantalla():
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        SELECT * FROM turnos
        WHERE estado='Llamando'
        ORDER BY id DESC
        LIMIT 1
    """)
    actual = cur.fetchone()

    cur.execute("""
        SELECT * FROM turnos
        WHERE estado='En espera'
        ORDER BY id ASC
        LIMIT 1
    """)
    siguiente = cur.fetchone()

    cur.execute("SELECT COUNT(*) AS espera FROM turnos WHERE estado='En espera'")
    espera = cur.fetchone()["espera"]

    con.close()

    return render_template(
        "pantalla.html",
        actual=actual,
        siguiente=siguiente,
        espera=espera
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)