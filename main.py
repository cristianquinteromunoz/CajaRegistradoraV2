import customtkinter as ctk
from tkinter import messagebox
import database
import views
import hardware
import theme

# Configuración inicial de CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class KuroSystemsApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. INICIALIZACIÓN DE DATOS
        database.inicializar_bd()  # Asegura que la BD esté lista al arrancar
        # 2. CONFIGURACIÓN DE VENTANA
        self.title("Kuro Systems - Punto de Venta Profesional")
        self.geometry("1280x720")
        self.minsize(1100, 650)
        self.iconbitmap(None)  # Aquí puedes poner la ruta a tu .ico si tienes uno

        # Variables de sesión
        self.usuario_actual = None
        self.rol_actual = None

        # 3. CONTENEDOR PRINCIPAL
        # Usamos un contenedor para intercambiar entre Login y Dashboard
        self.contenedor = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor.pack(fill="both", expand=True)

        # Iniciar con la pantalla de Login
        self.mostrar_login()

    # ==========================================
    # GESTIÓN DE ACCESO (LOGIN)
    # ==========================================
    def mostrar_login(self):
        """Limpia la pantalla y carga la interfaz de acceso."""
        for widget in self.contenedor.winfo_children():
            widget.destroy()

        # Marco centrado para el login
        login_frame = ctk.CTkFrame(self.contenedor, width=400, height=500, corner_radius=15)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(login_frame, text="KURO SYSTEMS", font=("Arial Black", 28), text_color="#3498DB").pack(
            pady=(40, 10))
        ctk.CTkLabel(login_frame, text="Inicie sesión para continuar", font=("Arial", 14), text_color="gray").pack(
            pady=(0, 30))

        self.ent_user = ctk.CTkEntry(login_frame, width=300, height=45, placeholder_text="Usuario")
        self.ent_user.pack(pady=10)

        self.ent_pass = ctk.CTkEntry(login_frame, width=300, height=45, placeholder_text="Contraseña", show="*")
        self.ent_pass.pack(pady=10)
        self.ent_pass.bind("<Return>", lambda e: self.intentar_login())

        btn_entrar = ctk.CTkButton(login_frame, text="INGRESAR", width=300, height=50,
                                   font=("Arial", 16, "bold"), command=self.intentar_login)
        btn_entrar.pack(pady=(30, 40))

    def intentar_login(self):
        user = self.ent_user.get()
        pasw = self.ent_pass.get()

        exito, resultado = database.verificar_login(user, pasw)

        if exito:
            self.usuario_actual = user
            self.rol_actual = resultado  # Aquí recibimos el 'Administrador' o 'Cajero'
            self.mostrar_dashboard()
        else:
            messagebox.showerror("Acceso Denegado", resultado)

    # ==========================================
    # DASHBOARD PRINCIPAL (MODERNO)
    # ==========================================
    def mostrar_dashboard(self):
        """Construye la interfaz con Sidebar y área de trabajo central."""
        for widget in self.contenedor.winfo_children():
            widget.destroy()

        # --- BARRA LATERAL (Sidebar) ---
        self.sidebar = ctk.CTkFrame(self.contenedor, width=220, corner_radius=0, fg_color="#1A1A1A")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="KURO\nPOS", font=("Arial Black", 24), text_color="#3498DB").pack(pady=(30, 40))

        # Botones de Navegación (Grupos)
        self.crear_boton_sidebar("🛒 Ventas (F1)", "POS", self.cargar_modulo_pos)
        self.crear_boton_sidebar("📦 Inventario (F2)", "INV", self.popup_inventario)
        self.crear_boton_sidebar("📊 Reportes (F3)", "FIN", self.popup_finanzas)
        self.crear_boton_sidebar("⚙️ Ajustes (F4)", "SET", self.popup_ajustes)

        # Estado del usuario
        info_user = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        info_user.pack(side="bottom", fill="x", pady=20)
        ctk.CTkLabel(info_user, text=f"👤 {self.usuario_actual.upper()}", font=("Arial", 12, "bold")).pack()
        ctk.CTkLabel(info_user, text=f"Rol: {self.rol_actual}", font=("Arial", 10), text_color="gray").pack()

        btn_salir = ctk.CTkButton(info_user, text="Cerrar Sesión", fg_color="transparent",
                                  text_color="#E74C3C", hover_color="#2C1A1A", command=self.mostrar_login)
        btn_salir.pack(pady=(10, 0))

        # --- ÁREA CENTRAL ---
        self.area_trabajo = ctk.CTkFrame(self.contenedor, fg_color="transparent")
        self.area_trabajo.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Atajos de Teclado
        self.bind("<F1>", lambda e: self.cargar_modulo_pos())
        self.bind("<F2>", lambda e: self.popup_inventario())
        self.bind("<F3>", lambda e: self.popup_finanzas())
        self.bind("<F4>", lambda e: self.popup_ajustes())
        self.bind("<Escape>", lambda e: self.confirmar_salida())

        # Cargar POS por defecto
        self.cargar_modulo_pos()

    def crear_boton_sidebar(self, texto, tag, comando):
        btn = ctk.CTkButton(self.sidebar, text=texto, height=45, fg_color="transparent",
                            border_width=1, border_color="#333333", anchor="w",
                            font=("Arial", 14), command=comando)
        btn.pack(pady=8, padx=15, fill="x")

    # ==========================================
    # CARGA DE MÓDULOS Y POPUPS
    # ==========================================
    def cargar_modulo_pos(self):
        """Invoca el POSFrame desde views.py y lo coloca en el centro."""
        for widget in self.area_trabajo.winfo_children():
            widget.destroy()

        # Conexión directa con views.py
        self.pos_view = views.POSFrame(self.area_trabajo, cajero_actual=self.usuario_actual)
        self.pos_view.pack(fill="both", expand=True)

    def popup_inventario(self):
        pop = ctk.CTkToplevel(self)
        pop.title("Gestión de Inventario")
        pop.geometry("450x400")
        pop.grab_set()  # Bloquea la ventana de atrás

        ctk.CTkLabel(pop, text="📦 Módulo de Inventario", font=("Arial", 20, "bold")).pack(pady=20)

        # Aquí llamarías a las funciones de views o database para editar/crear
        ctk.CTkButton(pop, text="Ver/Editar Productos", height=45, width=300).pack(pady=10)
        ctk.CTkButton(pop, text="Registrar Entrada de Stock", height=45, width=300).pack(pady=10)
        ctk.CTkButton(pop, text="Alertas de Stock Bajo", height=45, width=300, fg_color="#E67E22").pack(pady=10)

    def popup_finanzas(self):
        pop = ctk.CTkToplevel(self)
        pop.title("Reportes Financieros")
        pop.geometry("450x400")
        pop.grab_set()

        ctk.CTkLabel(pop, text="📊 Reportes y Cierre", font=("Arial", 20, "bold")).pack(pady=20)

        ctk.CTkButton(pop, text="Ver Ventas del Día", height=45, width=300).pack(pady=10)
        ctk.CTkButton(pop, text="Registrar Gasto Extra", height=45, width=300, fg_color="#E74C3C").pack(pady=10)
        ctk.CTkButton(pop, text="Generar Cierre de Caja", height=45, width=300, fg_color="#27AE60").pack(pady=10)

    def popup_ajustes(self):
        if self.rol_actual != "admin":
            return messagebox.showwarning("Acceso Restringido", "Solo administradores pueden entrar aquí.")

        pop = ctk.CTkToplevel(self)
        pop.title("Ajustes del Sistema")
        pop.geometry("500x500")
        pop.grab_set()

        config = database.obtener_configuracion()

        ctk.CTkLabel(pop, text="⚙️ Configuración de Tienda", font=("Arial", 20, "bold")).pack(pady=20)

        # Campos de edición para el ticket
        ent_nom = self.crear_campo_ajuste(pop, "Nombre Empresa:", config.get("empresa", ""))
        ent_nit = self.crear_campo_ajuste(pop, "NIT:", config.get("nit", ""))
        ent_dir = self.crear_campo_ajuste(pop, "Dirección:", config.get("direccion", ""))
        ent_tel = self.crear_campo_ajuste(pop, "Teléfono:", config.get("telefono", ""))
        ent_msg = self.crear_campo_ajuste(pop, "Mensaje Ticket:", config.get("mensaje", ""))

        def guardar():
            exito, msg = database.actualizar_configuracion(
                ent_nom.get(), ent_nit.get(), ent_dir.get(), ent_tel.get(), ent_msg.get()
            )
            if exito:
                messagebox.showinfo("Éxito", msg)
                pop.destroy()
            else:
                messagebox.showerror("Error", msg)

        ctk.CTkButton(pop, text="GUARDAR CAMBIOS", height=50, width=300, command=guardar).pack(pady=30)

    def crear_campo_ajuste(self, master, label_text, valor_actual):
        frame = ctk.CTkFrame(master, fg_color="transparent")
        frame.pack(fill="x", padx=40, pady=5)
        ctk.CTkLabel(frame, text=label_text).pack(anchor="w")
        ent = ctk.CTkEntry(frame)
        ent.insert(0, valor_actual)
        ent.pack(fill="x")
        return ent

    def confirmar_salida(self):
        if messagebox.askyesno("Salir", "¿Deseas cerrar el sistema Kuro Systems?"):
            self.destroy()


if __name__ == "__main__":
    app = KuroSystemsApp()
    app.mainloop()