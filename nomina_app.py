import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from tkinter.simpledialog import Dialog
import os

# --- CLASE MODELO: Empleado ---
class Empleado:
    """Representa a un empleado con sus datos y cálculo de salario."""
    
    CARGOS = ["Directivo", "Estratégico", "Operativo"]

    def __init__(self, nombre, apellidos, cargo, genero, salario_dia, 
                 dias_trabajados, otros_ingresos, salud, pension):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        # Validar y convertir a float por seguridad
        try:
            self.salario_dia = float(salario_dia)
            self.dias_trabajados = int(dias_trabajados)
            self.otros_ingresos = float(otros_ingresos)
            self.salud = float(salud)
            self.pension = float(pension)
        except ValueError:
            raise ValueError("Los campos numéricos deben contener números válidos.")

    def calcular_salario_mensual(self):
        """Calcula el sueldo mensual según la fórmula dada."""
        salario_base = self.dias_trabajados * self.salario_dia
        total_devengado = salario_base + self.otros_ingresos
        total_deducido = self.salud + self.pension
        return total_devengado - total_deducido

    def obtener_datos_resumen(self):
        """Retorna una tupla con los datos para la tabla."""
        return (self.nombre, self.apellidos, f"{self.calcular_salario_mensual():,.2f}")

    def __str__(self):
        """Retorna una cadena formateada para el archivo de texto."""
        return (
            f"Empleado: {self.nombre} {self.apellidos}\n"
            f"  Cargo: {self.cargo} | Género: {self.genero}\n"
            f"  Salario Día: ${self.salario_dia:,.2f} | Días: {self.dias_trabajados}\n"
            f"  Otros Ingresos: ${self.otros_ingresos:,.2f}\n"
            f"  Salud: ${self.salud:,.2f} | Pensión: ${self.pension:,.2f}\n"
            f"  SUELDO MENSUAL NETO: ${self.calcular_salario_mensual():,.2f}\n"
            "-" * 40
        )


# --- CLASE CONTROLADOR Y VISTA PRINCIPAL: InterfazNomina ---
class InterfazNomina:
    """Interfaz gráfica principal para la gestión de nómina."""

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Cálculo de Nómina - UNAL")
        self.root.geometry("600x450")
        
        # Lista para almacenar los objetos Empleado (Controlador de datos)
        self.empleados = []

        self._configurar_estilos()
        self._construir_menu()
        self._construir_interfaz_inicial()

    def _configurar_estilos(self):
        """Configura los estilos visuales (tema clam)."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))

    def _construir_menu(self):
        """Crea la barra de menús y sus comandos."""
        barra_menus = tk.Menu(self.root)
        self.root.config(menu=barra_menus)

        menu_archivo = tk.Menu(barra_menus, tearoff=0)
        barra_menus.add_cascade(label="Archivo", menu=menu_archivo)
        menu_archivo.add_command(label="Agregar empleado...", command=self.abrir_dialogo_agregar)
        menu_archivo.add_command(label="Calcular nómina", command=self.abrir_dialogo_nomina)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Guardar archivo...", command=self.guardar_nomina_txt)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.root.quit)

    def _construir_interfaz_inicial(self):
        """Muestra una pantalla de bienvenida."""
        self.frame_principal = ttk.Frame(self.root, padding=20)
        self.frame_principal.pack(fill="both", expand=True)
        
        ttk.Label(
            self.frame_principal, 
            text="Bienvenido al Sistema de Nómina UNAL", 
            font=('Helvetica', 16, 'bold')
        ).pack(pady=(50, 10))
        
        ttk.Label(
            self.frame_principal, 
            text="Utilice el menú 'Archivo' para comenzar.", 
            font=('Arial', 12)
        ).pack()

    def _limpiar_ventana(self):
        """Elimina el contenido actual de la ventana principal."""
        if self.frame_principal.winfo_exists():
            self.frame_principal.destroy()

    # --- FUNCIONALIDAD: Agregar Empleado ---
    def abrir_dialogo_agregar(self):
        """Abre un diálogo modal para ingresar los datos del empleado."""
        dialogo = DialogoAgregarEmpleado(self.root, self)
        self.root.wait_window(dialogo)

    def agregar_empleado_a_lista(self, datos_empleado):
        """Recibe los datos del diálogo, crea el objeto y lo añade a la lista."""
        try:
            nuevo_empleado = Empleado(*datos_empleado)
            self.empleados.append(nuevo_empleado)
            messagebox.showinfo("Éxito", "Empleado agregado correctamente.")
        except ValueError as e:
            messagebox.showerror("Error de Validación", str(e))

    # --- FUNCIONALIDAD: Calcular Nómina ---
    def abrir_dialogo_nomina(self):
        """
        Genera una ventana con formato tabla que muestra los empleados, 
        su sueldo calculado y el total de la nómina.
        """
        self._limpiar_ventana()
        
        frame_nomina = ttk.LabelFrame(self.root, text=" Resumen de Nómina ", padding=15)
        frame_nomina.pack(fill="both", expand=True, padx=20, pady=20)

        # Creacion de la Tabla (Treeview)
        columnas = ("nombre", "apellidos", "sueldo")
        self.tabla = ttk.Treeview(frame_nomina, columns=columnas, show="headings", height=10)
        
        # Definicion de encabezados y columnas
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("apellidos", text="Apellidos")
        self.tabla.heading("sueldo", text="Sueldo Mensual ($)")
        
        self.tabla.column("nombre", width=150)
        self.tabla.column("apellidos", width=150)
        self.tabla.column("sueldo", width=100, anchor="e") # Alineado a la derecha

        # Barra de desplazamiento para la tabla
        scrollbar = ttk.Scrollbar(frame_nomina, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Llenar la tabla con los datos
        total_nomina = 0.0
        for emp in self.empleados:
            self.tabla.insert("", "end", values=emp.obtener_datos_resumen())
            total_nomina += emp.calcular_salario_mensual()

        # Seccion inferior: Total de nomina
        frame_total = ttk.Frame(frame_nomina, padding=(10, 10, 0, 0))
        frame_total.pack(fill="x", pady=(10, 0))
        
        ttk.Label(
            frame_total, 
            text=f"TOTAL NÓMINA EMPRESA: ${total_nomina:,.2f}", 
            font=('Arial', 12, 'bold')
        ).pack(anchor="e")

    # --- FUNCIONALIDAD: Guardar Archivo ---
    def guardar_nomina_txt(self):
        """Solicita una carpeta y genera el archivo Nómina.txt."""
        if not self.empleados:
            messagebox.showwarning("Sin datos", "No hay empleados para generar la nómina.")
            return

        # Cuadro de diálogo para seleccionar ubicación
        archivo_destino = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="Nómina.txt",
            title="Guardar archivo de nómina",
            filetypes=(("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")),
            initialdir=os.path.expanduser("~") # Inicia en la carpeta del usuario
        )

        if not archivo_destino:
            return # Usuario canceló

        try:
            with open(archivo_destino, "w", encoding="utf-8") as f:
                f.write("=" * 40 + "\n")
                f.write("   REPORTE GENERAL DE NÓMINA   \n")
                f.write("=" * 40 + "\n\n")
                
                total_empresa = 0.0
                for emp in self.empleados:
                    f.write(str(emp) + "\n")
                    total_empresa += emp.calcular_salario_mensual()
                
                f.write("\n" + "=" * 40 + "\n")
                f.write(f"TOTAL GLOBAL A PAGAR: ${total_empresa:,.2f}\n")
                f.write("=" * 40 + "\n")

            messagebox.showinfo("Éxito", f"Nómina guardada correctamente en:\n{archivo_destino}")
            
        except Exception as e:
            messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo:\n{e}")


# --- CLASE DIÁLOGO SECUNDARIO: DialogoAgregarEmpleado ---
class DialogoAgregarEmpleado(Dialog):
    """Diálogo modal para el formulario de ingreso de empleado."""

    def __init__(self, parent, controlador_principal):
        self.controlador = controlador_principal
        super().__init__(parent, title="Agregar Nuevo Empleado")

    def body(self, master):
        """Construye el cuerpo del diálogo modal."""
        self.geometry("380x400")
        
        # --- Campos de Texto ---
        # Nombre
        ttk.Label(master, text="Nombre:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.entry_nombre = ttk.Entry(master)
        self.entry_nombre.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        
        # Apellidos
        ttk.Label(master, text="Apellidos:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.entry_apellidos = ttk.Entry(master)
        self.entry_apellidos.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        # --- Selección de Cargo (Equivalente a JList) ---
        ttk.Label(master, text="Cargo:").grid(row=2, column=0, padx=10, pady=5, sticky="nw")
        
        frame_lista = ttk.Frame(master)
        frame_lista.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        scrollbar_cargo = ttk.Scrollbar(frame_lista, orient="vertical")
        self.listbox_cargo = tk.Listbox(frame_lista, height=3, selectmode="single", yscrollcommand=scrollbar_cargo.set, font=("Arial", 9))
        scrollbar_cargo.config(command=self.listbox_cargo.yview)
        
        scrollbar_cargo.pack(side="right", fill="y")
        self.listbox_cargo.pack(side="left", fill="both", expand=True)
        
        for cargo in Empleado.CARGOS:
            self.listbox_cargo.insert(tk.END, cargo)
        self.listbox_cargo.selection_set(0) # Seleccionar el primero por defecto

        # --- Selección de Género (Equivalente a JCheckBox) ---
        ttk.Label(master, text="Género:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        
        frame_genero = ttk.Frame(master)
        frame_genero.grid(row=3, column=1, padx=10, pady=5, sticky="ew")
        
        self.var_genero = tk.StringVar(value="Femenino")
        self.chk_masculino = ttk.Radiobutton(frame_genero, text="Masculino", variable=self.var_genero, value="Masculino")
        self.chk_femenino = ttk.Radiobutton(frame_genero, text="Femenino", variable=self.var_genero, value="Femenino")
        self.chk_masculino.pack(side="left", padx=(0, 10))
        self.chk_femenino.pack(side="left")

        # --- Campos Numéricos (Equivalente a JSpinner o JTextField validado) ---
        # Para simplificar y evitar validaciones complejas de JSpinner en tkinter,
        # usamos Entry y validaremos al crear el objeto Empleado.
        
        # Salario por día
        ttk.Label(master, text="Salario por día ($):").grid(row=4, column=0, padx=10, pady=5, sticky="w")
        self.entry_salario_dia = ttk.Entry(master)
        self.entry_salario_dia.grid(row=4, column=1, padx=10, pady=5, sticky="ew")

        # Días trabajados (0-31)
        ttk.Label(master, text="Días trabajados (1-31):").grid(row=5, column=0, padx=10, pady=5, sticky="w")
        # Usamos un Spinbox estándar de tkinter para restringir el rango
        self.spin_dias = ttk.Spinbox(master, from_=1, to=31, state="readonly")
        self.spin_dias.set(1)
        self.spin_dias.grid(row=5, column=1, padx=10, pady=5, sticky="ew")
        
        # Otros ingresos
        ttk.Label(master, text="Otros ingresos ($):").grid(row=6, column=0, padx=10, pady=5, sticky="w")
        self.entry_otros_ingresos = ttk.Entry(master)
        self.entry_otros_ingresos.grid(row=6, column=1, padx=10, pady=5, sticky="ew")
        
        # Salud
        ttk.Label(master, text="Pagos salud ($):").grid(row=7, column=0, padx=10, pady=5, sticky="w")
        self.entry_salud = ttk.Entry(master)
        self.entry_salud.grid(row=7, column=1, padx=10, pady=5, sticky="ew")
        
        # Aporte pensiones
        ttk.Label(master, text="Aporte pensiones ($):").grid(row=8, column=0, padx=10, pady=(5, 10), sticky="w")
        self.entry_pension = ttk.Entry(master)
        self.entry_pension.grid(row=8, column=1, padx=10, pady=(5, 10), sticky="ew")
        
        # Configurar expansion automatica de columnas
        master.columnconfigure(1, weight=1)

    def buttonbox(self):
        """Reemplaza los botones estándar del diálogo por defecto."""
        box = ttk.Frame(self)
        box.pack(side="bottom", fill="x", pady=10)
        
        ttk.Button(box, text="Cancelar", command=self.cancel).pack(side="right", padx=10)
        ttk.Button(box, text="Aceptar", command=self.ok, default="active").pack(side="right")

        self.bind("<Return>", lambda event: self.ok())
        self.bind("<Escape>", lambda event: self.cancel())

    def apply(self):
        """Se ejecuta al presionar Aceptar. Recoge los datos y llama al controlador."""
        try:
            # Obtener los datos del formulario
            cargo_seleccionado = ""
            if self.listbox_cargo.curselection():
                idx = self.listbox_cargo.curselection()[0]
                cargo_seleccionado = self.listbox_cargo.get(idx)
            else:
                raise ValueError("Debe seleccionar un cargo.")

            datos = (
                self.entry_nombre.get().strip(),
                self.entry_apellidos.get().strip(),
                cargo_seleccionado,
                self.var_genero.get(),
                self.entry_salario_dia.get().strip(),
                self.spin_dias.get(),
                self.entry_otros_ingresos.get().strip(),
                self.entry_salud.get().strip(),
                self.entry_pension.get().strip()
            )
            
            # Enviar datos al controlador principal
            self.controlador.agregar_empleado_a_lista(datos)
            
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            # Reabrir el diálogo para corregir (opcional en este diseño simple)
            self.controlador.abrir_dialogo_agregar()


# --- PUNTO DE ENTRADA PRINCIPAL ---
def main():
    root = tk.Tk()
    app = InterfazNomina(root)
    root.mainloop()

if __name__ == "__main__":
    main()