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

itemtypes = {"1": ("Book"), "2": ("Movie"), "3": ("Music")}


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
    elif type == "none":
        items = get_items(limit=limit)
        print(items)
    elif type == "book" or type == "movie" or type == "music" or type == "game":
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
            print(id)
        elif bisbn == "n" or bisbn == "N":
            id = add_book(title, creator=author)
            print(id)
        else:
            print("invalid option")
    elif type == 2:
        title = input("Title of the movie: ")
        director = input("Who directed the movie: ")
        idq = input("Do you want to to include the IMDb ID (y/N): ") or "N"
        if idq == "y" or idq == "Y":
            mid = input("What is the IMDb ID: ")
            print(add_movie(title=title, creator=director, imdbid=mid))
        elif idq == "n" or idq == "N":
            print(add_movie(title=title, creator=director))
        else:
            print("invalid option")
    elif type == 3:
        title = input ("Song Title: ")
        artist = input ("Performing artist: ")
        isrcq = input("Do you want to include the ISRC (y/N): ") or "N"
        if isrcq == "y" or isrcq == "Y":
            isrc = input("ISRC of the song: ")
            print(add_music(title=title, creator=artist, isrc=isrcq))
        elif isrcq == "n" or isrcq == "N":
            print(add_music(title=title, creator=artist))
        else:
            print("invalid option")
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
    elif type == 2:
        title = input("What is the title of the movie: ")
        movie = search_movie(title)
        print(movie)
    elif type == 3:
        print("this is still a work in progress")
        # title = input("What is the title of the song: ")
        # result = search_music(title)
        # for song in result["song-list"]:
        #     print("{id}: {name}".format(id=song["id"], name=song["name"]))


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
