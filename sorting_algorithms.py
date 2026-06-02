# =============================================================================
# ÖDEV-1: Sıralama Algoritmalarının Performans Karşılaştırması
# Sıralama Algoritmaları Modülü
# =============================================================================
# Bu dosya 7 sıralama algoritmasının implementasyonlarını içerir:
# Bubble Sort, Selection Sort, Insertion Sort, Merge Sort, Quick Sort,
# Heap Sort ve Radix Sort
# =============================================================================


def bubble_sort(arr):
    """
    Bubble Sort Algoritması
    Zaman Karmaşıklığı: O(n²) - En kötü ve ortalama durum
    Alan Karmaşıklığı: O(1) - Yerinde sıralama (in-place)
    Kararlı (Stable) bir sıralama algoritmasıdır.
    """
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        # Eğer iç döngüde hiç takas yapılmadıysa dizi zaten sıralıdır
        if not swapped:
            break
    return arr


def selection_sort(arr):
    """
    Selection Sort Algoritması
    Zaman Karmaşıklığı: O(n²) - Tüm durumlar
    Alan Karmaşıklığı: O(1) - Yerinde sıralama (in-place)
    Kararsız (Unstable) bir sıralama algoritmasıdır.
    """
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


def insertion_sort(arr):
    """
    Insertion Sort Algoritması
    Zaman Karmaşıklığı: O(n²) - En kötü ve ortalama durum, O(n) en iyi durum
    Alan Karmaşıklığı: O(1) - Yerinde sıralama (in-place)
    Kararlı (Stable) bir sıralama algoritmasıdır.
    """
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


def merge_sort(arr):
    """
    Merge Sort Algoritması
    Zaman Karmaşıklığı: O(n log n) - Tüm durumlar
    Alan Karmaşıklığı: O(n) - Ek dizi gerektirir
    Kararlı (Stable) bir sıralama algoritmasıdır.
    """
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = arr[:mid]
    right = arr[mid:]

    merge_sort(left)
    merge_sort(right)

    # Birleştirme (merge) işlemi
    i = j = k = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            arr[k] = left[i]
            i += 1
        else:
            arr[k] = right[j]
            j += 1
        k += 1

    while i < len(left):
        arr[k] = left[i]
        i += 1
        k += 1

    while j < len(right):
        arr[k] = right[j]
        j += 1
        k += 1

    return arr


def quick_sort(arr):
    """
    Quick Sort Algoritması (Iteratif versiyon - stack overflow önlemi)
    Zaman Karmaşıklığı: O(n log n) ortalama, O(n²) en kötü durum
    Alan Karmaşıklığı: O(log n) - Yığın (stack) alanı
    Kararsız (Unstable) bir sıralama algoritmasıdır.
    """
    _quick_sort_iterative(arr, 0, len(arr) - 1)
    return arr


def _quick_sort_iterative(arr, low, high):
    """Quick Sort'un iteratif implementasyonu (büyük dizilerde stack overflow önler)"""
    stack = [(low, high)]

    while stack:
        low, high = stack.pop()
        if low < high:
            pivot_index = _partition(arr, low, high)
            # Küçük tarafı önce stack'e ekle (daha az derinlik)
            if pivot_index - 1 - low < high - pivot_index - 1:
                stack.append((pivot_index + 1, high))
                stack.append((low, pivot_index - 1))
            else:
                stack.append((low, pivot_index - 1))
                stack.append((pivot_index + 1, high))


def _partition(arr, low, high):
    """
    Lomuto partition şeması ile pivot seçimi
    Median-of-three yöntemiyle pivot seçimi yapılır
    """
    mid = (low + high) // 2
    # Median of three: low, mid, high
    if arr[low] > arr[mid]:
        arr[low], arr[mid] = arr[mid], arr[low]
    if arr[low] > arr[high]:
        arr[low], arr[high] = arr[high], arr[low]
    if arr[mid] > arr[high]:
        arr[mid], arr[high] = arr[high], arr[mid]
    # Pivot'u high-1 pozisyonuna taşı
    arr[mid], arr[high] = arr[high], arr[mid]

    pivot = arr[high]
    i = low - 1

    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def heap_sort(arr):
    """
    Heap Sort Algoritması
    Zaman Karmaşıklığı: O(n log n) - Tüm durumlar
    Alan Karmaşıklığı: O(1) - Yerinde sıralama (in-place)
    Kararsız (Unstable) bir sıralama algoritmasıdır.
    """
    n = len(arr)

    # Max-Heap oluştur (Build Max Heap)
    for i in range(n // 2 - 1, -1, -1):
        _heapify(arr, n, i)

    # Elemanları tek tek heap'ten çıkar
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        _heapify(arr, i, 0)

    return arr


def _heapify(arr, n, i):
    """Max-Heap özelliğini korumak için heapify işlemi"""
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and arr[left] > arr[largest]:
        largest = left

    if right < n and arr[right] > arr[largest]:
        largest = right

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        _heapify(arr, n, largest)


def radix_sort(arr):
    """
    Radix Sort Algoritması (LSD - Least Significant Digit)
    Zaman Karmaşıklığı: O(d * (n + k)) - d: basamak sayısı, k: taban (10)
    Alan Karmaşıklığı: O(n + k) - Ek dizi gerektirir
    Kararlı (Stable) bir sıralama algoritmasıdır.
    Not: Bu implementasyon negatif olmayan tam sayılar için çalışır.
    """
    if len(arr) == 0:
        return arr

    # Negatif ve pozitif sayıları ayır
    negatives = [-x for x in arr if x < 0]
    positives = [x for x in arr if x >= 0]

    # Pozitif sayıları sırala
    if positives:
        _radix_sort_positive(positives)

    # Negatif sayıları sırala (mutlak değerlerine göre)
    if negatives:
        _radix_sort_positive(negatives)
        negatives = [-x for x in reversed(negatives)]

    # Birleştir: negatifler + pozitifler
    result = negatives + positives
    for i in range(len(arr)):
        arr[i] = result[i]

    return arr


def _radix_sort_positive(arr):
    """Pozitif tam sayılar için Radix Sort (LSD)"""
    max_val = max(arr)

    exp = 1
    while max_val // exp > 0:
        _counting_sort_by_digit(arr, exp)
        exp *= 10


def _counting_sort_by_digit(arr, exp):
    """Belirli bir basamağa göre counting sort uygula"""
    n = len(arr)
    output = [0] * n
    count = [0] * 10

    # Her elemanın ilgili basamağını say
    for i in range(n):
        index = (arr[i] // exp) % 10
        count[index] += 1

    # Kümülatif toplam
    for i in range(1, 10):
        count[i] += count[i - 1]

    # Output dizisini oluştur (kararlılık için sondan başa)
    for i in range(n - 1, -1, -1):
        index = (arr[i] // exp) % 10
        output[count[index] - 1] = arr[i]
        count[index] -= 1

    # Sonuçları orijinal diziye kopyala
    for i in range(n):
        arr[i] = output[i]
