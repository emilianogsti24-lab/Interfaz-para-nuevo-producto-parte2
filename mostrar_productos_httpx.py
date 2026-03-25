import flet as ft
from typing import Any, List

from app.views.nuevo_editar import formulario_nuevo_editar_producto
from app.services.transacciones_api_productos import (
    list_products, get_product, create_product, update_product, delete_product
)
from app.components.popup import show_popup, show_popup_auto_close, show_snackbar
from app.styles.estilos import Colors, Textos_estilos, Card


def productos_view(page: ft.Page) -> ft.Control:
    """Vista principal de productos con tabla"""
    
    rows_data: list[dict[str, Any]] = []
    total_items = 0
    total_text = ft.Text("Total de productos: (cargando...)", style=Textos_estilos.H4)
    
    # Encabezados
    columnas = [
        ft.DataColumn(label=ft.Text("Nombre", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Cantidad", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Ingreso", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Min", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Max", style=Textos_estilos.H4)),
    ]

    tabla = ft.DataTable(
        columns=columnas,
        rows=[],
        width=900,
        heading_row_height=60,
        heading_row_color=Colors.BG,
        data_row_max_height=60,
        data_row_min_height=48
    )

    # ############## Nuevo producto ##############
    # Esta función se ejecuta al hacer click en "Nuevo producto"
    # lo que hace en primer lugar es abrir la ventana para captura de datos

    def inicio_nuevo_producto(_e):
        # Se crea la función para transferir al formulario de nuevo producto
        async def crear_nuevo_producto(data: dict):
            # Esta función se lleva a la ventana para capturar
            try:
                # Se conecta a transacciones_api_productos.py para crear en la BD un nuevo producto
                await create_product(data)
                show_snackbar(page, "Producto creado exitosamente.")
                await actualizar_data()
            except Exception as ex:
                show_snackbar(page, f"Error: {str(ex)}")

        # Se llama a la función para abrir la ventana y poder capturar los datos,
        # regresa 3 funciones(dlg,open_ y close), se ejecuta open_()
        dlg, open_, close = formulario_nuevo_editar_producto(page, on_submit=crear_nuevo_producto, initial=None)
        open_()  # Abre la ventana

    # ############## FIN nuevo producto ##############
    
    btn_nuevo = ft.ElevatedButton("Nuevo producto", icon=ft.icons.ADD, on_click=inicio_nuevo_producto)

    contenido = ft.Column(
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text("Gestión de Inventario", style=Textos_estilos.H1),
            btn_nuevo,
            total_text,
            ft.Divider(),
            ft.Container(content=tabla, expand=True),
        ],
        expand=True,
    )

    async def actualizar_data():
        nonlocal rows_data, total_items
        try:
            data = await list_products()
            # Si la API devuelve lista directa
            if isinstance(data, list):
                rows_data = data
                total_items = len(data)
            else:
                total_items = int(data.get("total", 0) or 0)
                rows_data = data.get("items", []) or []
            total_text.value = f"Total de productos: {total_items} registros"
            actualizar_filas()
        except Exception as ex:
            show_snackbar(page, f"Error: {ex}")

    def actualizar_filas():
        filas = []
        for p in rows_data:
            filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(p.get("name", "")).strip(), style=Textos_estilos.text)),
                        ft.DataCell(ft.Text(str(p.get("quantity", "")).strip(), style=Textos_estilos.text)),
                        ft.DataCell(ft.Text(str(p.get("ingreso_date", "")) if p.get("ingreso_date") is not None else "", style=Textos_estilos.text)),
                        ft.DataCell(ft.Text(str(p.get("min_stock", "")).strip(), style=Textos_estilos.text)),
                        ft.DataCell(ft.Text(str(p.get("max_stock", "")).strip(), style=Textos_estilos.text)),
                    ]
                )
            )
        tabla.rows = filas
        page.update()

    page.run_task(actualizar_data)

    # Muestra la tabla y texto dentro de una tarjeta con estilo
    tarjeta = ft.Container(content=contenido, **Card.tarjeta)

    # Centrar la tarjeta en pantalla
    final = ft.Container(expand=True, alignment=ft.Alignment(0, -1), content=tarjeta)
    return final
