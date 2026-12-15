# SUSProject — Generator Drzew Decyzyjnych (C4.5 / Gain Ratio)
Program to implemetnacja algorytmu budowy drzewa decyzyjnego
---
## Założenia
* **Python 3.12** (zalecana wersja, środowisko testowania)
* Brak zewnętrznych zależności - wyłącznie biblioteki standardowe
---
## Przygotowanie danych, konfiguracja i uruchomienie
1. **Dodanie pliku testowego:**
   Umieść wybrany plik z danymi wejściowymi w katalogu `data/` (np. `data/twoj_plik.txt`).
   * **Format pliku:** Każdy wiersz reprezentuje jeden obiekt (rekord). Ostatnia kolumna traktowana jest jako **kolumna decyzyjna**, natomiast wszystkie wcześniejsze jako **atrybuty warunkowe**. Puste linie są automatycznie pomijane.


2. **Konfiguracja skryptu:**
   Edytuj plik `start.py` i na samej górze, w klasie `Config`, ustaw ścieżkę do pliku oraz separator z pliku:

   ```python
   class Config:
       # Wskaż na stałe plik z danymi
       path = r"./data/gory.txt"

       # Wskaż na stałe znak separatora
       separator = ","
   ```
   
3. **Uruchomienie:**
   Otwórz terminal w głównym folderze projektu i uruchom skrypt:

   ```bash
   python start.py
   ```
---

# Dodatkowe informacje


Nietypowe pliki z danymi:

Standardowe pliki z danymi zadziałają od razu, jednak przy przygotowywaniu własnych warto zwrócić uwagę na kilka kwestii:
- **Brak pustych pól między separatorami**
- **Brak znaków separatora wewnątrz danych**
- **Spójna liczba kolumn**
- **Kolumna decyzyjna na końcu**

Rozstrzyganie remisów:
- Przy identycznej wartości `GainRatio` wybierany jest atrybut o niższym indeksie, aby zapewnić powtarzalność wyników.
- Decyzja w liściu: W przypadku równej liczby wystąpień klas decyzyjnych, wybierana jest klasa pierwsza w kolejności alfabetycznej.

Acknowledgment SI:

Wykorzystano ai jako narzędzie pomocniczne do wsparcia w debugowaniu i organizacji kodu oraz pomoc w redakcji wyjaśnień i readme.