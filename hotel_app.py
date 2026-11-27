import os
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk
from typing import Optional, Union


# --- CLASE MODELO: Huesped ---
class Huesped:
    """Representa a un huesped con sus datos personales y fechas de estancia."""

    def __init__(
        self,
        nombre: str,
        apellidos: str,
        documento: str,
        fecha_ingreso: Union[date, str],
    ):
        self.nombre: str = nombre
        self.apellidos: str = apellidos
        self.documento: str = documento
        try:
            if isinstance(fecha_ingreso, date):
                self.fecha_ingreso: date = fecha_ingreso
            else:
                self.fecha_ingreso = datetime.strptime(
                    fecha_ingreso, "%Y-%m-%d"
                ).date()
        except ValueError:
            raise ValueError(
                "Formato de fecha de ingreso invalido (YYYY-MM-DD)."
            )
        self.fecha_salida: Optional[date] = None

    def calcular_dias(self) -> int:
        """Calcula la cantidad de dias de alojamiento."""
        fecha_fin = self.fecha_salida if self.fecha_salida else date.today()
        delta = fecha_fin - self.fecha_ingreso
        return delta.days if delta.days >= 0 else 0


# --- CLASE MODELO: Habitacion ---
class Habitacion:
    """Modela una habitacion del hotel con su numero, precio y estado."""

    PRECIO_BAJO: int = 120000
    PRECIO_ALTO: int = 160000

    def __init__(self, numero: int):
        self.numero: int = numero
        self.disponible: bool = True
        self.huesped_actual: Optional[Huesped] = None
        self.precio_dia: int = (
            self.PRECIO_BAJO if numero <= 5 else self.PRECIO_ALTO
        )

    def ocupar(self, huesped: Huesped) -> None:
        """Cambia el estado a no disponible y asigna el huesped."""
        self.disponible = False
        self.huesped_actual = huesped

    def liberar(self) -> None:
        """Cambia el estado a disponible y remueve el huesped."""
        self.disponible = True
        self.huesped_actual = None


# --- CLASE MODELO: Hotel ---
class Hotel:
    """Gestiona el conjunto de habitaciones del hotel."""

    TOTAL_HABITACIONES: int = 10

    def __init__(self):
        self.habitaciones: list[Habitacion] = [
            Habitacion(i + 1) for i in range(self.TOTAL_HABITACIONES)
        ]

    def obtener_habitacion(self, numero: int) -> Optional[Habitacion]:
        """Retorna el objeto Habitacion dado su numero (1-10)."""
        if 1 <= numero <= self.TOTAL_HABITACIONES:
            return self.habitaciones[numero - 1]
        return None

    def listar_estado_habitaciones(self) -> list[tuple[int, str, int]]:
        """Retorna una lista de tuplas con (numero, estado_texto, precio)."""
        estado_lista: list[tuple[int, str, int]] = []
        for hab in self.habitaciones:
            estado_texto = "Disponible" if hab.disponible else "No Disponible"
            estado_lista.append((hab.numero, estado_texto, hab.precio_dia))
        return estado_lista


# --- CLASE CONTROLADOR Y VISTA PRINCIPAL: VentanaPrincipal ---
class VentanaPrincipal:
    """Interfaz grafica principal del sistema de gestion hotelera."""

    def __init__(self, root: tk.Tk):
        self.root: tk.Tk = root
        self.root.title("Sistema de Gestion Hotelera")
        self.root.geometry("550x430")

        self.hotel: Hotel = Hotel()
        self.frame_principal: Optional[ttk.Frame] = None

        self._configurar_estilos()
        self._construir_menu()
        self._construir_interfaz_inicial()

    def _configurar_estilos(self) -> None:
        """Configura los estilos visuales globales."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"))
        style.configure("Header.TLabel", font=("Helvetica", 15, "bold"))

    def _construir_menu(self) -> None:
        """Crea la barra de menus y sus opciones."""
        barra_menus = tk.Menu(self.root)
        self.root.config(menu=barra_menus)

        menu_gestion = tk.Menu(barra_menus, tearoff=0)
        barra_menus.add_cascade(label="Gestion Hotel", menu=menu_gestion)

        menu_gestion.add_command(
            label="Consultar habitaciones",
            command=self.abrir_ventana_habitaciones,
        )
        menu_gestion.add_separator()
        menu_gestion.add_command(
            label="Salida de huespedes", command=self.abrir_ventana_salida
        )
        menu_gestion.add_separator()
        menu_gestion.add_command(label="Salir", command=self.root.quit)

    def _construir_interfaz_inicial(self) -> None:
        """Muestra la pantalla de bienvenida central."""
        self.frame_principal = ttk.Frame(self.root, padding=30)
        self.frame_principal.pack(fill="both", expand=True)

        ttk.Label(
            self.frame_principal,
            text="Bienvenido al Sistema de Gestion Hotelera",
            style="Header.TLabel",
        ).pack(pady=(50, 20))

        ttk.Label(
            self.frame_principal,
            text="Utilice el menu 'Gestion Hotel' para iniciar.",
            font=("Arial", 12),
        ).pack()

    def _limpiar_ventana(self) -> None:
        """Elimina el contenido actual de la ventana principal."""
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Menu):
                widget.destroy()

    def abrir_ventana_habitaciones(self) -> None:
        """Abre la ventana para consultar estado y realizar ingreso."""
        self._limpiar_ventana()
        VentanaHabitaciones(self.root, self)

    def abrir_ventana_salida(self) -> None:
        """Abre la ventana para gestionar la salida de huespedes."""
        self._limpiar_ventana()
        VentanaSalida(self.root, self)


# --- VISTA SECUNDARIA: VentanaHabitaciones ---
class VentanaHabitaciones:
    """Ventana para consultar estado de habitaciones y seleccionar una."""

    def __init__(self, master: tk.Tk, controlador_principal: VentanaPrincipal):
        self.master: tk.Tk = master
        self.controlador: VentanaPrincipal = controlador_principal

        self.frame = ttk.Frame(self.master, padding=20)
        self.frame.pack(fill="both", expand=True)

        ttk.Label(
            self.frame, text="Estado de Habitaciones", style="Header.TLabel"
        ).pack(pady=(0, 15))

        self.construir_tabla_estado()
        self.construir_formulario_ingreso()

    def construir_tabla_estado(self) -> None:
        """Crea un Treeview para mostrar las habitaciones y su estado."""
        frame_tabla = ttk.Frame(self.frame)
        frame_tabla.pack(fill="x", pady=(0, 15))

        columnas = ("numero", "estado", "precio")
        self.tabla = ttk.Treeview(
            frame_tabla, columns=columnas, show="headings", height=6
        )

        self.tabla.heading("numero", text="Habitacion")
        self.tabla.heading("estado", text="Estado Actual")
        self.tabla.heading("precio", text="Precio/Dia ($)")

        self.tabla.column("numero", width=100, anchor="center")
        self.tabla.column("estado", width=150, anchor="center")
        self.tabla.column("precio", width=150, anchor="e")

        self.tabla.pack(side="left", fill="x", expand=True)

        scrollbar = ttk.Scrollbar(
            frame_tabla, orient="vertical", command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.actualizar_tabla()

    def actualizar_tabla(self) -> None:
        """Llena la tabla con los datos actuales del modelo Hotel."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        datos = self.controlador.hotel.listar_estado_habitaciones()
        for num, estado, precio in datos:
            tag = ("disponible",) if estado == "Disponible" else ("ocupada",)
            self.tabla.insert(
                "", "end", values=(num, estado, f"{precio:,}"), tags=tag
            )

        self.tabla.tag_configure("disponible", background="#d4edda")
        self.tabla.tag_configure("ocupada", background="#f8d7da")

    def construir_formulario_ingreso(self) -> None:
        """Seccion para seleccionar habitacion e iniciar ingreso."""
        frame_form = ttk.LabelFrame(
            self.frame, text=" Iniciar Ocupacion ", padding=10
        )
        frame_form.pack(fill="x", padx=20, pady=10)

        ttk.Label(frame_form, text="Seleccione numero de habitacion:").pack(
            side="left", padx=5
        )

        self.spin_habitacion = ttk.Spinbox(
            frame_form,
            from_=1,
            to=10,
            width=5,
            state="readonly",
            font=("Arial", 12, "bold"),
        )
        self.spin_habitacion.set(1)
        self.spin_habitacion.pack(side="left", padx=5)

        ttk.Button(
            frame_form,
            text="Continuar con Ingreso",
            command=self.ir_a_ingreso_huesped,
        ).pack(side="left", padx=20)

    def ir_a_ingreso_huesped(self) -> None:
        """Verifica disponibilidad y abre la ventana de ingreso de huesped."""
        try:
            num_habitacion = int(self.spin_habitacion.get())
            habitacion = self.controlador.hotel.obtener_habitacion(
                num_habitacion
            )

            if habitacion is None:
                messagebox.showerror("Error", "Numero de habitacion invalido.")
                return

            if not habitacion.disponible:
                messagebox.showerror(
                    "Error",
                    f"La habitacion {num_habitacion} ya se encuentra Ocupada.",
                )
                return

            self.frame.destroy()
            VentanaIngreso(self.master, self.controlador, num_habitacion)

        except ValueError as e:
            messagebox.showerror("Error", f"Seleccion invalida: {e}")


# --- VISTA DE FLUJO: VentanaIngreso ---
class VentanaIngreso:
    """Ventana para ingresar los datos del huesped al ocupar la habitacion."""

    def __init__(
        self,
        master: tk.Tk,
        controlador_principal: VentanaPrincipal,
        numero_habitacion: int,
    ):
        self.master: tk.Tk = master
        self.controlador: VentanaPrincipal = controlador_principal
        self.num_habitacion: int = numero_habitacion

        self.frame = ttk.Frame(self.master, padding=20)
        self.frame.pack(fill="both", expand=True)

        ttk.Label(
            self.frame,
            text=f"Ingreso Huesped - Habitacion {self.num_habitacion}",
            style="Header.TLabel",
        ).pack(pady=(0, 15))

        self.construir_formulario_datos()

    def construir_formulario_datos(self) -> None:
        """Formulario para datos personales y fecha."""
        frame_datos = ttk.Frame(self.frame, padding=10)
        frame_datos.pack(fill="x", padx=40)

        self.entry_nombre = self.crear_campo_texto(frame_datos, "Nombre:", 0)
        self.entry_apellidos = self.crear_campo_texto(
            frame_datos, "Apellidos:", 1
        )
        self.entry_doc = self.crear_campo_texto(
            frame_datos, "Documento ID:", 2
        )

        self.entry_fecha = self.crear_campo_texto(
            frame_datos, "Fecha Ingreso (YYYY-MM-DD):", 3
        )
        self.entry_fecha.insert(0, date.today().strftime("%Y-%m-%d"))

        frame_botones = ttk.Frame(self.frame, padding=20)
        frame_botones.pack(fill="x")

        ttk.Button(frame_botones, text="Volver", command=self.volver).pack(
            side="left", padx=20
        )
        ttk.Button(
            frame_botones,
            text="Registrar Ingreso",
            command=self.registrar_ingreso,
        ).pack(side="right", padx=20)

    def crear_campo_texto(
        self, contenedor: ttk.Frame, etiqueta: str, fila: int
    ) -> ttk.Entry:
        """Ayudante para crear etiquetas y campos de texto uniformes."""
        ttk.Label(contenedor, text=etiqueta).grid(
            row=fila, column=0, padx=5, pady=5, sticky="w"
        )
        entry = ttk.Entry(contenedor, width=28)
        entry.grid(row=fila, column=1, padx=5, pady=5)
        return entry

    def volver(self) -> None:
        """Regresa a la vista de consulta de habitaciones."""
        self.frame.destroy()
        VentanaHabitaciones(self.master, self.controlador)

    def registrar_ingreso(self) -> None:
        """Valida datos, crea el Huesped y ocupa la habitacion en el Modelo."""
        nombre = self.entry_nombre.get().strip()
        apellidos = self.entry_apellidos.get().strip()
        doc = self.entry_doc.get().strip()
        fecha_str = self.entry_fecha.get().strip()

        if not nombre or not apellidos or not doc or not fecha_str:
            messagebox.showwarning(
                "Validacion", "Todos los campos son obligatorios."
            )
            return

        try:
            nuevo_huesped = Huesped(nombre, apellidos, doc, fecha_str)
            habitacion = self.controlador.hotel.obtener_habitacion(
                self.num_habitacion
            )

            if habitacion is None:
                messagebox.showerror("Error", "Habitacion no encontrada.")
                return

            habitacion.ocupar(nuevo_huesped)

            messagebox.showinfo(
                "Exito",
                f"Ingreso registrado correctamente en habitacion {self.num_habitacion}.",
            )
            self.frame.destroy()
            self.controlador._construir_interfaz_inicial()

        except ValueError as e:
            messagebox.showerror("Error de Datos", str(e))


# --- VISTA PRINCIPAL: VentanaSalida ---
class VentanaSalida:
    """Ventana para gestionar la salida de huespedes y liberar habitacion."""

    def __init__(self, master: tk.Tk, controlador_principal: VentanaPrincipal):
        self.master: tk.Tk = master
        self.controlador: VentanaPrincipal = controlador_principal
        self.huesped: Optional[Huesped] = None
        self.entry_fecha_salida: Optional[ttk.Entry] = None
        self.lbl_resultado: Optional[ttk.Label] = None
        self.btn_liberar: Optional[ttk.Button] = None

        self.frame = ttk.Frame(self.master, padding=20)
        self.frame.pack(fill="both", expand=True)

        ttk.Label(
            self.frame, text="Salida de Huespedes", style="Header.TLabel"
        ).pack(pady=(0, 15))

        self.construir_seccion_busqueda()
        self.frame_detalles = ttk.Frame(self.frame)
        self.frame_detalles.pack(fill="both", expand=True, pady=10)

    def construir_seccion_busqueda(self) -> None:
        """Formulario inicial para buscar la habitacion ocupada."""
        frame_busqueda = ttk.LabelFrame(
            self.frame, text=" Buscar Habitacion ", padding=10
        )
        frame_busqueda.pack(fill="x", padx=20)

        ttk.Label(
            frame_busqueda, text="Numero de habitacion a entregar:"
        ).pack(side="left", padx=5)

        self.entry_num_salida = ttk.Entry(
            frame_busqueda, width=5, font=("Arial", 12, "bold")
        )
        self.entry_num_salida.pack(side="left", padx=5)

        ttk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_habitacion_ocupada,
        ).pack(side="left", padx=20)

    def buscar_habitacion_ocupada(self) -> None:
        """Busca en el Modelo si la habitacion esta ocupada y muestra datos."""
        for widget in self.frame_detalles.winfo_children():
            widget.destroy()

        num_txt = self.entry_num_salida.get().strip()
        if not num_txt or not num_txt.isdigit():
            messagebox.showerror(
                "Error", "Ingrese un numero de habitacion valido."
            )
            return

        num_habitacion = int(num_txt)
        habitacion = self.controlador.hotel.obtener_habitacion(num_habitacion)

        if habitacion is None:
            messagebox.showerror(
                "Error", "Numero de habitacion fuera de rango (1-10)."
            )
            return

        if habitacion.disponible or habitacion.huesped_actual is None:
            messagebox.showwarning(
                "Estado",
                f"La habitacion {num_habitacion} actualmente se encuentra Disponible.",
            )
            return

        self.huesped = habitacion.huesped_actual
        self.mostrar_detalles_huesped(habitacion)

    def mostrar_detalles_huesped(self, habitacion: Habitacion) -> None:
        """Muestra los datos del huesped y campos para calcular la salida."""
        if self.huesped is None:
            return

        frame_info = ttk.LabelFrame(
            self.frame_detalles,
            text=f" Detalles Habitacion {habitacion.numero} ",
            padding=10,
        )
        frame_info.pack(fill="x", padx=40, pady=5)

        str_nombre = f"{self.huesped.nombre} {self.huesped.apellidos}"
        str_ingreso = self.huesped.fecha_ingreso.strftime("%Y-%m-%d")

        self.crear_detalle_texto(frame_info, "Huesped:", str_nombre, 0)
        self.crear_detalle_texto(
            frame_info, "Documento:", self.huesped.documento, 1
        )
        self.crear_detalle_texto(frame_info, "Fecha Ingreso:", str_ingreso, 2)
        self.crear_detalle_texto(
            frame_info, "Precio/Dia:", f"${habitacion.precio_dia:,}", 3
        )

        ttk.Label(
            frame_info,
            text="Fecha Salida (YYYY-MM-DD):",
            font=("Arial", 10, "bold"),
        ).grid(row=4, column=0, padx=5, pady=8, sticky="w")
        self.entry_fecha_salida = ttk.Entry(
            frame_info, width=20, font=("Arial", 10)
        )
        self.entry_fecha_salida.grid(row=4, column=1, padx=5, pady=8)
        self.entry_fecha_salida.insert(0, date.today().strftime("%Y-%m-%d"))

        frame_calculo = ttk.Frame(self.frame_detalles, padding=5)
        frame_calculo.pack(fill="x")

        self.lbl_resultado = ttk.Label(
            frame_calculo,
            text="Total dias: -- | Total a pagar: $0",
            font=("Arial", 11, "bold"),
        )
        self.lbl_resultado.pack(pady=8)

        btn_calcular = ttk.Button(
            frame_calculo,
            text="Calcular Total",
            command=lambda: self.calcular_pago(habitacion),
        )
        btn_calcular.pack(side="left", padx=30, expand=True)

        self.btn_liberar = ttk.Button(
            frame_calculo,
            text="Registrar Salida",
            command=lambda: self.registrar_salida(habitacion),
            state="disabled",
        )
        self.btn_liberar.pack(side="right", padx=30, expand=True)

    def crear_detalle_texto(
        self, contenedor: ttk.LabelFrame, etiqueta: str, valor: str, fila: int
    ) -> None:
        """Ayudante para mostrar etiquetas de solo lectura."""
        ttk.Label(contenedor, text=etiqueta, font=("Arial", 10, "bold")).grid(
            row=fila, column=0, padx=5, pady=2, sticky="w"
        )
        ttk.Label(contenedor, text=valor).grid(
            row=fila, column=1, padx=5, pady=2, sticky="w"
        )

    def calcular_pago(self, habitacion: Habitacion) -> None:
        """Valida la fecha de salida, calcula dias y monto a pagar."""
        if (
            self.huesped is None
            or self.entry_fecha_salida is None
            or self.lbl_resultado is None
            or self.btn_liberar is None
        ):
            return

        fecha_salida_str = self.entry_fecha_salida.get().strip()

        try:
            fecha_salida = datetime.strptime(
                fecha_salida_str, "%Y-%m-%d"
            ).date()

            if fecha_salida <= self.huesped.fecha_ingreso:
                messagebox.showerror(
                    "Error de Fecha",
                    "La fecha de salida debe ser mayor a la fecha de ingreso.",
                )
                self.btn_liberar.config(state="disabled")
                self.lbl_resultado.config(
                    text="Total dias: -- | Total a pagar: $0"
                )
                return

            huesped_temp = Huesped(
                self.huesped.nombre,
                self.huesped.apellidos,
                self.huesped.documento,
                self.huesped.fecha_ingreso,
            )
            huesped_temp.fecha_salida = fecha_salida

            dias = huesped_temp.calcular_dias()
            dias_a_cobrar = dias if dias > 0 else 1
            total_pagar = dias_a_cobrar * habitacion.precio_dia

            self.lbl_resultado.config(
                text=f"Total dias: {dias_a_cobrar} | Total a pagar: ${total_pagar:,}"
            )
            self.btn_liberar.config(state="normal")

        except ValueError:
            messagebox.showerror(
                "Error", "Formato de fecha de salida invalido (YYYY-MM-DD)."
            )
            self.btn_liberar.config(state="disabled")

    def registrar_salida(self, habitacion: Habitacion) -> None:
        """Finaliza la estancia, libera la habitacion y guarda en TXT."""
        if self.huesped is None:
            return

        if not messagebox.askyesno(
            "Confirmar",
            f"Registrar salida de {self.huesped.nombre} de habitacion {habitacion.numero}?\nEsta accion liberara la habitacion.",
        ):
            return

        self.generar_archivo_salida(habitacion)
        habitacion.liberar()
        self.huesped = None

        messagebox.showinfo(
            "Exito",
            f"La habitacion {habitacion.numero} ha sido liberada correctamente.",
        )

        self.frame.destroy()
        self.controlador._construir_interfaz_inicial()

    def generar_archivo_salida(self, habitacion: Habitacion) -> None:
        """Genera un archivo de texto con los datos de la factura."""
        if self.huesped is None or self.entry_fecha_salida is None:
            return

        fecha_salida_str = self.entry_fecha_salida.get().strip()
        huesped_temp = Huesped(
            self.huesped.nombre,
            self.huesped.apellidos,
            self.huesped.documento,
            self.huesped.fecha_ingreso,
        )
        huesped_temp.fecha_salida = datetime.strptime(
            fecha_salida_str, "%Y-%m-%d"
        ).date()

        dias = huesped_temp.calcular_dias()
        dias_a_cobrar = dias if dias > 0 else 1
        total_pagar = dias_a_cobrar * habitacion.precio_dia

        nombre_archivo = (
            f"Factura_Habitacion_{habitacion.numero}_{date.today()}.txt"
        )
        ruta_archivo = os.path.join(os.path.expanduser("~"), nombre_archivo)

        try:
            with open(ruta_archivo, "w", encoding="utf-8") as f:
                f.write("=" * 40 + "\n")
                f.write("   HOTEL - FACTURA DE SALIDA   \n")
                f.write("=" * 40 + "\n\n")
                f.write(f"Fecha de Facturacion: {date.today()}\n")
                f.write("-" * 40 + "\n")
                f.write("Datos del Huesped:\n")
                f.write(
                    f"  Nombre: {self.huesped.nombre} {self.huesped.apellidos}\n"
                )
                f.write(f"  Documento: {self.huesped.documento}\n")
                f.write("-" * 40 + "\n")
                f.write("Detalles de Alojamiento:\n")
                f.write(f"  Habitacion: {habitacion.numero}\n")
                f.write(f"  Fecha Ingreso: {self.huesped.fecha_ingreso}\n")
                f.write(f"  Fecha Salida: {fecha_salida_str}\n")
                f.write(f"  Total Dias: {dias_a_cobrar}\n")
                f.write(f"  Precio por Dia: ${habitacion.precio_dia:,}\n")
                f.write("=" * 40 + "\n")
                f.write(f"TOTAL A PAGAR: ${total_pagar:,}\n")
                f.write("=" * 40 + "\n")

        except Exception as e:
            messagebox.showwarning(
                "Advertencia",
                f"No se pudo generar el archivo de factura:\n{e}",
            )


# --- PUNTO DE ENTRADA PRINCIPAL ---
if __name__ == "__main__":
    root = tk.Tk()
    app = VentanaPrincipal(root)
    root.mainloop()