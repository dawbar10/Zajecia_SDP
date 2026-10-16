import numpy as np

py_list = [1, 6, 20]
np_array = np.array([1,6,20])

print(py_list)
print(np_array)

print (py_list * 2)
print(np_array * 2)

#print (py_list + 3) # Czemu ta linijka jest zakomentowana?
print(np_array + 3)
## Linijka została zakomentowana ponieważ dodanie liczby do listy wywoła błąd z powodu braku obsługi operacji matematycznych na wszystkich elementach naraz
## Numpy służy do obliczeń, operowania na macierzach oraz pracy na dużych zbiorach danych
## Numpy array to wielowymiarowa struktura danych której zadaniem jest przechowywanie elemntów tego samego typu, która została zooptymalizowana pod kątem wydajności
## Numpy array wymaga aby wszystkie elementy były tego samego typu podczas gdy "zwykłe" arraye pozwalają je mieszać oraz wykonuje operacje wektorowe na całej liście naraz podczas gdy zwykły array musiał by do tego użyc pętli
# Średnia
py_list_mean = sum(py_list) / len(py_list)
np_array_mean = np_array.mean()
print('średnia', py_list_mean)
print('średnia', np_array_mean)

# Mediana
sorted_list = sorted(py_list)
n = len(sorted_list)
if n % 2 == 1:
    py_list_median = sorted_list[n // 2]
else:
    py_list_median = (sorted_list[n // 2 - 1] + sorted_list[n // 2]) / 2

np_array_median = np.median(np_array) # Dlaczego nie: np_array.median() ?

print('mediana', py_list_median)
print('mediana', np_array_median)
# Dla zwykłej listy można by też wykorzystać zewnętrzne pakiety, jak statistics
## Zwykła lista w pythonie nie ma wbudowanych zaawansowanych metod statystycznych w przeciwieństwie do arraya numpayowego co pozwala używanie takich funkcji jak .mean(), .std(), np.percentile()
# Szukanie wartości po indeksie:
print(py_list[1])
print(np_array[1])

# Slicing
print(py_list[0:2])
print(np_array[0:2])
# Czy sformułowanie [1:1] zwróci pustą listę czy element o indeksie 1 ?

# Dla macierzy:
py_matrix = [[10, 20, 30],
            [40, 50, 60],
            [70, 80, 90]]
np_matrix = np.asarray(
            [[10, 20, 30],
            [40, 50, 60],
            [70, 80, 90]]
            )

# Macierz: szukanie wartości po indeksie:
print(py_matrix[2][0])
print(np_matrix[2,0])

# Macierz: zwróć cały wiersz:
print(py_matrix[1])
print(np_matrix[1]) # lub: print(np_matrix[1,:])

#Macierz: zwróc całą kolumnę:
print([row[1] for row in py_matrix]) 
# użycie list comprehension - alternatywnie zwykła pętla for:
# result = []
# for row in py_matrix:
#     result.append(row[1])
print(np_matrix[:,1])
## Dla tablic 1D indeksowanie [i] oraz wycinanie [start:stop] działa identycznie w zwykłej liście i w numpy array
## W macierzach 2D konkretną wartość w zwykłej liście pobieramy przez [wiersz][kolumna], a w NumPy używamy zapisu [wiersz, kolumna]
## Wyciąganie całego wiersza wygląda tak samo [i], ale żeby pobrać całą kolumnę w NumPy używamy prostego wycięcia [:, i], podczas gdy zwykła lista wymaga do tego użycia pętli
#Czym różnią się poniższe 3 właściwości?
print(np_matrix.shape)
print(np_matrix.ndim)
print(np_matrix.size)
## np_matrix.shape – zwraca wymiary macierzy w postaci krotki, czyli liczbę wierszy i kolumn na przykład (3, 3).
## np_matrix.ndim – podaje samą liczbę wymiarów struktury na przykład 2 dla macierzy dwuwymiarowej.
## np_matrix.size – zwraca łączną liczbę wszystkich elementów znajdujących się w całej tablicy.
np_array_to_filter = np.array([5, 12, 7, 20, 3])

# Czym różnią się poniższe zapisy?
print(np_array_to_filter > 10)
print(np_array_to_filter[np_array_to_filter > 10])
print(np.where(np_array_to_filter > 10))

# Przykład dla py_array - wyszukiwanie indeksów po warunku na wartości:
py_list_to_filter = np_array_to_filter.tolist() # Transformacja poprzedniej struktury na listę

result = []
for i, value in enumerate(py_list_to_filter): # Użycie enumerate by iterować po indeksach + wartościach
    if value > 10:
        result.append(i)
print(result)
## np_array_to_filter > 10 tworzy tablicę wartości True i False odpowiadających każdemu elementowi.
## np_array_to_filter[np_array_to_filter > 10] wycina i zwraca tylko te wartości, które spełniają warunek.
## np.where(np_array_to_filter > 10) zwraca indeksy pozycji na których znajdują się elementy spełniające warunek.
# Tworzenie tablicy z domyślnymi wartościami:
print(np.zeros(5))
print(np.ones(5))
print(np.full(5, 10))

# Tworzenie tablicy z kolejnymi wartościami:
print(np.arange(0, 10))
print(np.arange(0, 20, 5))

# Tworzenie tablicy wielowymiarowej z domyślnymi wartościami:
print(np.zeros((4, 4)))
# %% Zadanie 7a
import numpy as np
array_1d = np.random.rand(15)
min_val = array_1d.min()
max_val = array_1d.max()
std_val = array_1d.std()
print("Tablica:", array_1d)
print("Minimum:", min_val)
print("Maksimum:", max_val)
print("Odchylenie standardowe:", std_val)
# %% Zadanie 7b
import numpy as np
array_2d = np.random.rand(4, 4)
sum_cols = array_2d.sum(axis=0)
sum_rows = array_2d.sum(axis=1)
print("Macierz 4x4:\n", array_2d)
print("Suma kolumn:", sum_cols)
print("Suma wierszy:", sum_rows)
# %% Zadanie 7c
import numpy as np
array_5x5 = np.arange(0, 25 * 3, 3).reshape(5, 5)
condition = (array_5x5 % 2 == 0) & (array_5x5 > 10)
indices = np.where(condition)
print("Macierz 5x5:\n", array_5x5)
print("Indeksy (wiersz, kolumna):", indices)
# %%
