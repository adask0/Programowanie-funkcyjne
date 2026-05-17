class Book:
    """Klasa reprezentująca książkę w bibliotece."""

    def __init__(self, title, author, total_copies):
        self._title = title
        self._author = author
        self._total_copies = total_copies
        self._available_copies = total_copies

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def total(self):
        return self._total_copies

    @property
    def available(self):
        return self._available_copies

    def borrow(self):
        if self._available_copies > 0:
            self._available_copies -= 1
            return True
        return False

    def give_back(self):
        if self._available_copies < self._total_copies:
            self._available_copies += 1
            return True
        return False

    def __str__(self):
        return f"{self._title} - {self._author} (dostępne: {self._available_copies}/{self._total_copies})"


class User:
    """Klasa bazowa użytkownika."""

    def __init__(self, login, password, role):
        self._login = login
        self.__password = password
        self._role = role

    @property
    def login(self):
        return self._login

    @property
    def role(self):
        return self._role

    def check_password(self, password):
        return self.__password == password


class Reader(User):
    """Czytelnik - dziedziczy po User."""

    def __init__(self, login, password):
        super().__init__(login, password, "czytelnik")
        self._borrowed = []
        self._extension_requests = []
        self._reservations = []

    @property
    def borrowed(self):
        return self._borrowed

    @property
    def extension_requests(self):
        return self._extension_requests

    @property
    def reservations(self):
        return self._reservations

    def add_borrowed(self, book):
        self._borrowed.append(book)

    def remove_borrowed(self, book):
        if book in self._borrowed:
            self._borrowed.remove(book)

    def request_extension(self, book):
        if book in self._borrowed and book not in self._extension_requests:
            self._extension_requests.append(book)
            return True
        return False

    def remove_extension_request(self, book):
        if book in self._extension_requests:
            self._extension_requests.remove(book)

    def add_reservation(self, book):
        if book not in self._reservations:
            self._reservations.append(book)
            return True
        return False

    def remove_reservation(self, book):
        if book in self._reservations:
            self._reservations.remove(book)


class Librarian(User):
    """Bibliotekarz - dziedziczy po User."""

    def __init__(self, login, password):
        super().__init__(login, password, "bibliotekarz")


class Library:
    """Biblioteka - przechowuje książki, użytkowników i obsługuje logikę biznesową."""

    def __init__(self):
        self._books = []
        self._users = []
        self._loans = []
        self._extension_queue = []
        self._reservations = []

    def add_book(self, book):
        self._books.append(book)

    def add_user(self, user):
        self._users.append(user)

    @property
    def books(self):
        return self._books

    def get_readers(self):
        return [u for u in self._users if isinstance(u, Reader)]

    def login(self, login, password):
        for u in self._users:
            if u.login == login and u.check_password(password):
                return u
        return None

    def search(self, query):
        q = query.lower()
        result = []
        for b in self._books:
            if q in b.title.lower() or q in b.author.lower():
                result.append(b)
        return result

    def borrow_book(self, reader, book):
        if book.borrow():
            reader.add_borrowed(book)
            self._loans.append((reader, book))
            return True
        return False

    def return_book(self, reader, book):
        if book in reader.borrowed:
            book.give_back()
            reader.remove_borrowed(book)
            self._loans.remove((reader, book))
            reader.remove_extension_request(book)
            self._extension_queue = [
                (r, b) for (r, b) in self._extension_queue
                if not (r is reader and b is book)
            ]
            return True
        return False

    def all_loans(self):
        return self._loans

    def add_extension_request(self, reader, book):
        if reader.request_extension(book):
            self._extension_queue.append((reader, book))
            return True
        return False

    def get_extension_requests(self):
        return self._extension_queue

    def handle_extension(self, index, accept):
        if 0 <= index < len(self._extension_queue):
            reader, book = self._extension_queue.pop(index)
            reader.remove_extension_request(book)
            return reader, book, accept
        return None

    def reserve_book(self, reader, book):
        if book.available > 0:
            return False
        if (reader, book) in self._reservations:
            return False
        if reader.add_reservation(book):
            self._reservations.append((reader, book))
            return True
        return False

    def cancel_reservation(self, reader, book):
        if (reader, book) in self._reservations:
            self._reservations.remove((reader, book))
            reader.remove_reservation(book)
            return True
        return False

    def reservation_count_for(self, book):
        return len([r for (r, b) in self._reservations if b is book])

def make_phrase_filter(phrase):
    """Funkcja wyższego rzędu - ZWRACA lambdę filtrującą książki po frazie
    w tytule lub autorze."""
    p = phrase.lower()
    return lambda b: p in b.title.lower() or p in b.author.lower()


def only_available(book):
    """Zwykły predykat - czy książka jest dostępna."""
    return book.available > 0


def show_books_where(books, predicate, header=""):
    """Funkcja wyższego rzędu - PRZYJMUJE predykat (funkcję) i wyświetla
    książki które go spełniają."""
    if header:
        print(header)
    matching = [b for b in books if predicate(b)]
    if not matching:
        print("Brak pasujących książek.")
        return matching
    for b in matching:
        print(b)
    return matching


def sort_books(books, key_name):
    """Sortuje katalog wg wybranego klucza - sorted + lambda jako key."""
    keys = {
        "tytul": lambda b: b.title.lower(),
        "autor": lambda b: b.author.lower(),
        "dostepne": lambda b: b.available,
    }
    reverse = (key_name == "dostepne")
    return sorted(books, key=keys[key_name], reverse=reverse)


def show_statistics(library):
    """Statystyki bibliotekarza - styl funkcyjny (max, sorted, comprehension)."""
    books = library.books
    readers = library.get_readers()
    loans = library.all_loans()

    if books:
        most_popular = max(books, key=lambda b: b.total - b.available)
        borrowed_count = most_popular.total - most_popular.available
        if borrowed_count > 0:
            print(f"Najpopularniejsza książka: {most_popular.title} "
                  f"(aktualnie wypożyczona {borrowed_count} razy)")
        else:
            print("Żadna książka nie jest aktualnie wypożyczona.")
    else:
        print("Brak książek w bibliotece.")

    print(f"Aktywne wypożyczenia ogółem: {len(loans)}")

    ranking = sorted(
        [(r.login, len(r.borrowed)) for r in readers],
        key=lambda pair: pair[1],
        reverse=True
    )
    print("Ranking czytelników wg liczby wypożyczeń:")
    for login, n in ranking:
        print(f"  {login}: {n}")

def reader_menu(library, reader):
    while True:
        print(f"\n=== Menu czytelnika ({reader.login}) ===")
        print("1. Lista wszystkich książek")
        print("2. Filtruj katalog (po frazie / tylko dostępne)")
        print("3. Sortuj katalog")
        print("4. Wypożycz książkę")
        print("5. Zwróć książkę")
        print("6. Moje wypożyczone książki")
        print("7. Poproś o przedłużenie")
        print("8. Zarezerwuj niedostępną książkę")
        print("9. Moje rezerwacje")
        print("0. Wyloguj")
        choice = input("Wybór: ").strip()

        if choice == "1":
            for b in library.books:
                print(b)

        elif choice == "2":
            print("a) Filtruj po frazie")
            print("b) Tylko aktualnie dostępne")
            sub = input("Wybór: ").strip().lower()
            if sub == "a":
                phrase = input("Fraza (tytuł lub autor): ")
                predicate = make_phrase_filter(phrase)
                show_books_where(library.books, predicate, "Wyniki:")
            elif sub == "b":
                show_books_where(library.books, only_available, "Dostępne książki:")

        elif choice == "3":
            print("a) Po tytule")
            print("b) Po autorze")
            print("c) Po liczbie dostępnych sztuk (malejąco)")
            sub = input("Wybór: ").strip().lower()
            mapping = {"a": "tytul", "b": "autor", "c": "dostepne"}
            if sub in mapping:
                sorted_list = sort_books(library.books, mapping[sub])
                for b in sorted_list:
                    print(b)

        elif choice == "4":
            q = input("Podaj tytuł książki do wypożyczenia: ")
            results = library.search(q)
            if not results:
                print("Nie znaleziono książki.")
                continue
            book = results[0]
            if library.borrow_book(reader, book):
                print(f"Wypożyczono: {book.title}")
            else:
                print("Brak dostępnych egzemplarzy. Możesz zarezerwować (opcja 8).")

        elif choice == "5":
            if not reader.borrowed:
                print("Nie masz żadnej wypożyczonej książki.")
                continue
            for i, b in enumerate(reader.borrowed):
                print(f"{i+1}. {b}")
            try:
                idx = int(input("Numer książki do zwrotu: ")) - 1
            except ValueError:
                print("Nieprawidłowy numer.")
                continue
            if 0 <= idx < len(reader.borrowed):
                book = reader.borrowed[idx]
                library.return_book(reader, book)
                print(f"Zwrócono: {book.title}")

        elif choice == "6":
            if not reader.borrowed:
                print("Brak wypożyczonych książek.")
            for b in reader.borrowed:
                print(b)

        elif choice == "7":
            if not reader.borrowed:
                print("Nie masz żadnej wypożyczonej książki.")
                continue
            for i, b in enumerate(reader.borrowed):
                mark = "  (już wysłano prośbę)" if b in reader.extension_requests else ""
                print(f"{i+1}. {b}{mark}")
            try:
                idx = int(input("Numer książki do przedłużenia: ")) - 1
            except ValueError:
                print("Nieprawidłowy numer.")
                continue
            if 0 <= idx < len(reader.borrowed):
                book = reader.borrowed[idx]
                if library.add_extension_request(reader, book):
                    print(f"Wysłano prośbę o przedłużenie: {book.title}")
                else:
                    print("Prośba o tę książkę została już wysłana wcześniej.")

        elif choice == "8":
            unavailable = list(filter(lambda b: b.available == 0, library.books))
            if not unavailable:
                print("Wszystkie książki są aktualnie dostępne - rezerwacja niepotrzebna.")
                continue
            print("Niedostępne książki (możesz zarezerwować):")
            for i, b in enumerate(unavailable):
                print(f"{i+1}. {b}")
            try:
                idx = int(input("Numer książki do rezerwacji: ")) - 1
            except ValueError:
                print("Nieprawidłowy numer.")
                continue
            if 0 <= idx < len(unavailable):
                book = unavailable[idx]
                if library.reserve_book(reader, book):
                    print(f"Zarezerwowano: {book.title}")
                else:
                    print("Nie udało się zarezerwować (może już masz tę rezerwację).")

        elif choice == "9":
            if not reader.reservations:
                print("Brak rezerwacji.")
            for b in reader.reservations:
                print(b)

        elif choice == "0":
            print("Wylogowano.")
            break
        else:
            print("Nie ma takiej opcji.")


def librarian_menu(library, librarian):
    while True:
        print(f"\n=== Menu bibliotekarza ({librarian.login}) ===")
        print("1. Lista wszystkich książek")
        print("2. Filtruj katalog (po frazie / tylko dostępne)")
        print("3. Sortuj katalog")
        print("4. Lista wszystkich wypożyczeń")
        print("5. Obsłuż prośby o przedłużenie")
        print("6. Statystyki")
        print("0. Wyloguj")
        choice = input("Wybór: ").strip()

        if choice == "1":
            for b in library.books:
                print(b)

        elif choice == "2":
            print("a) Filtruj po frazie")
            print("b) Tylko aktualnie dostępne")
            sub = input("Wybór: ").strip().lower()
            if sub == "a":
                phrase = input("Fraza: ")
                predicate = make_phrase_filter(phrase)
                show_books_where(library.books, predicate, "Wyniki:")
            elif sub == "b":
                show_books_where(library.books, only_available, "Dostępne książki:")

        elif choice == "3":
            print("a) Po tytule")
            print("b) Po autorze")
            print("c) Po liczbie dostępnych sztuk (malejąco)")
            sub = input("Wybór: ").strip().lower()
            mapping = {"a": "tytul", "b": "autor", "c": "dostepne"}
            if sub in mapping:
                sorted_list = sort_books(library.books, mapping[sub])
                for b in sorted_list:
                    print(b)

        elif choice == "4":
            loans = library.all_loans()
            if not loans:
                print("Brak aktualnych wypożyczeń.")
            else:
                print("Aktualne wypożyczenia:")
                for reader, book in loans:
                    print(f"  - {book.title} (autor: {book.author})  ->  {reader.login}")

        elif choice == "5":
            requests = library.get_extension_requests()
            if not requests:
                print("Brak próśb o przedłużenie.")
                continue
            print("Prośby o przedłużenie:")
            for i, (r, b) in enumerate(requests):
                count = library.reservation_count_for(b)
                info = f"  [UWAGA: {count} rezerwacja(e) na tę książkę]" if count > 0 else ""
                print(f"{i+1}. {r.login}  ->  {b.title}{info}")
            try:
                idx = int(input("Numer prośby do obsługi: ")) - 1
            except ValueError:
                print("Nieprawidłowy numer.")
                continue
            if 0 <= idx < len(requests):
                decision = input("Akceptuj (a) / Odrzuć (o): ").strip().lower()
                accept = (decision == "a")
                result = library.handle_extension(idx, accept)
                if result:
                    r, b, accepted = result
                    if accepted:
                        print(f"Zaakceptowano przedłużenie: {r.login} - {b.title}")
                    else:
                        print(f"Odrzucono prośbę: {r.login} - {b.title}")

        elif choice == "6":
            show_statistics(library)

        elif choice == "0":
            print("Wylogowano.")
            break
        else:
            print("Nie ma takiej opcji.")

def main():
    library = Library()

    library.add_book(Book("Pan Tadeusz", "Adam Mickiewicz", 3))
    library.add_book(Book("Lalka", "Bolesław Prus", 2))
    library.add_book(Book("Wiedźmin - Ostatnie życzenie", "Andrzej Sapkowski", 4))
    library.add_book(Book("Solaris", "Stanisław Lem", 2))
    library.add_book(Book("Chłopi", "Władysław Reymont", 1))

    library.add_user(Reader("adam", "1234"))
    library.add_user(Reader("ania", "haslo"))
    library.add_user(Reader("piotr", "qwerty"))
    library.add_user(Librarian("admin", "admin"))

    print("=== System bibliotek ===")

    while True:
        print("\n1. Logowanie")
        print("0. Wyjście")
        choice = input("Wybór: ").strip()

        if choice == "1":
            login = input("Login: ")
            password = input("Hasło: ")
            user = library.login(login, password)
            if user is None:
                print("Błędny login lub hasło.")
                continue
            print(f"Zalogowano jako: {user.login} (rola: {user.role})")
            if isinstance(user, Librarian):
                librarian_menu(library, user)
            elif isinstance(user, Reader):
                reader_menu(library, user)

        elif choice == "0":
            print("Do widzenia!")
            break
        else:
            print("Nie ma takiej opcji.")


if __name__ == "__main__":
    main()
