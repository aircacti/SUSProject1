import os
import sys
import math

# ------------------------------
#
# Konfiguracja
# Jeśli wypełnisz tutaj, to nie musisz wskazywać potem w argumentach
#
# ------------------------------

class Config:
    # Pokazuj co się dzieje po kolei
    learning_mode = False

    # Wskaż na stałe plik z danymi
    path = r"./data/gory.txt"

    # Wskaż na stałe znak separatora
    separator = ","


# ------------------------------
#
# Logika
#
# ------------------------------

# Stała - wcięcie w drzewie
TREE_INDENT = 10

# Wyświetlanie w trybie learning
def dprint(arg):
    if Config.learning_mode:
        print("\033[93m" + "learning:    " + arg + "\033[0m")

# Obsługa błędów
def error(message):
    print("\033[91m" + f"BŁĄD: {message}" + "\033[0m")
    sys.exit(1)

# Ładuje plik z danymi. Zwraca tabelkę w postaci listy:
# [Numer wiersza] [lista elementów z wiersza podzielona wg. separatora]
#
# slonecznie,pelny,dobra,sukces
# slonecznie,pelny,slaba,sukces
# ->
# [0] ['slonecznie', 'pelny', 'dobra', 'sukces']
# [1] ['slonecznie', 'pelny', 'slaba', 'sukces']
def load_table(path):
    tab = []

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip() # usuwanie śmieci \n \r...

            if line == "": continue # skipuj puste linie

            row = line.split(Config.separator) # dzieli wiersz na elementy, robi listę
            tab.append(row)

    if len(tab) == 0: error("Brak danych w pliku!")

    return tab

# Zwraca liczbę obiektów w tabeli, inaczej length tabelki, |T|
#
# [ ['slonecznie', 'pelny', 'dobra', 'sukces'], ['deszcz', 'pelny', 'slaba', 'porazka'] ]
# ->
# 2
def num_of_objects(tab):
    return len(tab)

# Zwraca liczbę kolumn w tabeli
def num_of_columns(tab):
    return num_of_objects(tab[0])

# Zwraca liczbę unikalnych wartości w konkretnej kolumnie
#
# [ ['slonecznie', 'pelny', 'dobra', 'sukces'], ['deszcz', 'pelny', 'slaba', 'porazka'], ['mglisto', 'brak', 'dobra', 'sukces'] ]
# column: 0
# ->
# 3 bo słoniecznie, deszcz, mglisto
def num_of_values(tab, column):
    return len(set(row[column] for row in tab))

# Zwraca słownik wartości i liczby ich wystąpień w wybranej kolumnie
#
# ['sukces', 'porażka', 'sukces', 'sukces']
# ->
# {'sukces': 3, 'porażka': 1}
def count_occurrences(tab, column):
    occurrences = {}

    for row in tab:
        value = row[column]
        occurrences[value] = occurrences.get(value, 0) + 1

    return occurrences

# Zwraca numer kolumny decyzyjnej
#
# [ ['slonecznie', 'pelny', 'dobra', 'sukces'] ]
# ->
# 3
def decision_column_index(tab):
    return len(tab[0]) - 1

# Info(T) - entropia liczona z kolumny decyzyjnej danych wierszy
#
# np. (5x down, 5x up)
# ->
# 1.0
def info_of_set(tab):
    return entropy_from_counts(count_occurrences(tab, decision_column_index(tab)))

# Entropia ze słownika liczników: I(P) = -( p1*log2(p1) + ... + pn*log2(pn) )
# 0 = wszystko jedna klasa, max = równy rozkład
# - 2 klasy: maksimum 1.0
# - 3 klasy: maksimum ok. 1.585
# - 4 klasy: maksimum 2.0
#
# {'sukces': 5, 'porazka': 5}
# ->
# 1.0
def entropy_from_counts(counts):
    total = 0
    for count in counts.values():
        total += count

    if total == 0: return 0.0

    entropy = 0.0
    for count in counts.values():
        if count > 0: # log2(0) nie istnieje
            p = count / total
            entropy -= p * math.log2(p) # minus, bo log2 ułamka jest ujemny

    return entropy

# Numery kolumn warunkowych, czyli wszystkich poza decyzyjną
#
# [ ['slonecznie', 'pelny', 'dobra', 'sukces'] ]
# ->
# [0, 1, 2]
def condition_columns_indexes(tab):
    return list(range(len(tab[0]) - 1))

# Dzieli wiersze na grupy wg wartości wybranej kolumny. Zwraca słownik {wartość: lista wierszy}
#
# [ ['slonecznie', 'pelny', ...], ['deszcz', 'pelny', ...], ['slonecznie', 'brak', ...] ]
# column: 0
# ->
# {'slonecznie': [wiersz 0, wiersz 2], 'deszcz': [wiersz 1]}
def split_by_column(tab, column):
    groups = {}

    for row in tab:
        value = row[column]

        # Utwórz grupę jeśli jeszcze nie istnieje
        if value not in groups:
            groups[value] = []

        # Dodaj aktualny wiersz do odpowiedniej grupy
        groups[value].append(row)

    return groups

# Info(X,T): ile bałaganu zostaje jeśli podzielimy dane wg. atrybutu x
# Średnia ważona entropii grup, waga to udział grupy w całości
#
# gory.txt, column: 1 (sprzet)
# grupy: brak 3 wiersze (entropia 0,0), pelny 6 (0,918296), podstawowy 6 (1,0)
# ->
# 0.2*0.0 + 0.4*0.918296 + 0.4*1.0 = 0.7673183336217959
def info_of_attribute(tab, column):
    total = num_of_objects(tab)
    groups = split_by_column(tab, column)

    result = 0.0
    for rows in groups.values():
        share = num_of_objects(rows) / total
        result += share * info_of_set(rows)

    return result


# Gain(X,T) : ile bałaganu ubyło = bałagan przed - bałagan po podziale
#
# gory.txt, column: 1
# ->
# 0.9967916319816366 - 0.7673183336217959 = 0.22947329835984065
def gain(tab, column):
    return info_of_set(tab) - info_of_attribute(tab, column)

# SplitInfo(X,T): kara za rozdrobnienie
# = entropia liczona z rozmiarów grup zamiast z klas decyzyjnych
#
# gory.txt, column: 1 -> count_occurrences da {'pelny': 6, 'podstawowy': 6, 'brak': 3}
# ->
# entropia z (6, 6, 3) = 1.5219280948873621
def split_info(tab, column):
    return entropy_from_counts(count_occurrences(tab, column))

# GainRatio(X,T) = Gain / SplitInfo. Po tej wartości wybieram atrybut do podziału
#
# gory.txt, column: 1
# ->
# 0.22947329835984065 / 1.5219280948873621 = 0.15077801581475106
def gain_ratio(tab, column):
    penalty = split_info(tab, column)

    if penalty == 0.0: return 0.0 # atrybut ma w tym zbiorze jedną wartość = nic nie dzieli
    return gain(tab, column) / penalty

# Zwraca parę (numer kolumny, wartość GainRatio) dla zwycięskiego atrybutu
#
# gory.txt (A1: 0.121047, A2: 0.150778, A3: 0.085244)
# ->
# (1, 0.15077801581475106)
def best_attribute(tab):
    best_index, best_value = None, 0.0

    for column in condition_columns_indexes(tab):
        value = gain_ratio(tab, column)

        if best_index is None or value > best_value: # Przy remisie wygrywa atrybut o niższym numerze dla powtarzalności
            best_index, best_value = column, value

    return best_index, best_value

# Zwraca najczęstszą decyzję w podanych wierszach. To idzie do liścia
#
# decyzje w grupie {'sukces': 1, 'porazka': 2}
# ->
# 'porazka'
def majority_class(tab):
    occurrences = count_occurrences(tab, decision_column_index(tab))

    best_class, best_count = None, -1 # każda występująca liczba wystąpień czyli od 1 przebije -1

    for value in sorted(occurrences.keys()): # sorted robi że przy remisie (np 5 na 5) wygrywa pierwsza alfabetycznie, powtarzalność wyniku
        if occurrences[value] > best_count:
            best_class, best_count = value, occurrences[value]

    return best_class


# Węzeł drzewa. Jedna klasa dla liścia i wewnętrznego
class Node:

    def __init__(self):
        self.attribute_index = None # numer kolumny testowanej w tym węźle
        self.children = {} # {wartość atrybutu: Node}
        self.decision = None # klasa decyzyjna (tylko dla liści)
        self.objects_count = 0 # ile wierszy w tym węźle

    def is_leaf(self):
        return self.attribute_index is None

# Buduje drzewo decyzyjne dla danych wierszy i zwraca jego korzeń.
#
# kończymy gdy najwyższy gain ratio w węźle = 0.0 (czyli wszystkie wiersze mają już tę samą decyzję albo decyzje są różne ale zaden atrybut ich nie rozróżnia czyli sprzeczne dane)
#
# gory.txt
# ->
# Node (attribute_index=1) z 3 children: brak (=liść), pelny (=węzeł), podstawowy (=węzeł)
def build_tree(tab, level=0):
    indent = "    " * level

    node = Node()
    node.objects_count = num_of_objects(tab)

    column, ratio = best_attribute(tab)

    if column is None or ratio <= 0.0:
        node.decision = majority_class(tab) # stop, dotarto do kryterium, robimy liść
        dprint(f"{indent}{node.objects_count} wierszy, decyzje {count_occurrences(tab, decision_column_index(tab))}, max GainRatio 0.0 -> LIŚĆ: {node.decision}")
        return node

    node.attribute_index = column
    dprint(f"{indent}{node.objects_count} wierszy -> dzielę po A{column + 1}, GainRatio = {ratio}")

    groups = split_by_column(tab, column)

    for value in sorted(groups.keys()): # sorted() wstawia alfabetycznie żeby słownik zachował kolejność i był porządek
        dprint(f"{indent}  gałąź A{column + 1} = {value} ({num_of_objects(groups[value])} wierszy)")
        node.children[value] = build_tree(groups[value], level + 1)

    return node

# Zwraca gałęzie wychodzące z węzła jako liste gotowych linii tekstu
#
# korzeń drzewa dla gory.txt, level: 1
# ->
# ['          brak -> D: porazka', '          pelny -> Atrybut: 3', ...]
def tree_to_lines(node, level):
    lines = []
    prefix = " " * TREE_INDENT * level

    for value in sorted(node.children.keys()):
        child = node.children[value]

        if child.is_leaf():
            lines.append(f"{prefix}{value} -> D: {child.decision}")
        else:
            lines.append(f"{prefix}{value} -> Atrybut: {child.attribute_index + 1}")
            lines += tree_to_lines(child, level + 1)

    return lines

# ------------------------------
#
# PROGRAM GŁÓWNY
#
# ------------------------------

if __name__ == "__main__":

    if not Config.path or not os.path.isfile(Config.path):
        error("Nieprawidłowa ścieżka do pliku w konfiguracji!")
    if not Config.separator or not isinstance(Config.separator, str):
        error("Musisz podać separator w konfiguracji!")
    if not isinstance(Config.learning_mode, bool):
        error("Learning musi być True (włączony) albo False (wyłączony) w konfiguracji!")

    dprint(
        f"Uruchamiam z konfiguracją: "
        f"Plik '{Config.path}' - "
        f"Separator '{Config.separator}' - "
        f"Learning {'aktywny' if Config.learning_mode else 'wyłączony'}..."
    )

    # wczytujemy dane
    glowna_tabela = load_table(Config.path)
    ilosc_wierszy_glownej_tabeli = num_of_objects(glowna_tabela)
    ilosc_kolumn_glownej_tabeli = num_of_columns(glowna_tabela)

    dprint("")
    dprint(f"Wczytano {ilosc_wierszy_glownej_tabeli} wierszy po {ilosc_kolumn_glownej_tabeli} kolumn")
    dprint("Zawartość gł. tabeli:")
    for row_number, row_content in enumerate(glowna_tabela): dprint(f"  [{row_number}] {row_content}")

    nazwa_pliku_z_danymi = os.path.basename(Config.path) # sama nazwa pliku
    print("")
    print(f"=============== {nazwa_pliku_z_danymi} ===============")
    print("")

    # Obliczenia pomocniczne do statystyk kolumn

    liczba_obiektow_T = ilosc_wierszy_glownej_tabeli
    print(f"Liczba obiektów |T| = {liczba_obiektow_T}")

    index_kolumny_decyzyjnej_w_glownej_tabeli = decision_column_index(glowna_tabela)

    dprint("Index kolumny decyzji " + str(index_kolumny_decyzyjnej_w_glownej_tabeli))

    # Ile wartości ma każda kolumna i ile razy każda wartość występuje

    # statystyki atrybutów
    for col_index in range(ilosc_kolumn_glownej_tabeli): # pokaż wystąpienia każdego atrybutu
        if col_index == index_kolumny_decyzyjnej_w_glownej_tabeli: continue # pomiń decyzyjną bo mają być atrybuty tylko
        looped_occurrences_count = num_of_values(glowna_tabela, col_index)
        looped_col_occurences = count_occurrences(glowna_tabela, col_index)
        print(f"   atrybut A{col_index + 1}: {looped_occurrences_count} wartości -> {looped_col_occurences}")

    # statystyki decyzji
    liczba_wartosci_w_kol_decyzyjnej = num_of_values(glowna_tabela, index_kolumny_decyzyjnej_w_glownej_tabeli)
    wystapienia_w_kol_decyzyjnej = count_occurrences(glowna_tabela, index_kolumny_decyzyjnej_w_glownej_tabeli)

    print(f"   decyzja d: {liczba_wartosci_w_kol_decyzyjnej} wartości -> {wystapienia_w_kol_decyzyjnej}")
    print("")

    # entropia całego zbioru
    dprint(f"Rozkład klas decyzyjnych: {wystapienia_w_kol_decyzyjnej}")
    for looped_class_name in wystapienia_w_kol_decyzyjnej:
        p = wystapienia_w_kol_decyzyjnej[looped_class_name] / ilosc_wierszy_glownej_tabeli
        dprint(f"  {looped_class_name}: {wystapienia_w_kol_decyzyjnej[looped_class_name]}/{ilosc_wierszy_glownej_tabeli} = {p:.6f}, składnik -p*log2(p) = {-p * math.log2(p):.6f}")

    entropia_zbioru_T = info_of_set(glowna_tabela)
    print(f"Entropia zbioru: {entropia_zbioru_T}")
    print("Gain(X,T)= Entropia zbioru - Info(X,T)")
    print("")

    # Cztery miary dla każdego atrybutu warunkowego
    # Dla każdego po kolei: dzielimy dane na grupy, liczymy entropię każdej grupy,
    # robimy średnią ważoną (Info), odejmujemy od entropii zbioru (Gain),
    # liczymy karę za rozdrobnienie (SplitInfo) i dzielimy jedno przez drugie (GainRatio)

    indeksy_kolumn_warunkowych = condition_columns_indexes(glowna_tabela)
    dprint(f"Kolumny warunkowe do sprawdzenia: {indeksy_kolumn_warunkowych}")

    for looped_col_index in indeksy_kolumn_warunkowych:
        looped_nazwa_atrybutu = f"A{looped_col_index + 1}"
        looped_grupy = split_by_column(glowna_tabela, looped_col_index)

        dprint("")
        dprint(f"--- {looped_nazwa_atrybutu} ---")

        for looped_wartosc in sorted(looped_grupy.keys()):
            looped_wiersze_grupy = looped_grupy[looped_wartosc]
            looped_udzial = num_of_objects(looped_wiersze_grupy) / ilosc_wierszy_glownej_tabeli
            dprint(
                f"  grupa {looped_nazwa_atrybutu} = {looped_wartosc}: {num_of_objects(looped_wiersze_grupy)} wierszy, "
                f"udział {looped_udzial:.6f}, decyzje {count_occurrences(looped_wiersze_grupy, index_kolumny_decyzyjnej_w_glownej_tabeli)}, "
                f"entropia {info_of_set(looped_wiersze_grupy):.6f}")
        dprint(f"  SplitInfo z rozmiarów grup: {count_occurrences(glowna_tabela, looped_col_index)}")

        looped_info = info_of_attribute(glowna_tabela, looped_col_index)
        looped_gain = gain(glowna_tabela, looped_col_index)
        looped_split_info = split_info(glowna_tabela, looped_col_index)
        looped_gain_ratio = gain_ratio(glowna_tabela, looped_col_index)

        print(f"Info({looped_nazwa_atrybutu},T) = {looped_info}")
        print(f"Gain({looped_nazwa_atrybutu},T) = {looped_gain}")
        print(f"SplitInfo({looped_nazwa_atrybutu},T) = {looped_split_info}")
        print(f"GainRatio({looped_nazwa_atrybutu},T) = {looped_gain_ratio}")

    # Wybór atrybutu do korzenia drzewa

    wybrany_atrybut_index, wybrany_atrybut_gain_ratio = best_attribute(glowna_tabela)

    dprint("")
    dprint("  Porównanie GainRatio:")
    for looped_col_index in indeksy_kolumn_warunkowych:
        looped_znacznik = " wygrywa" if looped_col_index == wybrany_atrybut_index else ""
        dprint(f"  A{looped_col_index + 1}: {gain_ratio(glowna_tabela, looped_col_index)}{looped_znacznik}")

    print("")
    print(
        f"Wybrany atrybut A{wybrany_atrybut_index + 1} bo w tym przypadku najwyższa jest wartość gain ratio: {wybrany_atrybut_gain_ratio}")
    print("")

    # Budowa drzewa, na każdej grupie liczy zwycięzce aż najwyższy gain ration spadnie do 0.0 i robi się liść

    dprint("")
    dprint("-- budowa drzewa --")

    korzen_drzewa = build_tree(glowna_tabela)

    # Print aka wizualizacja

    print("")
    print(f"Drzewo dla pliku {nazwa_pliku_z_danymi}")

    if korzen_drzewa.is_leaf():
        print(f"D: {korzen_drzewa.decision}")
    else:
        print(f"Atrybut: {korzen_drzewa.attribute_index + 1}")
        for looped_linia_drzewa in tree_to_lines(korzen_drzewa, 1): print(looped_linia_drzewa)


