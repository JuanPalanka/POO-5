from datetime import datetime
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk


@dataclass
class Huesped:
    nombre: str
    apellidos: str
    documento: str
    fecha_ingreso: datetime.date


@dataclass
class Habitacion:
    numero: int
    precio: int
    huesped: Huesped | None = None

    @property
    def disponible(self):
        return self.huesped is None


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel")
        self.geometry("320x160")
        self.resizable(False, False)
        self.habitaciones = [Habitacion(i, 120000 if i <= 5 else 160000) for i in range(1, 11)]

        barra = tk.Menu(self)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Consultar habitaciones", command=self.consultar_habitaciones)
        menu.add_command(label="Salida de huéspedes", command=self.salida_huespedes)
        barra.add_cascade(label="Menú", menu=menu)
        self.config(menu=barra)

        ttk.Label(self, text="Gestión de Hotel", font=("TkDefaultFont", 12, "bold")).pack(expand=True)

    def _parsear_fecha(self, texto):
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()

    def _obtener_habitacion(self, texto):
        try:
            num = int(texto.strip())
            if 1 <= num <= 10:
                return self.habitaciones[num - 1]
        except ValueError:
            pass
        return None

    def consultar_habitaciones(self):
        win = tk.Toplevel(self)
        win.title("Habitaciones")
        win.resizable(False, False)
        win.grab_set()

        frame = ttk.Frame(win, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        etiquetas = []
        for idx, hab in enumerate(self.habitaciones):
            fila, col = divmod(idx, 5)
            estado = "Disponible" if hab.disponible else "No disponible"
            lbl = ttk.Label(
                frame,
                text=f"Habitación {hab.numero}\n${hab.precio:,}\n{estado}",
                relief="solid",
                padding=8,
                width=14,
                justify=tk.CENTER,
            )
            lbl.grid(row=fila, column=col, padx=5, pady=5)
            etiquetas.append(lbl)

        f_sel = ttk.Frame(frame)
        f_sel.grid(row=2, column=0, columnspan=5, pady=(12, 0))
        ttk.Label(f_sel, text="Habitación a ocupar:").pack(side=tk.LEFT)
        spin = ttk.Spinbox(f_sel, from_=1, to=10, width=6)
        spin.set(1)
        spin.pack(side=tk.LEFT, padx=8)

        def aceptar():
            hab = self._obtener_habitacion(spin.get())
            if not hab:
                return messagebox.showerror("Error", "Número de habitación inválido (1-10).", parent=win)
            if not hab.disponible:
                return messagebox.showerror("Error", "La habitación ya está ocupada.", parent=win)
            win.destroy()
            self.ventana_ingreso(hab)

        ttk.Button(f_sel, text="Aceptar", command=aceptar).pack(side=tk.LEFT)

    def ventana_ingreso(self, hab):
        win = tk.Toplevel(self)
        win.title(f"Ingreso - Habitación {hab.numero}")
        win.resizable(False, False)
        win.grab_set()

        frame = ttk.Frame(win, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text=f"Habitación {hab.numero} (${hab.precio:,}/día)", font=("TkDefaultFont", 10, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 8)
        )

        campos = {}
        for i, (clave, texto, defecto) in enumerate([
            ("fecha", "Fecha ingreso (AAAA-MM-DD):", datetime.today().strftime("%Y-%m-%d")),
            ("nombre", "Nombre:", ""),
            ("apellidos", "Apellidos:", ""),
            ("documento", "Documento:", ""),
        ], start=1):
            ttk.Label(frame, text=texto).grid(row=i, column=0, sticky=tk.W, pady=3)
            ent = ttk.Entry(frame, width=24)
            if defecto:
                ent.insert(0, defecto)
            ent.grid(row=i, column=1, pady=3, padx=(8, 0))
            campos[clave] = ent

        def registrar():
            nom = campos["nombre"].get().strip()
            ape = campos["apellidos"].get().strip()
            doc = campos["documento"].get().strip()
            if not nom or not ape or not doc:
                return messagebox.showerror("Error", "Todos los campos son obligatorios.", parent=win)
            try:
                fecha = self._parsear_fecha(campos["fecha"].get())
            except ValueError:
                return messagebox.showerror("Error", "Fecha inválida. Use el formato AAAA-MM-DD.", parent=win)

            hab.huesped = Huesped(nom, ape, doc, fecha)
            messagebox.showinfo("Registro exitoso", "El huésped ha sido registrado.", parent=win)
            win.destroy()

        f_btn = ttk.Frame(frame)
        f_btn.grid(row=5, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(f_btn, text="Aceptar", command=registrar).pack(side=tk.LEFT, padx=5)
        ttk.Button(f_btn, text="Cancelar", command=win.destroy).pack(side=tk.LEFT, padx=5)
        campos["nombre"].focus_set()

    def salida_huespedes(self):
        win = tk.Toplevel(self)
        win.title("Salida de huéspedes")
        win.resizable(False, False)
        win.grab_set()

        frame = ttk.Frame(win, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Número de habitación a entregar:").grid(row=0, column=0, padx=(0, 8))
        ent = ttk.Entry(frame, width=10)
        ent.grid(row=0, column=1)
        ent.focus_set()

        def aceptar():
            hab = self._obtener_habitacion(ent.get())
            if not hab:
                return messagebox.showerror("Error", "Número de habitación inválido (1-10).", parent=win)
            if hab.disponible:
                return messagebox.showerror("Error", "La habitación no está ocupada.", parent=win)
            win.destroy()
            self.ventana_salida(hab)

        ttk.Button(frame, text="Aceptar", command=aceptar).grid(row=1, column=0, columnspan=2, pady=(10, 0))

    def ventana_salida(self, hab):
        win = tk.Toplevel(self)
        win.title(f"Salida - Habitación {hab.numero}")
        win.resizable(False, False)
        win.grab_set()

        frame = ttk.Frame(win, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        h = hab.huesped
        ttk.Label(frame, text=f"Habitación: {hab.numero} | Huésped: {h.nombre} {h.apellidos}").grid(
            row=0, column=0, columnspan=2, sticky=tk.W, pady=3
        )
        ttk.Label(frame, text=f"Fecha de ingreso: {h.fecha_ingreso}").grid(
            row=1, column=0, columnspan=2, sticky=tk.W, pady=3
        )

        ttk.Label(frame, text="Fecha de salida (AAAA-MM-DD):").grid(row=2, column=0, sticky=tk.W, pady=4)
        var_salida = tk.StringVar()
        ent_salida = ttk.Entry(frame, textvariable=var_salida, width=18)
        ent_salida.grid(row=2, column=1, pady=4, padx=(8, 0))
        ent_salida.focus_set()

        lbl_resumen = ttk.Label(frame, text="", font=("TkDefaultFont", 9, "bold"))
        lbl_resumen.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=6)

        f_btn = ttk.Frame(frame)
        f_btn.grid(row=4, column=0, columnspan=2, pady=(8, 0))
        btn_calcular = ttk.Button(f_btn, text="Calcular", state=tk.DISABLED)
        btn_registrar = ttk.Button(f_btn, text="Registrar salida", state=tk.DISABLED)

        def validar_fecha(*_):
            btn_registrar.config(state=tk.DISABLED)
            lbl_resumen.config(text="")
            try:
                f_sal = self._parsear_fecha(var_salida.get())
                btn_calcular.config(state=tk.NORMAL if f_sal > h.fecha_ingreso else tk.DISABLED)
            except ValueError:
                btn_calcular.config(state=tk.DISABLED)

        def calcular():
            f_sal = self._parsear_fecha(var_salida.get())
            dias = (f_sal - h.fecha_ingreso).days
            total = dias * hab.precio
            lbl_resumen.config(text=f"Días de alojamiento: {dias} | Total a pagar: ${total:,}")
            btn_registrar.config(state=tk.NORMAL)

        def registrar_salida():
            hab.huesped = None
            messagebox.showinfo("Salida registrada", f"La habitación {hab.numero} ahora está disponible.", parent=win)
            win.destroy()

        var_salida.trace_add("write", validar_fecha)
        btn_calcular.config(command=calcular)
        btn_registrar.config(command=registrar_salida)

        btn_calcular.pack(side=tk.LEFT, padx=5)
        btn_registrar.pack(side=tk.LEFT, padx=5)


if __name__ == "__main__":
    App().mainloop()
