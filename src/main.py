import flet as ft

from storage import *

def main(page: ft.Page):
    page.title = "Shelfie"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 16

    page.theme = ft.Theme(color_scheme_seed=ft.Colors.GREEN,
                          surfaces=ft.ThemeSurfaces.TONAL)
    page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE,
                               surfaces=ft.ThemeSurfaces.TONAL)

    def snack(msg: str):
        page.show_dialog(ft.SnackBar(ft.Text(msg)))
        page.update()

    def show(title: str, *controls: ft.Control, back : bool = True):
        page.clean()
        header: list[ft.Control] = [ft.Text(title, size=42, weight=ft.FontWeight.BOLD)]
        if back:
            header.insert(0, ft.TextButton("< Back", on_click=lambda e: home()))
        page.add(ft.Row(header), ft.Divider(), *controls)
        page.update()

    def results_view(data):
        if data is None or data == [] or data == {}:
            return ft.Text("No results.")
        if not isinstance(data, (list, tuple)):
            data = [data]
        return ft.Column(
            [
                ft.Card(
                    ft.Container(ft.Text(str(item), selectable=True), padding=12)
                )
                for item in data
            ]
        )

    def run_safely(fn, out: ft.Column, *args, **kwargs):
        out.controls = [ft.ProgressRing()]
        page.update()
        try:
            out.controls = [results_view(fn(*args, **kwargs))]
        except Exception as ex:
            out.controls = [ft.Text(f"Error: {ex}", color=ft.Colors.ERROR)]
        page.update()

    def toggle_theme(e):
        page.theme_mode = (
            ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
        )
        page.update()

    def home(e=None):
        def big_button(label, target):
            return ft.FloatingActionButton(
                label, on_click=lambda e: target(), width=300, height=60
            )

        show(
            "Shelfie",
            ft.Column(
                [
                    big_button("View items", view_page),
                    big_button("Add item", add_page),
                    big_button("Search online", lookup_page),
                    ft.Switch(
                        label="Dark mode",
                        value=page.theme_mode == ft.ThemeMode.DARK,
                        on_change=toggle_theme
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=16
            ),
            back=False
        )

    def view_page():
        type_dd = ft.Dropdown(
            label="Item type",
            value="none",
            options=[
                ft.dropdown.Option(t)
                for t in ("none", "book", "movie", "game", "music")
            ]
        )
        id_field = ft.TextField(
            label="Item ID (optional)", keyboard_type=ft.KeyboardType.NUMBER
        )
        limit_field = ft.TextField(
            label="Max items", value="20", keyboard_type=ft.KeyboardType.NUMBER
        )
        out = ft.Column()

        def do_search(e):
            try:
                limit = int(limit_field.value or 20)
                item_id = int(id_field.value or 0)
            except ValueError:
                snack("ID and Limit must be numbers")
                return

            if item_id != 0:
                run_safely(get_items, out, item_id=item_id, limit=limit)
            elif type_dd.value == "none":
                run_safely(get_items, out=out, limit=limit)
            else:
                run_safely(get_items, out, item_type=type_dd.value, limit=limit)

        show(
            "View items",
            type_dd,
            id_field,
            limit_field,
            ft.FloatingActionButton("Search", on_click=do_search),
            out
        )

    def add_page():
        type_dd = ft.Dropdown(
            label="Item type",
            value="Book",
            options=[ft.dropdown.Option(t) for t in ("Book", "Movie", "Music", "Game")]
        )
        title = ft.TextField(label="Title")
        creator = ft.TextField(label="Author")
        extra = ft.TextField(label="ISBN (optional)")
        out = ft.Column

        labels = {
            "Book": ("Author", "ISBN (optional)"),
            "Movie": ("Director", "IMDb ID (optional)"),
            "Music": ("Performing artist", "ISRC (optional)"),
            "Game": ("Developer", "RAWG ID (optional)")
        }

        def on_type_change(e=None):
            selected = type_dd.value
            if selected in labels:
                creator.label, extra.label = labels[type_dd.value] # type: ignore
                page.update()

        type_dd.on_select = on_type_change

        def do_add(e):
            if not title.value or not creator.value:
                snack("Title and creator are required")
                return
            t, c, x = title.value.strip(), creator.value.strip(), (extra.value or "").strip()

            if type_dd.value == "Book":
                fn, kwargs = add_book, {"isbn": x}
            elif type_dd.value == "Movie":
                fn, kwargs = add_movie, {"imdbid": x}
            elif type_dd.value == "Game":
                fn, kwargs = add_game, {"rawg_id": x}
            else:
                fn, kwargs = add_music, {"isrc": x}

            kwargs = {k: v for k, v in kwargs.items() if v}
            try:
                new_id = fn(title=t, creator=c, **kwargs) # type: ignore
                out.controls = [ft.Text(f"Added! ID: {new_id}")]
                title.value = creator.value = extra.value = ""
            except Exception as ex:
                out.controls = [ft.Text(f"Error: {ex}", color=ft.Colors.ERROR)]
            page.update()

        show(
            "add item",
            type_dd,
            title,
            creator,
            extra,
            ft.FloatingActionButton("Add", on_click=do_add)
        )

    def lookup_page():
        type_dd = ft.Dropdown(
            label="Item type",
            value="Book",
            options=[ft.dropdown.Option(t) for t in ("Book", "Movie", "Music",)]
        )
        method = ft.SegmentedButton(
            selected=["title"],
            segments=[
                ft.Segment(value="title", label=ft.Text("Title")),
                ft.Segment(value="isbn", label=ft.Text("ISBN"))
            ]
        )
        query = ft.TextField(label="Search")
        out = ft.Column()

        def sync_ui(e=None):
            is_book = type_dd.value == "Book"
            method.visible = is_book
            query.label = "ISBN" if is_book and "isbn" in method.selected else "Title"
            page.update()

        type_dd.on_select = sync_ui
        method.on_change = sync_ui

        def do_lookup(e):
            q = (query.value or "").strip()
            if not q:
                snack("Enter something to search for")
                return
            if type_dd.value == "Book":
                if "isbn" in method.selected:
                    run_safely(search_by_isbn, out, q)
                else:
                    run_safely(search_by_book_title, out, q)
            elif type_dd.value == "Movie":
                out.controls = [ft.Text("Movie lookup is disabled until i find a good way to store apikeys")]
                # run_safely(search_movie, out, q)
            else:
                out.controls = [ft.Text("Music lookup is still a work in progress.")]
                page.update()

        show(
            "Search online",
            type_dd,
            method,
            query,
            ft.FloatingActionButton("Search", on_click=do_lookup),
            out
        )
    home()
    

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


def tuimain():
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
    ft.run(main)
    # tuimain()
