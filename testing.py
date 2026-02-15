import flet as ft

def main(page: ft.Page):
    page.title = "Simple Counter App"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    
    # Counter variable
    counter = ft.Text("0", size=50)
    
    def increment(e):
        counter.value = str(int(counter.value) + 1)
        page.update()
    
    def decrement(e):
        counter.value = str(int(counter.value) - 1)
        page.update()
    
    def reset(e):
        counter.value = "0"
        page.update()
    
    # Create buttons
    increment_btn = ft.ElevatedButton("+", on_click=increment, width=100, height=60)
    decrement_btn = ft.ElevatedButton("-", on_click=decrement, width=100, height=60)
    reset_btn = ft.ElevatedButton("Reset", on_click=reset, width=220, height=60, bgcolor="red", color="white")
    
    # Add controls to page
    page.add(
        ft.Column([
            ft.Text("Simple Counter", size=30, weight=ft.FontWeight.BOLD),
            ft.Row([
                counter
            ], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([
                decrement_btn,
                increment_btn
            ], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([
                reset_btn
            ], alignment=ft.MainAxisAlignment.CENTER)
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

ft.app(target=main)