import tkinter as tk
from datetime import datetime
from tkinter import messagebox


def dar_formato(valor):
    return "$" + f"{valor:,.0f}".replace(",", ".")


def leer_fecha(texto):
    return datetime.strptime(texto.strip(), "%d/%m/%Y")


class Huesped:

    def __init__(self, nombre, apellidos, documento):
        self.nombre = nombre
        self.apellidos = apellidos
        self.documento = documento


class Habitacion:

    def __init__(self, numero, precio):
        self.numero = numero
        self.precio = precio
        self.disponible = True
        self.huesped = None
        self.fecha_ingreso = None

    def ocupar(self, huesped, fecha_ingreso):
        self.huesped = huesped
        self.fecha_ingreso = fecha_ingreso
        self.disponible = False

    def liberar(self):
        self.huesped = None
        self.fecha_ingreso = None
        self.disponible = True


class Hotel:

    def __init__(self):
        self.habitaciones = []
        for numero in range(1, 11):
            if numero <= 5:
                precio = 120000
            else:
                precio = 160000
            self.habitaciones.append(Habitacion(numero, precio))

    def buscar_habitacion(self, numero):
        return self.habitaciones[numero - 1]

    def calcular_dias(self, habitacion, fecha_salida):
        return (fecha_salida - habitacion.fecha_ingreso).days

    def calcular_total(self, habitacion, fecha_salida):
        return self.calcular_dias(habitacion, fecha_salida) * habitacion.precio


def leer_numero_habitacion(texto):
    """Devuelve el numero de habitacion o None si el dato es incorrecto."""
    try:
        numero = int(texto.strip())
    except ValueError:
        return None
    if numero < 1 or numero > 10:
        return None
    return numero


class VentanaPrincipal(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Hotel")
        self.resizable(False, False)
        self.hotel = Hotel()
        self.inicio()
        x = (self.winfo_screenwidth() - 400) // 2
        y = (self.winfo_screenheight() - 200) // 2
        self.geometry("400x200+" + str(x) + "+" + str(y))

    def inicio(self):
        self.barra = tk.Menu(self)
        self.menu = tk.Menu(self.barra, tearoff=0)
        self.menu.add_command(label="Consultar habitaciones", command=self.consultar_habitaciones)
        self.menu.add_command(label="Salida de huéspedes", command=self.salida_huespedes)
        self.barra.add_cascade(label="Hotel", menu=self.menu)
        self.config(menu=self.barra)

        titulo = tk.Label(self, text="Gestión del hotel", font=("Arial", 14, "bold"))
        titulo.pack(pady=(45, 8))
        indicacion = tk.Label(self, text="Seleccione una opción del menú Hotel")
        indicacion.pack()

    def consultar_habitaciones(self):
        VentanaHabitaciones(self, self.hotel)

    def salida_huespedes(self):
        VentanaSolicitarSalida(self, self.hotel)


class VentanaHabitaciones(tk.Toplevel):

    def __init__(self, padre, hotel):
        super().__init__(padre)
        self.title("Habitaciones")
        self.resizable(False, False)
        self.hotel = hotel
        self.inicio()

    def inicio(self):
        # las habitaciones van en una cuadricula de 2 filas y 5 columnas
        marco = tk.Frame(self)
        marco.pack(padx=15, pady=15)
        self.celdas = []
        for i in range(10):
            celda = tk.Label(marco, width=15, height=4, relief="groove")
            celda.grid(row=i // 5, column=i % 5, padx=4, pady=4)
            self.celdas.append(celda)
        self.actualizar()

        fila = tk.Frame(self)
        fila.pack(pady=(0, 15))
        etiqueta = tk.Label(fila, text="Número de habitación a ocupar:")
        etiqueta.pack(side="left", padx=5)
        self.campo_numero = tk.Entry(fila, width=6)
        self.campo_numero.pack(side="left", padx=5)
        self.boton_seleccionar = tk.Button(fila, text="Seleccionar", command=self.seleccionar)
        self.boton_seleccionar.pack(side="left", padx=5)

    def actualizar(self):
        for i in range(10):
            habitacion = self.hotel.habitaciones[i]
            if habitacion.disponible:
                estado = "Disponible"
                color = "#c6efce"
            else:
                estado = "No disponible"
                color = "#f4b6b6"
            texto = ("Habitación " + str(habitacion.numero) + "\n" + dar_formato(habitacion.precio)
                     + " / día\n" + estado)
            self.celdas[i].config(text=texto, bg=color)

    def seleccionar(self):
        numero = leer_numero_habitacion(self.campo_numero.get())
        if numero is None:
            messagebox.showerror("Error", "Debe ingresar un número de habitación entre 1 y 10.")
            return
        habitacion = self.hotel.buscar_habitacion(numero)
        if not habitacion.disponible:
            messagebox.showerror("Error", "La habitación " + str(numero) + " no está disponible.")
            return
        VentanaRegistro(self, self.hotel, habitacion)


class VentanaRegistro(tk.Toplevel):

    def __init__(self, padre, hotel, habitacion):
        super().__init__(padre)
        self.title("Registro de huésped")
        self.resizable(False, False)
        self.padre = padre
        self.hotel = hotel
        self.habitacion = habitacion
        self.inicio()

    def inicio(self):
        titulo = tk.Label(self, text="Habitación " + str(self.habitacion.numero) + " - "
                          + dar_formato(self.habitacion.precio) + " por día",
                          font=("Arial", 10, "bold"))
        titulo.pack(pady=(15, 5))

        formulario = tk.Frame(self)
        formulario.pack(padx=20, pady=5)
        nombres = ["Fecha de ingreso (dd/mm/aaaa):", "Nombre:", "Apellidos:", "Documento de identidad:"]
        self.campos = []
        for i in range(4):
            etiqueta = tk.Label(formulario, text=nombres[i], anchor="w")
            etiqueta.grid(row=i, column=0, sticky="w", pady=4)
            campo = tk.Entry(formulario, width=25)
            campo.grid(row=i, column=1, padx=8, pady=4)
            self.campos.append(campo)

        self.boton_registrar = tk.Button(self, text="Registrar", command=self.registrar)
        self.boton_registrar.pack(pady=(5, 15))

    def registrar(self):
        fecha = self.campos[0].get().strip()
        nombre = self.campos[1].get().strip()
        apellidos = self.campos[2].get().strip()
        documento = self.campos[3].get().strip()

        if fecha == "" or nombre == "" or apellidos == "" or documento == "":
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return
        try:
            fecha_ingreso = leer_fecha(fecha)
        except ValueError:
            messagebox.showerror("Error", "La fecha de ingreso no es válida. Use el formato dd/mm/aaaa.")
            return
        if not documento.isdigit():
            messagebox.showerror("Error", "El documento de identidad debe contener solo números.")
            return

        self.habitacion.ocupar(Huesped(nombre, apellidos, documento), fecha_ingreso)
        messagebox.showinfo("Mensaje", "El huésped fue registrado en la habitación "
                            + str(self.habitacion.numero) + ".")
        self.padre.actualizar()
        self.destroy()


class VentanaSolicitarSalida(tk.Toplevel):

    def __init__(self, padre, hotel):
        super().__init__(padre)
        self.title("Salida de huéspedes")
        self.resizable(False, False)
        self.padre = padre
        self.hotel = hotel
        self.inicio()

    def inicio(self):
        fila = tk.Frame(self)
        fila.pack(padx=20, pady=20)
        etiqueta = tk.Label(fila, text="Número de habitación a entregar:")
        etiqueta.pack(side="left", padx=5)
        self.campo_numero = tk.Entry(fila, width=6)
        self.campo_numero.pack(side="left", padx=5)
        self.boton_continuar = tk.Button(self, text="Continuar", command=self.continuar)
        self.boton_continuar.pack(pady=(0, 15))

    def continuar(self):
        numero = leer_numero_habitacion(self.campo_numero.get())
        if numero is None:
            messagebox.showerror("Error", "Debe ingresar un número de habitación entre 1 y 10.")
            return
        habitacion = self.hotel.buscar_habitacion(numero)
        if habitacion.disponible:
            messagebox.showerror("Error", "La habitación " + str(numero) + " no está ocupada.")
            return
        VentanaSalida(self.padre, self.hotel, habitacion)
        self.destroy()


class VentanaSalida(tk.Toplevel):

    def __init__(self, padre, hotel, habitacion):
        super().__init__(padre)
        self.title("Salida del huésped")
        self.resizable(False, False)
        self.hotel = hotel
        self.habitacion = habitacion
        self.fecha_salida = None
        self.inicio()

    def inicio(self):
        huesped = self.habitacion.huesped
        datos = tk.Frame(self)
        datos.pack(padx=20, pady=(15, 5), anchor="w")
        lineas = ["Habitación " + str(self.habitacion.numero),
                  "Huésped: " + huesped.nombre + " " + huesped.apellidos,
                  "Fecha de ingreso: " + self.habitacion.fecha_ingreso.strftime("%d/%m/%Y"),
                  "Precio por día: " + dar_formato(self.habitacion.precio)]
        for linea in lineas:
            etiqueta = tk.Label(datos, text=linea, anchor="w")
            etiqueta.pack(anchor="w")

        fila = tk.Frame(self)
        fila.pack(padx=20, pady=8)
        etiqueta = tk.Label(fila, text="Fecha de salida (dd/mm/aaaa):")
        etiqueta.pack(side="left", padx=5)
        self.campo_fecha = tk.Entry(fila, width=12)
        self.campo_fecha.pack(side="left", padx=5)
        self.boton_validar = tk.Button(fila, text="Validar fecha", command=self.validar_fecha)
        self.boton_validar.pack(side="left", padx=5)

        self.boton_calcular = tk.Button(self, text="Calcular total", command=self.calcular, state="disabled")
        self.boton_calcular.pack(pady=5)

        self.etiqueta_dias = tk.Label(self, text="Días de alojamiento = ")
        self.etiqueta_dias.pack()
        self.etiqueta_total = tk.Label(self, text="Total a pagar = ")
        self.etiqueta_total.pack()

        self.boton_registrar = tk.Button(self, text="Registrar salida", command=self.registrar_salida,
                                         state="disabled")
        self.boton_registrar.pack(pady=(10, 15))

    def validar_fecha(self):
        self.boton_calcular.config(state="disabled")
        self.boton_registrar.config(state="disabled")
        self.etiqueta_dias.config(text="Días de alojamiento = ")
        self.etiqueta_total.config(text="Total a pagar = ")
        try:
            fecha = leer_fecha(self.campo_fecha.get())
        except ValueError:
            messagebox.showerror("Error", "La fecha de salida no es válida. Use el formato dd/mm/aaaa.")
            return
        if fecha <= self.habitacion.fecha_ingreso:
            messagebox.showerror("Error", "La fecha de salida debe ser mayor a la fecha de ingreso.")
            return
        self.fecha_salida = fecha
        self.boton_calcular.config(state="normal")

    def calcular(self):
        dias = self.hotel.calcular_dias(self.habitacion, self.fecha_salida)
        total = self.hotel.calcular_total(self.habitacion, self.fecha_salida)
        self.etiqueta_dias.config(text="Días de alojamiento = " + str(dias))
        self.etiqueta_total.config(text="Total a pagar = " + dar_formato(total))
        self.boton_registrar.config(state="normal")

    def registrar_salida(self):
        self.habitacion.liberar()
        messagebox.showinfo("Mensaje", "La habitación " + str(self.habitacion.numero)
                            + " quedó disponible.")
        self.destroy()


ventana = VentanaPrincipal()
ventana.mainloop()
