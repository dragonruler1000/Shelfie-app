import flet as ft

from storage import *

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

itemtypes = {"1": ("Book")}


def main():
    while True:
        print("Modes:")
        print("1 - View items")
        print("2 - Add Items")
        print("3 - Quit")
        mode = int(input("What do you want to do: "))
        if mode == 1:
            type = input("What item type do you want to filter for (book, move, game, music) [book]: " or "book")
            id = int(input("Enter item id if there is a specific item you want [none]: ") or 0)
            limit = int(input("How many items do you want to search for [20]") or 20)
            if id >= 0:
                items = get_items(item_type=type, item_id=id, limit=limit)
            else:
                items = get_items(item_type=type, limit=limit)
            print(items)
        elif mode == 2:
            print("Advalible item types:")
            for key, (name) in itemtypes.items():
                print(f"{key}: {name}")
            type = int(input("What item type do you want to add: "))
            if type == 1:
                info = str(input("Do you know the info for the book you want to add (y/n): "))
                if info == "y" or info == "Y":
                    title = input("what is the title of the book: ")
                    id = add_book(title)
                    print(id)
                elif info == "n" or info == "N":
                    isbn = input("What is the ISBN of the book: ")
                    json = search_by_isbn(isbn)
                    print(json)
                else:
                    print("invalid option")
        elif mode == 3:
            break
        else:
            print("that is not a valid option")


initialize_database()
if __name__ == "__main__":
    # ft.run(main)
    main()
