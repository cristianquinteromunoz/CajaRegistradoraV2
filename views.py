import customtkinter as ctk
from tkinter import ttk, messagebox
import database
import hardware
import theme  # Asegúrate de tener tus colores definidos aquí

class POSFrame(ctk.CTkFrame):
    """
    Componente moderno del Punto de Venta.
    Diseñado para ser incrustado en el área central de la aplicación principal.
    """
    def __init__(self, master, cajero_actual="Admin", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        # Variables de estado de la venta
        self.cajero_actual = cajero_actual
        self.carrito = []
        self.total_venta = 0.0
        self.cambio_actual = 0.0

        self.crear_interfaz()

    def crear_interfaz(self):
        # ==========================================
        # 1. CABECERA: Buscador y Acciones Principales
        # ==========================================
        top_frame = ctk.CTkFrame(self, corner_radius=10, fg_color=theme.COLORS.get("bg_card", "#1E272E"))
        top_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(top_frame, text="🛒 Terminal POS", font=("Arial", 22, "bold"), text_color="#3498DB").pack(side="left", padx=20, pady=15)

        # Buscador protagonista
        self.ent_codigo = ctk.CTkEntry(top_frame, width=350, height=45, font=("Arial", 18), placeholder_text="Escanear o digitar código...")
        self.ent_codigo.pack(side="left", padx=20, pady=15)
        self.ent_codigo.bind("<Return>", lambda e: self.agregar_al_carrito())
        self.ent_codigo.focus() # El cursor siempre inicia aquí

        ctk.CTkButton(top_frame, text="➕ Libre", font=("Arial", 14, "bold"), width=90, height=45, fg_color="#E67E22", hover_color="#D35400", command=self.agregar_venta_libre).pack(side="left", padx=5)

        # Botones de manipulación del carrito (Alineados a la derecha)
        ctk.CTkButton(top_frame, text="🗑️ Quitar", font=("Arial", 14), width=80, height=40, fg_color="#E74C3C", hover_color="#C0392B", command=self.quitar_item).pack(side="right", padx=(5, 20))
        ctk.CTkButton(top_frame, text="✏️ Cantidad", font=("Arial", 14), width=80, height=40, fg_color="#F39C12", hover_color="#D68910", command=self.cambiar_cantidad).pack(side="right", padx=5)

        # ==========================================
        # 2. CUERPO: Tabla de Productos (Treeview)
        # ==========================================
        mid_frame = ctk.CTkFrame(self, fg_color="transparent")
        mid_frame.pack(fill="both", expand=True)

        # Estilos de la tabla
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"), background="#34495E", foreground="white")
        style.configure("Treeview", font=("Arial", 14), rowheight=35)

        self.tabla = ttk.Treeview(mid_frame, columns=("codigo", "nombre", "precio", "cantidad", "subtotal"), show="headings")
        self.tabla.heading("codigo", text="Código")
        self.tabla.heading("nombre", text="Descripción del Artículo")
        self.tabla.heading("precio", text="Precio Unit.")
        self.tabla.heading("cantidad", text="Cant.")
        self.tabla.heading("subtotal", text="Subtotal")

        self.tabla.column("codigo", width=120, anchor="center")
        self.tabla.column("nombre", width=400, anchor="w")
        self.tabla.column("precio", width=120, anchor="center")
        self.tabla.column("cantidad", width=80, anchor="center")
        self.tabla.column("subtotal", width=120, anchor="center")

        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(mid_frame, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tabla.pack(side="left", fill="both", expand=True)

        # ==========================================
        # 3. PIE DE PÁGINA: Cobro y Facturación
        # ==========================================
        bot_frame = ctk.CTkFrame(self, corner_radius=10, fg_color=theme.COLORS.get("bg_card", "#1E272E"))
        bot_frame.pack(fill="x", pady=(15, 0))

        # Panel de Totales
        self.lbl_total = ctk.CTkLabel(bot_frame, text="TOTAL: $ 0", font=("Arial", 40, "bold"), text_color="#2ECC71")
        self.lbl_total.pack(side="left", padx=30, pady=20)

        # Opciones de Pago
        caja_pago = ctk.CTkFrame(bot_frame, fg_color="transparent")
        caja_pago.pack(side="left", padx=40)

        ctk.CTkLabel(caja_pago, text="Método de Pago:", font=("Arial", 14)).pack(anchor="w")
        self.op_pago = ctk.CTkOptionMenu(caja_pago, values=["Efectivo", "Transferencia", "Nequi", "Tarjeta"], font=("Arial", 14), command=self.recalcular_cambio)
        self.op_pago.pack(fill="x", pady=(0, 10))

        caja_dinero = ctk.CTkFrame(caja_pago, fg_color="transparent")
        caja_dinero.pack(fill="x")

        self.ent_efectivo = ctk.CTkEntry(caja_dinero, width=150, height=40, font=("Arial", 18), placeholder_text="Recibido...")
        self.ent_efectivo.pack(side="left", padx=(0, 15))
        self.ent_efectivo.bind("<KeyRelease>", self.recalcular_cambio)

        self.lbl_cambio = ctk.CTkLabel(caja_dinero, text="Cambio: $ 0", font=("Arial", 18, "bold"), text_color="#F1C40F")
        self.lbl_cambio.pack(side="left")

        # Botón de Cobro Gigante
        self.btn_facturar = ctk.CTkButton(bot_frame, text="✅ COBRAR (F12)", font=("Arial", 20, "bold"), height=70, width=200, fg_color="#27AE60", hover_color="#2ECC71", command=self.procesar_venta)
        self.btn_facturar.pack(side="right", padx=30, pady=20)

    # ==========================================
    # LÓGICA DE NEGOCIO Y BASE DE DATOS
    # ==========================================
    def agregar_al_carrito(self):
        codigo = self.ent_codigo.get().strip()
        if not codigo: return

        # Conexión perfecta con tu nuevo database.py
        prod = database.buscar_producto_exacto(codigo)

        if prod:
            # Desempaquetamos según tu SELECT (11 elementos)
            cod, nom, p_venta, stk, p_compra, cat, es_frac, p_may, c_may, p_frac, f_cad = prod

            # Verificación de stock básico
            if stk <= 0:
                if not messagebox.askyesno("Stock en 0", f"El producto '{nom}' no tiene stock. ¿Vender de todos modos?"):
                    self.ent_codigo.delete(0, 'end')
                    return

            item = {
                'codigo': cod,
                'nombre': nom,
                'cantidad': 1.0,
                'precio_usado': p_venta,
                'subtotal': p_venta,
                'costo': p_compra,
                'categoria': cat
            }
            self.carrito.append(item)
            self.actualizar_tabla()
            self.ent_codigo.delete(0, 'end')
        else:
            messagebox.showerror("No encontrado", "El código escaneado no existe.")
            self.ent_codigo.delete(0, 'end')

    def agregar_venta_libre(self):
        """Permite vender artículos que no están en inventario."""
        precio = ctk.dialog.CTkInputDialog(text="Ingrese el valor a cobrar:", title="Venta Libre").get_input()
        try:
            val = float(precio)
            if val > 0:
                item = {
                    'codigo': 'TEMP',
                    'nombre': 'Venta Libre General',
                    'cantidad': 1.0,
                    'precio_usado': val,
                    'subtotal': val,
                    'costo': 0.0,
                    'categoria': 'General'
                }
                self.carrito.append(item)
                self.actualizar_tabla()
        except:
            pass

    def quitar_item(self):
        seleccion = self.tabla.focus()
        if not seleccion: return
        indice = self.tabla.index(seleccion)
        self.carrito.pop(indice)
        self.actualizar_tabla()

    def cambiar_cantidad(self):
        seleccion = self.tabla.focus()
        if not seleccion: return
        indice = self.tabla.index(seleccion)

        nueva_cant = ctk.dialog.CTkInputDialog(text="Nueva cantidad:", title="Editar").get_input()
        try:
            cant = float(nueva_cant)
            if cant > 0:
                self.carrito[indice]['cantidad'] = cant
                self.carrito[indice]['subtotal'] = cant * self.carrito[indice]['precio_usado']
                self.actualizar_tabla()
        except:
            pass

    def actualizar_tabla(self):
        # Limpiar tabla
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        self.total_venta = 0.0

        # Rellenar con carrito
        for item in self.carrito:
            cant_str = f"{item['cantidad']:g}"
            precio_str = f"$ {int(item['precio_usado']):,}".replace(",", ".")
            sub_str = f"$ {int(item['subtotal']):,}".replace(",", ".")

            self.tabla.insert("", "end", values=(item['codigo'], item['nombre'], precio_str, cant_str, sub_str))
            self.total_venta += item['subtotal']

        self.lbl_total.configure(text=f"TOTAL: $ {int(self.total_venta):,}".replace(",", "."))
        self.recalcular_cambio()

    def recalcular_cambio(self, event=None):
        metodo = self.op_pago.get()
        if metodo != "Efectivo":
            self.ent_efectivo.configure(state="disabled", fg_color="gray")
            self.lbl_cambio.configure(text="Cambio: $ 0")
            self.cambio_actual = 0.0
            return

        self.ent_efectivo.configure(state="normal", fg_color=["#F9F9FA", "#343638"])

        txt = self.ent_efectivo.get().replace(".", "").replace(",", "").replace("$", "").strip()
        try:
            recibido = float(txt) if txt else 0.0
            self.cambio_actual = recibido - self.total_venta
            if self.cambio_actual >= 0:
                self.lbl_cambio.configure(text=f"Cambio: $ {int(self.cambio_actual):,}".replace(",", "."), text_color="#2ECC71")
            else:
                self.lbl_cambio.configure(text="Falta dinero", text_color="#E74C3C")
        except:
            self.lbl_cambio.configure(text="Cambio: $ 0", text_color="#F1C40F")

    def procesar_venta(self):
        if not self.carrito: return

        metodo = self.op_pago.get()
        recibido = 0.0

        if metodo == "Efectivo":
            txt = self.ent_efectivo.get().replace(".", "").replace(",", "").replace("$", "").strip()
            recibido = float(txt) if txt else 0.0
            if recibido < self.total_venta:
                return messagebox.showerror("Error", "El efectivo recibido es insuficiente.")
        else:
            recibido = self.total_venta
            self.cambio_actual = 0.0

        if messagebox.askyesno("Confirmar", f"¿Cobrar $ {int(self.total_venta):,}?"):
            # 1. Guardar en Base de Datos (usando tu nueva función perfecta)
            exito, venta_id = database.registrar_venta(
                carrito=self.carrito,
                total=self.total_venta,
                cajero=self.cajero_actual,
                efectivo=recibido,
                cambio=self.cambio_actual,
                metodo_pago=metodo
            )

            if exito:
                # 2. Imprimir ticket y abrir cajón (Hardware)
                hardware.generar_ticket_impresion(venta_id, self.carrito, self.total_venta, recibido, self.cambio_actual, metodo, self.cajero_actual)

                if metodo == "Efectivo":
                    hardware.abrir_cajon()

                # 3. Limpiar terminal
                self.carrito.clear()
                self.ent_efectivo.delete(0, 'end')
                self.actualizar_tabla()
                self.ent_codigo.focus()
            else:
                messagebox.showerror("Error DB", f"No se pudo guardar la venta:\n{venta_id}")