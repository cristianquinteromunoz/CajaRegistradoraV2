# ==========================================
# MÓDULO DE TEMA - KURO SYSTEMS V2
# Estilo: Dark & Red (Oscuro y Rojo)
# ==========================================

# Paleta de Colores Global
COLORS = {
    # Fondos (Oscuros profundos)
    "bg_main": "#0D0D0D",  # Negro casi puro para el fondo principal
    "bg_card": "#1A1A1A",  # Gris muy oscuro para paneles y tarjetas

    # Acentos (Rojos)
    "primary": "#D32F2F",  # Rojo intenso (Botones principales)
    "primary_hover": "#B71C1C",  # Rojo más oscuro para cuando el mouse pasa por encima
    "secondary": "#2B2B2B",  # Gris carbón para botones secundarios
    "secondary_hover": "#3D3D3D",  # Gris más claro para hover

    # Textos
    "text_main": "#F5F5F5",  # Blanco humo para excelente lectura en fondos oscuros
    "text_muted": "#888888",  # Gris medio para textos secundarios o placeholders
    "text_highlight": "#E53935",  # Rojo brillante para resaltar precios o totales

    # Estados de Alerta y Tablas
    "success": "#27AE60",  # Verde esmeralda (Se mantiene verde para el botón de cobrar, por estándar UX)
    "success_hover": "#219150",  # Verde más oscuro
    "danger": "#C0392B",  # Rojo peligro para borrar o anular
    "danger_hover": "#922B21",  # Rojo peligro oscuro
    "warning": "#F39C12",  # Naranja/Amarillo para advertencias o botones como "Cambiar Cantidad"
    "warning_hover": "#D68910",  # Naranja oscuro
    "special": "#8E44AD",  # Morado para funciones extra (fracción, etc.)
    "special_hover": "#732D91",  # Morado oscuro

    # Colores específicos para la tabla (Treeview)
    "table_header": "#111111",  # Cabecera de la tabla casi negra
    "table_odd": "#1E1E1E",  # Fila impar (Gris oscuro)
    "table_even": "#141414",  # Fila par (Negro suave para contraste)
}

# Paleta Tipográfica Global
# Utilizamos "Segoe UI" (estándar moderno en Windows) o "Arial" como respaldo
FONTS = {
    "h1": ("Segoe UI", 28, "bold"),  # Títulos grandes (Punto de Venta)
    "h2": ("Segoe UI", 22, "bold"),  # Subtítulos (Módulos)
    "h3": ("Segoe UI", 18, "bold"),  # Entradas de texto importantes (Buscador, Efectivo)
    "body": ("Segoe UI", 14, "normal"),  # Textos normales (Tablas, botones pequeños)
    "body_bold": ("Segoe UI", 14, "bold")  # Textos destacados en botones
}