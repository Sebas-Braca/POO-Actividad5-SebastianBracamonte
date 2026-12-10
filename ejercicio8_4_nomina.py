from builtins import ValueError
import os
import tkinter as tk
from enum import Enum
from tkinter import ttk, messagebox, filedialog


def dar_formato(valor):
    texto = f"{valor:,.2f}"
    return "$" + texto.replace(",", "_").replace(".", ",").replace("_", ".")


class TipoCargo(Enum):
    DIRECTIVO = 1
    ESTRATEGICO = 2
    OPERATIVO = 3


class Empleado:

    def __init__(self, nombre, apellidos, genero, cargo, salario_dia,
                 dias_trabajados, otros_ingresos, pagos_salud, aporte_pensiones):
        self.nombre = nombre
        self.apellidos = apellidos
        self.genero = genero
        self.cargo = cargo
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_nomina(self):
        return (self.dias_trabajados * self.salario_dia + self.otros_ingresos
                - self.pagos_salud - self.aporte_pensiones)

    def convertir_texto(self):
        lineas = ["Nombre: " + self.nombre,
                  "Apellidos: " + self.apellidos,
                  "Género: " + self.genero,
                  "Cargo: " + self.cargo.name,
                  "Salario por día: " + dar_formato(self.salario_dia),
                  "Días trabajados: " + str(self.dias_trabajados),
                  "Otros ingresos: " + dar_formato(self.otros_ingresos),
                  "Pagos por salud: " + dar_formato(self.pagos_salud),
                  "Aporte pensiones: " + dar_formato(self.aporte_pensiones),
                  "Sueldo mensual: " + dar_formato(self.calcular_nomina())]
        return "\n".join(lineas) + "\n"


class ListaEmpleados:

    def __init__(self):
        self.lista = []
        self.total_nomina = 0

    def agregar_empleado(self, empleado):
        self.lista.append(empleado)

    def calcular_total_nomina(self):
        self.total_nomina = 0
        for empleado in self.lista:
            self.total_nomina = self.total_nomina + empleado.calcular_nomina()
        return self.total_nomina

    def convertir_texto(self):
        texto = ""
        for empleado in self.lista:
            texto = texto + empleado.convertir_texto() + "\n"
        texto = texto + "Total de la nómina de la empresa: " + dar_formato(self.calcular_total_nomina())
        return texto


class VentanaPrincipal(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.resizable(False, False)
        self.empleados = ListaEmpleados()
        self.inicio()
        x = (self.winfo_screenwidth() - 400) // 2
        y = (self.winfo_screenheight() - 200) // 2
        self.geometry("400x200+" + str(x) + "+" + str(y))

    def inicio(self):
        self.barra = tk.Menu(self)
        self.menu = tk.Menu(self.barra, tearoff=0)
        self.menu.add_command(label="Agregar empleado", command=self.agregar_empleado)
        self.menu.add_command(label="Calcular nómina", command=self.calcular_nomina)
        self.menu.add_command(label="Guardar archivo", command=self.guardar_archivo)
        self.barra.add_cascade(label="Nómina", menu=self.menu)
        self.config(menu=self.barra)

        titulo = tk.Label(self, text="Nómina de empleados", font=("Arial", 14, "bold"))
        titulo.place(x=20, y=50, width=360, height=30)
        indicacion = tk.Label(self, text="Seleccione una opción del menú Nómina")
        indicacion.place(x=20, y=95, width=360, height=23)

    def agregar_empleado(self):
        VentanaAgregarEmpleado(self, self.empleados)

    def calcular_nomina(self):
        if len(self.empleados.lista) == 0:
            messagebox.showwarning("Sin empleados", "Primero debe agregar al menos un empleado.")
            return
        VentanaNomina(self, self.empleados)

    def guardar_archivo(self):
        if len(self.empleados.lista) == 0:
            messagebox.showwarning("Sin empleados", "Primero debe agregar al menos un empleado.")
            return
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta donde se guardará el archivo")
        if carpeta == "":
            return
        try:
            ruta = os.path.join(carpeta, "Nómina.txt")
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self.empleados.convertir_texto())
            messagebox.showinfo("Mensaje", "El archivo de la nómina Nómina.txt se ha creado en " + carpeta)
        except OSError:
            messagebox.showerror("Error", "No se pudo crear el archivo.")


class VentanaAgregarEmpleado(tk.Toplevel):

    def __init__(self, padre, empleados):
        super().__init__(padre)
        self.title("Agregar empleado")
        self.resizable(False, False)
        self.empleados = empleados
        self.inicio()
        self.geometry("420x420")

    def inicio(self):
        etiquetas = {20: "Nombre:", 50: "Apellidos:", 80: "Cargo:", 155: "Género:", 190: "Salario por día:",
                     220: "Días trabajados:", 250: "Otros ingresos:", 280: "Pagos por salud:",
                     310: "Aporte pensiones:"}
        for y in etiquetas:
            etiqueta = tk.Label(self, text=etiquetas[y], anchor="w")
            etiqueta.place(x=20, y=y, width=125, height=23)

        self.campo_nombre = tk.Entry(self)
        self.campo_nombre.place(x=150, y=20, width=250, height=23)
        self.campo_apellidos = tk.Entry(self)
        self.campo_apellidos.place(x=150, y=50, width=250, height=23)

        self.lista_cargo = tk.Listbox(self, height=3, exportselection=False)
        self.lista_cargo.insert(tk.END, "Directivo")
        self.lista_cargo.insert(tk.END, "Estratégico")
        self.lista_cargo.insert(tk.END, "Operativo")
        self.lista_cargo.place(x=150, y=80, width=250, height=62)

        self.var_masculino = tk.BooleanVar()
        self.var_femenino = tk.BooleanVar()
        self.check_masculino = tk.Checkbutton(self, text="Masculino", variable=self.var_masculino,
                                              command=self.elegir_masculino)
        self.check_masculino.place(x=150, y=153, width=100, height=25)
        self.check_femenino = tk.Checkbutton(self, text="Femenino", variable=self.var_femenino,
                                             command=self.elegir_femenino)
        self.check_femenino.place(x=260, y=153, width=100, height=25)

        self.campo_salario = tk.Entry(self)
        self.campo_salario.place(x=150, y=190, width=250, height=23)
        self.campo_dias = tk.Spinbox(self, from_=1, to=31)
        self.campo_dias.place(x=150, y=220, width=80, height=23)
        self.campo_otros = tk.Entry(self)
        self.campo_otros.place(x=150, y=250, width=250, height=23)
        self.campo_salud = tk.Entry(self)
        self.campo_salud.place(x=150, y=280, width=250, height=23)
        self.campo_pensiones = tk.Entry(self)
        self.campo_pensiones.place(x=150, y=310, width=250, height=23)

        self.boton_agregar = tk.Button(self, text="Agregar", command=self.agregar)
        self.boton_agregar.place(x=150, y=360, width=120, height=28)
        self.boton_cerrar = tk.Button(self, text="Cerrar", command=self.destroy)
        self.boton_cerrar.place(x=280, y=360, width=120, height=28)

    def elegir_masculino(self):
        if self.var_masculino.get():
            self.var_femenino.set(False)

    def elegir_femenino(self):
        if self.var_femenino.get():
            self.var_masculino.set(False)

    def agregar(self):
        nombre = self.campo_nombre.get().strip()
        apellidos = self.campo_apellidos.get().strip()
        seleccion = self.lista_cargo.curselection()
        if self.var_masculino.get():
            genero = "Masculino"
        elif self.var_femenino.get():
            genero = "Femenino"
        else:
            genero = ""

        if nombre == "" or apellidos == "" or len(seleccion) == 0 or genero == "":
            messagebox.showerror("Error", "Debe ingresar el nombre, los apellidos, el cargo y el género.")
            return

        try:
            salario_dia = float(self.campo_salario.get().strip().replace(",", "."))
            dias = int(self.campo_dias.get().strip())
            otros = float(self.campo_otros.get().strip().replace(",", "."))
            salud = float(self.campo_salud.get().strip().replace(",", "."))
            pensiones = float(self.campo_pensiones.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror("Error", "Campo nulo o error en formato de número.")
            return

        if dias < 1 or dias > 31 or salario_dia < 0 or otros < 0 or salud < 0 or pensiones < 0:
            messagebox.showerror("Error", "Los valores no pueden ser negativos y los días trabajados "
                                          "deben estar entre 1 y 31.")
            return

        cargos = [TipoCargo.DIRECTIVO, TipoCargo.ESTRATEGICO, TipoCargo.OPERATIVO]
        empleado = Empleado(nombre, apellidos, genero, cargos[seleccion[0]], salario_dia,
                            dias, otros, salud, pensiones)
        self.empleados.agregar_empleado(empleado)
        messagebox.showinfo("Mensaje", "El empleado ha sido agregado.")
        self.limpiar()

    def limpiar(self):
        for campo in (self.campo_nombre, self.campo_apellidos, self.campo_salario, self.campo_otros,
                      self.campo_salud, self.campo_pensiones):
            campo.delete(0, tk.END)
        self.campo_dias.delete(0, tk.END)
        self.campo_dias.insert(0, "1")
        self.lista_cargo.selection_clear(0, tk.END)
        self.var_masculino.set(False)
        self.var_femenino.set(False)


class VentanaNomina(tk.Toplevel):

    def __init__(self, padre, empleados):
        super().__init__(padre)
        self.title("Nómina de la empresa")
        self.resizable(False, False)
        self.empleados = empleados
        self.inicio()
        self.geometry("520x320")

    def inicio(self):
        self.tabla = ttk.Treeview(self, columns=("nombre", "apellidos", "sueldo"), show="headings")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("apellidos", text="Apellidos")
        self.tabla.heading("sueldo", text="Sueldo")
        self.tabla.column("nombre", width=150)
        self.tabla.column("apellidos", width=170)
        self.tabla.column("sueldo", width=160, anchor="e")
        self.tabla.place(x=20, y=20, width=480, height=225)

        for empleado in self.empleados.lista:
            self.tabla.insert("", tk.END, values=(empleado.nombre, empleado.apellidos,
                                                  dar_formato(empleado.calcular_nomina())))

        total = self.empleados.calcular_total_nomina()
        self.etiqueta_total = tk.Label(self, text="Total de la nómina: " + dar_formato(total),
                                       anchor="w", font=("Arial", 10, "bold"))
        self.etiqueta_total.place(x=20, y=265, width=480, height=25)


ventana = VentanaPrincipal()
ventana.mainloop()
