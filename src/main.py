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


def search():
    type = input(
        "What item type do you want to filter for (book, movie, game, music, none) [none]: "
        or "none"
    )
    id = int(input("Enter item id if there is a specific item you want [none]: ") or 0)
    limit = int(input("How many items do you want to search for [20]") or 20)
    if id != 0:
        items = get_items(item_id=id, limit=limit)
        print(items)
    if type == "none":
        items = get_items(limit=limit)
        print(items)
    if type == "book" or type == "movie" or type == "music" or type == "game":
        items = get_items(item_type=type, limit=limit)
        print(items)


def add():
    print("Advalible item types:")
    for key, (name) in itemtypes.items():
        print(f"{key}: {name}")
    type = int(input("What item type do you want to add: "))
    if type == 1:
        title = input("what is the title: ")
        author = input("Who is the author: ")
        bisbn = input("Do you want to include the isbn (y/n): ")
        if bisbn == "y" or bisbn == "Y":
            isbn = input("what is the ISBN of the book: ")
            id = add_book(title=title, creator=author, isbn=isbn)
        elif bisbn == "n" or "N":
            id = add_book(title, creator=author)
            print(id)
        else:
            print("invalid option")
    # elif info == "n" or info == "N":
    #     isbn = input("What is the ISBN of the book: ")
    #     json = search_by_isbn(isbn)
    #     print(json)
    else:
        print("invalid option")


def lookup():
    print("Posible look up types")
    for key, (name) in itemtypes.items():
        print(f"{key}: {name}")
    type = int(input("What item type do you want to lookup (1-4): "))
    if type == 1:
        method = input("Do you want to search by ISBN or title (I, T): ")
        if method == "I":
            isbn = input("What is the ISBN of the book: ")
            print(search_by_isbn(isbn))
        if method == "T":
            title = input("What is the title of the book: ")
            print(search_by_book_title(title))


def main():
    while True:
        print("Modes:")
        print("1 - View items")
        print("2 - Add Items")
        print("3 - Search for item online")
        print("4 - Quit")
        mode = int(input("What do you want to do: "))
        if mode == 1:
            search()
        elif mode == 2:
            add()
        elif mode == 3:
            lookup()
        elif mode == 4:
            break
        else:
            print("that is not a valid option")


initialize_database()
if __name__ == "__main__":
    # ft.run(main)
    main()
