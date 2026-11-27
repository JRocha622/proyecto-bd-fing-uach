import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import oracledb

DB_CONFIG = {
    "user": "SYSTEM",
    "password": "TU_CONTRASEÑA_AQUI", # <-- Aqui va la contraseña de Oracle de cada uno
    "dsn": "localhost:1521/FREEPDB1"
}

USUARIOS_APP = {
    "admin": {"password": "123", "rol": "Administrador"},
    "encargado": {"password": "123", "rol": "Encargado"}
}

def obtener_conexion():
    return oracledb.connect(**DB_CONFIG)

class VentanaLogin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Acceso - Sistema de Préstamos FING UACH")
        self.geometry("380x250")
        self.resizable(False, False)

        ttk.Label(
            self,
            text="Control de Préstamos FING - UACH",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=15)

        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x", padx=25)

        ttk.Label(frame, text="Usuario:").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_user = ttk.Entry(frame, width=25)
        self.ent_user.insert(0, "admin")
        self.ent_user.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Contraseña:").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_pass = ttk.Entry(frame, width=25, show="*")
        self.ent_pass.insert(0, "123")
        self.ent_pass.grid(row=1, column=1, pady=5)

        ttk.Button(self, text="Iniciar Sesión", command=self.validar_login).pack(pady=12)

        ttk.Label(
            self,
            text="Usuarios: admin / 123 (Total) | encargado / 123 (Operación)",
            font=("Segoe UI", 8)
        ).pack()

    def validar_login(self):
        user = self.ent_user.get().strip()
        pwd = self.ent_pass.get().strip()

        if user in USUARIOS_APP and USUARIOS_APP[user]["password"] == pwd:
            try:
                conn = obtener_conexion()
                conn.close()
            except oracledb.Error as e:
                messagebox.showerror("Error de Conexión Oracle", f"No se pudo conectar:\n{e}")
                return

            rol = USUARIOS_APP[user]["rol"]
            self.destroy()
            app = AplicacionFING(user, rol)
            app.mainloop()
        else:
            messagebox.showwarning("Acceso Denegado", "Usuario o contraseña incorrectos.")

class AplicacionFING(tk.Tk):
    def __init__(self, usuario, rol):
        super().__init__()
        self.usuario = usuario
        self.rol = rol
        self.title(f"Gestión de Préstamos FING UACH | Usuario: {usuario} ({rol})")
        self.geometry("1020x620")

        top_bar = ttk.Frame(self, padding=8)
        top_bar.pack(fill="x")
        ttk.Label(
            top_bar,
            text="Sistema de Gestión de Préstamos de Equipos y Laboratorios - FING UACH",
            font=("Segoe UI", 12, "bold")
        ).pack(side="left")
        ttk.Label(
            top_bar,
            text=f"Sesión: {usuario} [{rol}]",
            font=("Segoe UI", 9, "italic")
        ).pack(side="right")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.tab_prestamos = ttk.Frame(self.notebook, padding=10)
        self.tab_equipos = ttk.Frame(self.notebook, padding=10)
        self.tab_estudiantes = ttk.Frame(self.notebook, padding=10)
        self.tab_labs = ttk.Frame(self.notebook, padding=10)
        self.tab_carreras = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_prestamos, text="1. Préstamos y Devoluciones")
        self.notebook.add(self.tab_equipos, text="2. Equipos")
        self.notebook.add(self.tab_estudiantes, text="3. Estudiantes")
        self.notebook.add(self.tab_labs, text="4. Laboratorios")
        self.notebook.add(self.tab_carreras, text="5. Carreras")

        self.construir_tab_prestamos()
        self.construir_tab_equipos()
        self.construir_tab_estudiantes()
        self.construir_tab_labs()
        self.construir_tab_carreras()

        self.refrescar_todo()

    def refrescar_todo(self):
        self.cargar_carreras()
        self.cargar_labs()
        self.cargar_estudiantes()
        self.cargar_equipos()
        self.cargar_prestamos()

    def construir_tab_prestamos(self):
        frm = ttk.LabelFrame(self.tab_prestamos, text="Registrar Nuevo Préstamo", padding=10)
        frm.pack(fill="x", pady=5)

        ttk.Label(frm, text="Estudiante:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.cb_prest_est = ttk.Combobox(frm, width=32, state="readonly")
        self.cb_prest_est.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Equipo Disponible:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.cb_prest_eq = ttk.Combobox(frm, width=35, state="readonly")
        self.cb_prest_eq.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(frm, text="Devolución Estimada (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.ent_prest_fecha = ttk.Entry(frm, width=20)
        self.ent_prest_fecha.insert(0, (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"))
        self.ent_prest_fecha.grid(row=1, column=1, sticky="w", padx=5, pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=1, column=2, columnspan=2, sticky="e", pady=5)
        ttk.Button(btns, text="Registrar Préstamo", command=self.crear_prestamo).pack(side="left", padx=4)
        ttk.Button(btns, text="Registrar Devolución", command=self.devolver_prestamo).pack(side="left", padx=4)
        ttk.Button(btns, text="Eliminar Préstamo", command=self.eliminar_prestamo).pack(side="left", padx=4)
        ttk.Button(btns, text="Actualizar Lista", command=self.refrescar_todo).pack(side="left", padx=4)

        cols = ("ID", "Matrícula", "Estudiante", "Equipo", "No. Serie", "F. Préstamo", "F. Estimada", "F. Real", "Estatus")
        self.tree_prest = ttk.Treeview(self.tab_prestamos, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree_prest.heading(c, text=c)
            self.tree_prest.column(c, width=105, anchor="center")
        self.tree_prest.column("ID", width=45)
        self.tree_prest.column("Estudiante", width=150)
        self.tree_prest.column("Equipo", width=160)
        self.tree_prest.pack(fill="both", expand=True, pady=5)

    def cargar_prestamos(self):
        for row in self.tree_prest.get_children():
            self.tree_prest.delete(row)
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT p.id_prestamo, e.matricula, e.nombre || ' ' || e.apellido,
                               eq.nombre_equipo, eq.numero_serie,
                               TO_CHAR(p.fecha_prestamo, 'YYYY-MM-DD'),
                               TO_CHAR(p.fecha_devolucion_estimada, 'YYYY-MM-DD'),
                               NVL(TO_CHAR(p.fecha_devolucion_real, 'YYYY-MM-DD'), '-'),
                               p.estatus_prestamo
                        FROM PRESTAMOS p
                        JOIN ESTUDIANTES e ON p.matricula = e.matricula
                        JOIN DETALLES_PRESTAMO d ON p.id_prestamo = d.id_prestamo
                        JOIN EQUIPOS eq ON d.id_equipo = eq.id_equipo
                        ORDER BY p.id_prestamo DESC
                    """)
                    for r in cur.fetchall():
                        self.tree_prest.insert("", "end", values=r)

                    cur.execute("SELECT matricula, nombre || ' ' || apellido FROM ESTUDIANTES ORDER BY matricula")
                    self.cb_prest_est["values"] = [f"{r[0]} - {r[1]}" for r in cur.fetchall()]

                    cur.execute("""
                        SELECT id_equipo, nombre_equipo, numero_serie
                        FROM EQUIPOS WHERE estatus = 'Disponible' ORDER BY id_equipo
                    """)
                    self.cb_prest_eq["values"] = [f"{r[0]} - {r[1]} ({r[2]})" for r in cur.fetchall()]
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def crear_prestamo(self):
        if not self.cb_prest_est.get() or not self.cb_prest_eq.get():
            messagebox.showwarning("Campos incompletos", "Selecciona un estudiante y un equipo disponible.")
            return
        matricula = self.cb_prest_est.get().split(" - ")[0]
        id_equipo = int(self.cb_prest_eq.get().split(" - ")[0])
        fecha_est = self.ent_prest_fecha.get().strip()

        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    out_id = cur.var(int)
                    cur.execute("""
                        INSERT INTO PRESTAMOS (matricula, fecha_prestamo, fecha_devolucion_estimada, estatus_prestamo)
                        VALUES (:mat, TRUNC(SYSDATE), TO_DATE(:fest, 'YYYY-MM-DD'), 'Activo')
                        RETURNING id_prestamo INTO :out_id
                    """, {"mat": matricula, "fest": fecha_est, "out_id": out_id})

                    id_prestamo = out_id.getvalue()[0]
                    cur.execute("""
                        INSERT INTO DETALLES_PRESTAMO (id_prestamo, id_equipo)
                        VALUES (:idp, :ideq)
                    """, {"idp": id_prestamo, "ideq": id_equipo})

                    cur.execute("UPDATE EQUIPOS SET estatus = 'Prestado' WHERE id_equipo = :ideq", {"ideq": id_equipo})
                conn.commit()
            messagebox.showinfo("Éxito", f"Préstamo #{id_prestamo} registrado correctamente.")
            self.cb_prest_eq.set("")
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error al registrar préstamo", str(e))

    def devolver_prestamo(self):
        sel = self.tree_prest.selection()
        if not sel:
            messagebox.showwarning("Selección", "Selecciona un préstamo de la tabla.")
            return
        vals = self.tree_prest.item(sel[0], "values")
        id_prestamo, estatus = vals[0], vals[8]
        if estatus == "Devuelto":
            messagebox.showinfo("Aviso", "Este préstamo ya fue devuelto.")
            return
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE PRESTAMOS
                        SET estatus_prestamo = 'Devuelto', fecha_devolucion_real = SYSDATE
                        WHERE id_prestamo = :idp
                    """, {"idp": id_prestamo})
                    cur.execute("""
                        UPDATE EQUIPOS SET estatus = 'Disponible'
                        WHERE id_equipo IN (SELECT id_equipo FROM DETALLES_PRESTAMO WHERE id_prestamo = :idp)
                    """, {"idp": id_prestamo})
                conn.commit()
            messagebox.showinfo("Éxito", f"Devolución del préstamo #{id_prestamo} registrada.")
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def eliminar_prestamo(self):
        if self.rol != "Administrador":
            messagebox.showwarning("Permiso denegado", "Solo el Administrador puede eliminar registros históricos.")
            return
        sel = self.tree_prest.selection()
        if not sel:
            messagebox.showwarning("Selección", "Selecciona un préstamo para eliminar.")
            return
        id_prestamo = self.tree_prest.item(sel[0], "values")[0]
        if not messagebox.askyesno("Confirmar", f"¿Eliminar el préstamo #{id_prestamo}?"):
            return
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE EQUIPOS SET estatus = 'Disponible'
                        WHERE id_equipo IN (SELECT id_equipo FROM DETALLES_PRESTAMO WHERE id_prestamo = :idp)
                    """, {"idp": id_prestamo})
                    cur.execute("DELETE FROM PRESTAMOS WHERE id_prestamo = :idp", {"idp": id_prestamo})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def construir_tab_equipos(self):
        frm = ttk.LabelFrame(self.tab_equipos, text="Gestión de Equipos", padding=10)
        frm.pack(fill="x", pady=5)

        ttk.Label(frm, text="Nombre Equipo:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.ent_eq_nom = ttk.Entry(frm, width=28)
        self.ent_eq_nom.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm, text="No. Serie:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.ent_eq_ser = ttk.Entry(frm, width=22)
        self.ent_eq_ser.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(frm, text="Estatus:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.cb_eq_est = ttk.Combobox(frm, values=["Disponible", "Prestado", "Mantenimiento"], state="readonly", width=25)
        self.cb_eq_est.set("Disponible")
        self.cb_eq_est.grid(row=1, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Laboratorio:").grid(row=1, column=2, sticky="w", padx=5, pady=4)
        self.cb_eq_lab = ttk.Combobox(frm, width=30, state="readonly")
        self.cb_eq_lab.grid(row=1, column=3, padx=5, pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=2, column=0, columnspan=4, pady=6)
        ttk.Button(btns, text="Agregar", command=self.crear_equipo).pack(side="left", padx=4)
        ttk.Button(btns, text="Actualizar Seleccionado", command=self.actualizar_equipo).pack(side="left", padx=4)
        ttk.Button(btns, text="Eliminar", command=self.eliminar_equipo).pack(side="left", padx=4)

        cols = ("ID", "Nombre", "Número de Serie", "Estatus", "Laboratorio")
        self.tree_eq = ttk.Treeview(self.tab_equipos, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_eq.heading(c, text=c)
            self.tree_eq.column(c, width=160, anchor="center")
        self.tree_eq.column("ID", width=50)
        self.tree_eq.pack(fill="both", expand=True, pady=5)
        self.tree_eq.bind("<<TreeviewSelect>>", self.seleccionar_equipo)

    def cargar_equipos(self):
        for row in self.tree_eq.get_children():
            self.tree_eq.delete(row)
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT eq.id_equipo, eq.nombre_equipo, eq.numero_serie, eq.estatus,
                               l.id_laboratorio || ' - ' || l.nombre_lab
                        FROM EQUIPOS eq
                        JOIN LABORATORIOS l ON eq.id_laboratorio = l.id_laboratorio
                        ORDER BY eq.id_equipo
                    """)
                    for r in cur.fetchall():
                        self.tree_eq.insert("", "end", values=r)
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def seleccionar_equipo(self, _event):
        sel = self.tree_eq.selection()
        if not sel:
            return
        vals = self.tree_eq.item(sel[0], "values")
        self.ent_eq_nom.delete(0, "end")
        self.ent_eq_nom.insert(0, vals[1])
        self.ent_eq_ser.delete(0, "end")
        self.ent_eq_ser.insert(0, vals[2])
        self.cb_eq_est.set(vals[3])
        self.cb_eq_lab.set(vals[4])

    def crear_equipo(self):
        if not self.ent_eq_nom.get() or not self.ent_eq_ser.get() or not self.cb_eq_lab.get():
            messagebox.showwarning("Campos incompletos", "Llena todos los campos del equipo.")
            return
        id_lab = int(self.cb_eq_lab.get().split(" - ")[0])
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO EQUIPOS (nombre_equipo, numero_serie, estatus, id_laboratorio)
                        VALUES (:nom, :ser, :est, :lab)
                    """, {"nom": self.ent_eq_nom.get(), "ser": self.ent_eq_ser.get(),
                          "est": self.cb_eq_est.get(), "lab": id_lab})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def actualizar_equipo(self):
        sel = self.tree_eq.selection()
        if not sel:
            messagebox.showwarning("Selección", "Selecciona un equipo.")
            return
        id_eq = self.tree_eq.item(sel[0], "values")[0]
        id_lab = int(self.cb_eq_lab.get().split(" - ")[0])
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE EQUIPOS
                        SET nombre_equipo = :nom, numero_serie = :ser, estatus = :est, id_laboratorio = :lab
                        WHERE id_equipo = :ideq
                    """, {"nom": self.ent_eq_nom.get(), "ser": self.ent_eq_ser.get(),
                          "est": self.cb_eq_est.get(), "lab": id_lab, "ideq": id_eq})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def eliminar_equipo(self):
        sel = self.tree_eq.selection()
        if not sel:
            return
        id_eq = self.tree_eq.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM EQUIPOS WHERE id_equipo = :ideq", {"ideq": id_eq})
                conn.commit()
            self.refrescar_todo()
        except oracledb.IntegrityError:
            messagebox.showerror("Integridad Referencial", "No se puede eliminar un equipo con préstamos registrados.")
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def construir_tab_estudiantes(self):
        frm = ttk.LabelFrame(self.tab_estudiantes, text="Gestión de Estudiantes", padding=10)
        frm.pack(fill="x", pady=5)

        ttk.Label(frm, text="Matrícula:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.ent_est_mat = ttk.Entry(frm, width=20)
        self.ent_est_mat.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Nombre:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.ent_est_nom = ttk.Entry(frm, width=25)
        self.ent_est_nom.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(frm, text="Apellido:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.ent_est_ape = ttk.Entry(frm, width=25)
        self.ent_est_ape.grid(row=1, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Correo (@uach.mx):").grid(row=1, column=2, sticky="w", padx=5, pady=4)
        self.ent_est_cor = ttk.Entry(frm, width=28)
        self.ent_est_cor.grid(row=1, column=3, padx=5, pady=4)

        ttk.Label(frm, text="Carrera:").grid(row=2, column=0, sticky="w", padx=5, pady=4)
        self.cb_est_car = ttk.Combobox(frm, width=40, state="readonly")
        self.cb_est_car.grid(row=2, column=1, columnspan=2, sticky="w", padx=5, pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=2, column=3, pady=5)
        ttk.Button(btns, text="Agregar", command=self.crear_estudiante).pack(side="left", padx=3)
        ttk.Button(btns, text="Actualizar", command=self.actualizar_estudiante).pack(side="left", padx=3)
        ttk.Button(btns, text="Eliminar", command=self.eliminar_estudiante).pack(side="left", padx=3)

        cols = ("Matrícula", "Nombre", "Apellido", "Correo", "Carrera")
        self.tree_est = ttk.Treeview(self.tab_estudiantes, columns=cols, show="headings", height=13)
        for c in cols:
            self.tree_est.heading(c, text=c)
            self.tree_est.column(c, width=170, anchor="center")
        self.tree_est.column("Matrícula", width=90)
        self.tree_est.pack(fill="both", expand=True, pady=5)
        self.tree_est.bind("<<TreeviewSelect>>", self.seleccionar_estudiante)

    def cargar_estudiantes(self):
        for row in self.tree_est.get_children():
            self.tree_est.delete(row)
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT e.matricula, e.nombre, e.apellido, e.correo_institucional,
                               c.id_carrera || ' - ' || c.nombre_carrera
                        FROM ESTUDIANTES e
                        JOIN CARRERAS c ON e.id_carrera = c.id_carrera
                        ORDER BY e.matricula
                    """)
                    for r in cur.fetchall():
                        self.tree_est.insert("", "end", values=r)
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def seleccionar_estudiante(self, _event):
        sel = self.tree_est.selection()
        if not sel:
            return
        v = self.tree_est.item(sel[0], "values")
        for ent, val in [(self.ent_est_mat, v[0]), (self.ent_est_nom, v[1]),
                         (self.ent_est_ape, v[2]), (self.ent_est_cor, v[3])]:
            ent.delete(0, "end")
            ent.insert(0, val)
        self.cb_est_car.set(v[4])

    def crear_estudiante(self):
        if not self.cb_est_car.get():
            return
        id_car = int(self.cb_est_car.get().split(" - ")[0])
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO ESTUDIANTES (matricula, nombre, apellido, correo_institucional, id_carrera)
                        VALUES (:m, :n, :a, :c, :car)
                    """, {"m": self.ent_est_mat.get(), "n": self.ent_est_nom.get(),
                          "a": self.ent_est_ape.get(), "c": self.ent_est_cor.get(), "car": id_car})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def actualizar_estudiante(self):
        if not self.ent_est_mat.get() or not self.cb_est_car.get():
            return
        id_car = int(self.cb_est_car.get().split(" - ")[0])
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE ESTUDIANTES
                        SET nombre = :n, apellido = :a, correo_institucional = :c, id_carrera = :car
                        WHERE matricula = :m
                    """, {"m": self.ent_est_mat.get(), "n": self.ent_est_nom.get(),
                          "a": self.ent_est_ape.get(), "c": self.ent_est_cor.get(), "car": id_car})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def eliminar_estudiante(self):
        if self.rol != "Administrador":
            messagebox.showwarning("Permiso denegado", "Solo el Administrador puede eliminar estudiantes.")
            return
        sel = self.tree_est.selection()
        if not sel:
            return
        mat = self.tree_est.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM ESTUDIANTES WHERE matricula = :m", {"m": mat})
                conn.commit()
            self.refrescar_todo()
        except oracledb.IntegrityError:
            messagebox.showerror("Integridad Referencial", "El estudiante tiene préstamos asociados.")
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def construir_tab_labs(self):
        frm = ttk.LabelFrame(self.tab_labs, text="Gestión de Laboratorios", padding=10)
        frm.pack(fill="x", pady=5)

        ttk.Label(frm, text="Nombre Lab:").grid(row=0, column=0, padx=5, pady=4)
        self.ent_lab_nom = ttk.Entry(frm, width=28)
        self.ent_lab_nom.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Edificio:").grid(row=0, column=2, padx=5, pady=4)
        self.ent_lab_edi = ttk.Entry(frm, width=18)
        self.ent_lab_edi.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(frm, text="Encargado:").grid(row=1, column=0, padx=5, pady=4)
        self.ent_lab_enc = ttk.Entry(frm, width=28)
        self.ent_lab_enc.grid(row=1, column=1, padx=5, pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=1, column=2, columnspan=2)
        ttk.Button(btns, text="Agregar", command=self.crear_lab).pack(side="left", padx=4)
        ttk.Button(btns, text="Actualizar", command=self.actualizar_lab).pack(side="left", padx=4)
        ttk.Button(btns, text="Eliminar", command=self.eliminar_lab).pack(side="left", padx=4)

        cols = ("ID", "Nombre Laboratorio", "Edificio", "Encargado")
        self.tree_labs = ttk.Treeview(self.tab_labs, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_labs.heading(c, text=c)
            self.tree_labs.column(c, width=210, anchor="center")
        self.tree_labs.column("ID", width=50)
        self.tree_labs.pack(fill="both", expand=True, pady=5)
        self.tree_labs.bind("<<TreeviewSelect>>", self.seleccionar_lab)

    def cargar_labs(self):
        for row in self.tree_labs.get_children():
            self.tree_labs.delete(row)
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id_laboratorio, nombre_lab, edificio, encargado FROM LABORATORIOS ORDER BY id_laboratorio")
                    filas = cur.fetchall()
                    for r in filas:
                        self.tree_labs.insert("", "end", values=r)
                    self.cb_eq_lab["values"] = [f"{r[0]} - {r[1]}" for r in filas]
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def seleccionar_lab(self, _event):
        sel = self.tree_labs.selection()
        if not sel:
            return
        v = self.tree_labs.item(sel[0], "values")
        for ent, val in [(self.ent_lab_nom, v[1]), (self.ent_lab_edi, v[2]), (self.ent_lab_enc, v[3])]:
            ent.delete(0, "end")
            ent.insert(0, val)

    def crear_lab(self):
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO LABORATORIOS (nombre_lab, edificio, encargado) VALUES (:n, :e, :enc)",
                                {"n": self.ent_lab_nom.get(), "e": self.ent_lab_edi.get(), "enc": self.ent_lab_enc.get()})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def actualizar_lab(self):
        sel = self.tree_labs.selection()
        if not sel:
            return
        id_l = self.tree_labs.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE LABORATORIOS SET nombre_lab = :n, edificio = :e, encargado = :enc
                        WHERE id_laboratorio = :idl
                    """, {"n": self.ent_lab_nom.get(), "e": self.ent_lab_edi.get(),
                          "enc": self.ent_lab_enc.get(), "idl": id_l})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def eliminar_lab(self):
        if self.rol != "Administrador":
            messagebox.showwarning("Permiso denegado", "Solo el Administrador puede eliminar laboratorios.")
            return
        sel = self.tree_labs.selection()
        if not sel:
            return
        id_l = self.tree_labs.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM LABORATORIOS WHERE id_laboratorio = :idl", {"idl": id_l})
                conn.commit()
            self.refrescar_todo()
        except oracledb.IntegrityError:
            messagebox.showerror("Integridad Referencial", "No se puede eliminar un laboratorio que tiene equipos.")
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def construir_tab_carreras(self):
        frm = ttk.LabelFrame(self.tab_carreras, text="Gestión de Carreras", padding=10)
        frm.pack(fill="x", pady=5)

        ttk.Label(frm, text="Nombre Carrera:").grid(row=0, column=0, padx=5, pady=4)
        self.ent_car_nom = ttk.Entry(frm, width=32)
        self.ent_car_nom.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm, text="Departamento:").grid(row=0, column=2, padx=5, pady=4)
        self.ent_car_dep = ttk.Entry(frm, width=25)
        self.ent_car_dep.grid(row=0, column=3, padx=5, pady=4)

        btns = ttk.Frame(frm)
        btns.grid(row=1, column=0, columnspan=4, pady=6)
        ttk.Button(btns, text="Agregar", command=self.crear_carrera).pack(side="left", padx=4)
        ttk.Button(btns, text="Actualizar", command=self.actualizar_carrera).pack(side="left", padx=4)
        ttk.Button(btns, text="Eliminar", command=self.eliminar_carrera).pack(side="left", padx=4)

        cols = ("ID", "Nombre de Carrera", "Departamento")
        self.tree_car = ttk.Treeview(self.tab_carreras, columns=cols, show="headings", height=14)
        for c in cols:
            self.tree_car.heading(c, text=c)
            self.tree_car.column(c, width=280, anchor="center")
        self.tree_car.column("ID", width=60)
        self.tree_car.pack(fill="both", expand=True, pady=5)
        self.tree_car.bind("<<TreeviewSelect>>", self.seleccionar_carrera)

    def cargar_carreras(self):
        for row in self.tree_car.get_children():
            self.tree_car.delete(row)
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id_carrera, nombre_carrera, departamento FROM CARRERAS ORDER BY id_carrera")
                    filas = cur.fetchall()
                    for r in filas:
                        self.tree_car.insert("", "end", values=r)
                    self.cb_est_car["values"] = [f"{r[0]} - {r[1]}" for r in filas]
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def seleccionar_carrera(self, _event):
        sel = self.tree_car.selection()
        if not sel:
            return
        v = self.tree_car.item(sel[0], "values")
        self.ent_car_nom.delete(0, "end")
        self.ent_car_nom.insert(0, v[1])
        self.ent_car_dep.delete(0, "end")
        self.ent_car_dep.insert(0, v[2])

    def crear_carrera(self):
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO CARRERAS (nombre_carrera, departamento) VALUES (:n, :d)",
                                {"n": self.ent_car_nom.get(), "d": self.ent_car_dep.get()})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def actualizar_carrera(self):
        sel = self.tree_car.selection()
        if not sel:
            return
        id_c = self.tree_car.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("UPDATE CARRERAS SET nombre_carrera = :n, departamento = :d WHERE id_carrera = :idc",
                                {"n": self.ent_car_nom.get(), "d": self.ent_car_dep.get(), "idc": id_c})
                conn.commit()
            self.refrescar_todo()
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))

    def eliminar_carrera(self):
        if self.rol != "Administrador":
            messagebox.showwarning("Permiso denegado", "Solo el Administrador puede eliminar carreras.")
            return
        sel = self.tree_car.selection()
        if not sel:
            return
        id_c = self.tree_car.item(sel[0], "values")[0]
        try:
            with obtener_conexion() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM CARRERAS WHERE id_carrera = :idc", {"idc": id_c})
                conn.commit()
            self.refrescar_todo()
        except oracledb.IntegrityError:
            messagebox.showerror("Integridad Referencial", "No se puede eliminar una carrera con estudiantes registrados.")
        except oracledb.Error as e:
            messagebox.showerror("Error Oracle", str(e))


if __name__ == "__main__":
    VentanaLogin().mainloop()