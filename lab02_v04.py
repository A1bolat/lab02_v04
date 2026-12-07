"""
Лабораторная №2 — Вариант 04: Бронь мест.
Автор: Викторов Айболат Русланұлы (Т118).

Описание входа и выхода:
- Вход: total_seats (int — число мест в ряду, нумерация 1..total_seats) и commands
  (список кортежей команд: ("book", code, k), ("cancel", code), ("options",)).
- Выход: список результатов выполнения команд в исходном порядке (bool для
  "book"/"cancel", list[int] для "options").

Алгоритм:
- Между командами хранятся словарь активных броней `bookings: dict[str, int]`
  (код -> стартовое место k) и множество занятых мест `occupied: set[int]`.
- "book": проверяет уникальность кода, границы 1 <= k и k + 1 <= total_seats,
  а также отсутствие k и k + 1 в `occupied`; при успехе записывает бронь и добавляет
  оба места в `occupied`, возвращая True, иначе False.
- "cancel": удаляет код из `bookings` и освобождает места k и k + 1 из `occupied`,
  возвращая True; если кода нет — возвращает False.
- "options": перебирает k от 1 до total_seats - 1 по возрастанию и возвращает
  список тех k, для которых ни k, ни k + 1 не входят в `occupied`.

Сравнение двух способов хранения:
1) Словарь броней + множество занятых мест (`dict[str, int]` + `set[int]`):
   - Отмена по коду ("cancel"): за O(1) находит стартовое место k в `bookings`,
     удаляет запись и убирает два элемента из `occupied`.
   - Поиск доступных пар ("options"): проверяет `k not in occupied and (k + 1) not in occupied`
     за O(1) на каждый шаг (итого O(N) по числу мест).
2) Список булевых флагов занятости мест (`list[bool]`) + отдельный список пар/броней (`list[tuple[str, int]]`):
   - Отмена по коду ("cancel"): требует линейного поиска кода по списку броней O(M),
     после чего меняет два элемента списка флагов `seats[k - 1] = False` и `seats[k] = False`.
   - Поиск доступных пар ("options"): проверяет соседние элементы списка `not seats[k - 1] and not seats[k]`
     за O(N), но отмена по коду при большом числе броней медленнее и требует ручной
     синхронизации двух списков.
"""


def run_commands(total_seats: int, commands: list[tuple]) -> list:
    bookings: dict[str, int] = {}
    occupied: set[int] = set()
    outputs: list = []

    for cmd in commands:
        action = cmd[0]

        if action == "book":
            _, code, start_seat = cmd
            if (
                code in bookings
                or start_seat < 1
                or start_seat + 1 > total_seats
                or start_seat in occupied
                or (start_seat + 1) in occupied
            ):
                outputs.append(False)
                continue

            bookings[code] = start_seat
            occupied.add(start_seat)
            occupied.add(start_seat + 1)
            outputs.append(True)

        elif action == "cancel":
            _, code = cmd
            if code not in bookings:
                outputs.append(False)
                continue

            start_seat = bookings.pop(code)
            occupied.discard(start_seat)
            occupied.discard(start_seat + 1)
            outputs.append(True)

        elif action == "options":
            available = [
                k
                for k in range(1, total_seats)
                if k not in occupied and (k + 1) not in occupied
            ]
            outputs.append(available)

        else:
            raise ValueError(f"Неизвестная команда: {action}")

    return outputs


if __name__ == "__main__":
    # Проверка 01
    # Ожидаемые ответы: [True, [4], False, True, [1, 2, 3, 4]]
    expected_01 = [True, [4], False, True, [1, 2, 3, 4]]
    actual_01 = run_commands(
        5,
        [
            ("book", "A", 2),
            ("options",),
            ("book", "B", 3),
            ("cancel", "A"),
            ("options",),
        ],
    )
    print("Проверка 01 — ожидаемо:", expected_01)
    print("Проверка 01 — факт:    ", actual_01)

    # Проверка 02
    # Ожидаемые ответы: [False, True, False, []]
    expected_02 = [False, True, False, []]
    actual_02 = run_commands(
        3,
        [
            ("book", "A", 3),
            ("book", "A", 1),
            ("cancel", "X"),
            ("options",),
        ],
    )
    print("Проверка 02 — ожидаемо:", expected_02)
    print("Проверка 02 — факт:    ", actual_02)

    # Своя проверка: повторное использование кода "A" после его отмены
    # Ожидаемые ответы: [True, True, True, [1]]
    expected_03 = [True, True, True, [1]]
    actual_03 = run_commands(
        4,
        [
            ("book", "A", 1),
            ("cancel", "A"),
            ("book", "A", 3),
            ("options",),
        ],
    )
    print("Своя проверка — ожидаемо:", expected_03)
    print("Своя проверка — факт:    ", actual_03)
