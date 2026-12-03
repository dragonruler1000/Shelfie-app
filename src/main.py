import flet as ft

from storage import initialize_database


# def main(page: ft.Page):
#     itemtype = ft.Dropdown(
#         width=220,
#         options=[
#             ft.DropdownOption(key="book", text="Book")
#         ]
#     )



#     # page.floating_action_button = ft.FloatingActionButton(
#     #     icon=ft.Icons.ADD, on_click=increment_click
#     # )
#     page.add(
#         ft.SafeArea(
#             expand=True,
#             content=ft.Container(
#                 content=itemtype,
#                 alignment=ft.Alignment.CENTER
#             )
#         )
#     )

itemtypes = {
    "1": ("Book")
}

def main():
    print("Modes:")
    print("1 - View items")
    print("2 - Add Items")
    mode = input("What do you want to do: ")
    if mode == 1:
        print("Working on getting item retival working")
    elif mode == 2:
        print("Advalible item types:")
        print("Book")
        type=input("What item type do you want to add")

initialize_database()
if __name__ == "__main__":
    # ft.run(main)
    main()