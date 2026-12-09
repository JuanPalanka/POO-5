import os
import tkinter as tk
from dataclasses import dataclass
from tkinter import filedialog, messagebox, ttk


@dataclass
class Empleado:
    nombre: str
    apellidos: str
    cargo: str
    genero: str
    salario_dia: float
    dias: int
    otros: float
    salud: float
    pension: float

    def sueldo(self):
        return (self.dias * self.salario_dia) + self.otros - self.salud - self.pension


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.geometry("360x180")
        self.resizable(False, False)
        self.empleados = []

        barra = tk.Menu(self)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu.add_command(label="Calcular nómina", command=self.abrir_nomina)
        menu.add_command(label="Guardar archivo", command=self.guardar)
        barra.add_cascade(label="Menú", menu=menu)
        self.config(menu=barra)

        self.lbl_info = ttk.Label(self, text="Empleados registrados: 0", font=("TkDefaultFont", 11))
        self.lbl_info.pack(expand=True)

    def abrir_agregar(self):
        win = tk.Toplevel(self)
        win.title("Agregar empleado")
        win.resizable(False, False)
        win.grab_set()

        frame = ttk.Frame(win, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        campos = {}
        for i, (clave, texto, defecto) in enumerate([
            ("nombre", "Nombre:", ""),
            ("apellidos", "Apellidos:", ""),
            ("salario", "Salario por día:", ""),
            ("otros", "Otros ingresos:", "0"),
            ("salud", "Pagos por salud:", "0"),
            ("pension", "Aporte pensiones:", "0"),
        ]):
            ttk.Label(frame, text=texto).grid(row=i, column=0, sticky=tk.W, pady=3)
            ent = ttk.Entry(frame, width=25)
            if defecto:
                ent.insert(0, defecto)
            ent.grid(row=i, column=1, pady=3, padx=(8, 0))
            campos[clave] = ent

        ttk.Label(frame, text="Cargo:").grid(row=6, column=0, sticky=tk.NW, pady=3)
        lista_cargo = tk.Listbox(frame, height=3, exportselection=False)
        for c in ("Directivo", "Estratégico", "Operativo"):
            lista_cargo.insert(tk.END, c)
        lista_cargo.selection_set(0)
        lista_cargo.grid(row=6, column=1, sticky=tk.EW, pady=3, padx=(8, 0))

        ttk.Label(frame, text="Género:").grid(row=7, column=0, sticky=tk.W, pady=3)
        f_gen = ttk.Frame(frame)
        f_gen.grid(row=7, column=1, sticky=tk.W, pady=3, padx=(8, 0))
        v_m, v_f = tk.BooleanVar(value=True), tk.BooleanVar(value=False)

        def set_gen(es_m):
            v_m.set(es_m)
            v_f.set(not es_m)

        ttk.Checkbutton(f_gen, text="Masculino", variable=v_m, command=lambda: set_gen(True)).pack(side=tk.LEFT)
        ttk.Checkbutton(f_gen, text="Femenino", variable=v_f, command=lambda: set_gen(False)).pack(side=tk.LEFT, padx=(8, 0))

        ttk.Label(frame, text="Días trabajados:").grid(row=8, column=0, sticky=tk.W, pady=3)
        spin_dias = ttk.Spinbox(frame, from_=1, to=31, width=23)
        spin_dias.set(30)
        spin_dias.grid(row=8, column=1, pady=3, padx=(8, 0))

        def agregar():
            nom = campos["nombre"].get().strip()
            ape = campos["apellidos"].get().strip()
            sel = lista_cargo.curselection()
            if not nom or not ape or not sel:
                return messagebox.showerror("Error", "Complete los campos obligatorios.", parent=win)
            try:
                sal = float(campos["salario"].get())
                dias = int(spin_dias.get())
                otros = float(campos["otros"].get())
                salud = float(campos["salud"].get())
                pen = float(campos["pension"].get())
            except ValueError:
                return messagebox.showerror("Error", "Ingrese valores numéricos válidos.", parent=win)

            if not (1 <= dias <= 31) or min(sal, otros, salud, pen) < 0:
                return messagebox.showerror("Error", "Verifique días (1-31) y montos no negativos.", parent=win)

            genero = "Masculino" if v_m.get() else "Femenino"
            self.empleados.append(Empleado(nom, ape, lista_cargo.get(sel[0]), genero, sal, dias, otros, salud, pen))
            self.lbl_info.config(text=f"Empleados registrados: {len(self.empleados)}")
            messagebox.showinfo("Listo", "Empleado agregado.", parent=win)
            for k in ("nombre", "apellidos", "salario"):
                campos[k].delete(0, tk.END)
            for k in ("otros", "salud", "pension"):
                campos[k].delete(0, tk.END)
                campos[k].insert(0, "0")
            spin_dias.set(30)
            campos["nombre"].focus_set()

        ttk.Button(frame, text="Agregar", command=agregar).grid(row=9, column=0, columnspan=2, pady=(10, 0))
        campos["nombre"].focus_set()

    def abrir_nomina(self):
        if not self.empleados:
            return messagebox.showinfo("Información", "No hay empleados registrados.", parent=self)

        win = tk.Toplevel(self)
        win.title("Nómina")
        win.geometry("500x320")

        frame = ttk.Frame(win, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        tabla = ttk.Treeview(frame, columns=("Nombre", "Apellidos", "Sueldo"), show="headings")
        for col in ("Nombre", "Apellidos", "Sueldo"):
            tabla.heading(col, text=col)
            tabla.column(col, width=150, anchor=tk.E if col == "Sueldo" else tk.W)
        tabla.pack(fill=tk.BOTH, expand=True)

        for e in self.empleados:
            tabla.insert("", tk.END, values=(e.nombre, e.apellidos, f"${e.sueldo():,.2f}"))

        total = sum(e.sueldo() for e in self.empleados)
        ttk.Label(frame, text=f"Total nómina: ${total:,.2f}", font=("TkDefaultFont", 10, "bold")).pack(anchor=tk.W, pady=(10, 0))

    def guardar(self):
        if not self.empleados:
            return messagebox.showwarning("Advertencia", "No hay empleados registrados.", parent=self)

        carpeta = filedialog.askdirectory(title="Seleccionar carpeta", parent=self)
        if not carpeta:
            return

        lineas = []
        for e in self.empleados:
            lineas.append(
                f"Nombre: {e.nombre} {e.apellidos} | Cargo: {e.cargo} | Género: {e.genero}\n"
                f"Salario/día: ${e.salario_dia:,.2f} | Días: {e.dias} | Otros: ${e.otros:,.2f} | "
                f"Salud: ${e.salud:,.2f} | Pensión: ${e.pension:,.2f}\n"
                f"Sueldo mensual: ${e.sueldo():,.2f}\n" + "-" * 40
            )
        lineas.append(f"Total nómina de la empresa: ${sum(e.sueldo() for e in self.empleados):,.2f}\n")

        ruta = os.path.join(carpeta, "Nómina.txt")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("\n".join(lineas))
        messagebox.showinfo("Guardado", f"Archivo generado en:\n{ruta}", parent=self)


App().mainloop()