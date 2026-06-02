# =============================================================================
# ÖDEV-1: Sıralama Algoritmalarının Performans Karşılaştırması
# Ana Test ve Performans Ölçüm Programı
# =============================================================================
# Bu program:
# 1. Rastgele test dizileri oluşturur (11 basamaklı tam sayılar)
# 2. Her algoritmayı aynı veri seti üzerinde çalıştırır
# 3. Çalışma süresini (time.perf_counter) ve bellek kullanımını (tracemalloc) ölçer
# 4. Sonuçları tablo halinde gösterir
# 5. Grafikleri oluşturur ve kaydeder
# 6. Detaylı analiz raporu üretir
# =============================================================================

import random
import time
import tracemalloc
import copy
import csv
import sys
import os

# Matplotlib backend ayarı (GUI olmadan çalışması için)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from sorting_algorithms import (
    bubble_sort,
    selection_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
    heap_sort,
    radix_sort
)

# =============================================================================
# YAPILANDIRMA
# =============================================================================

# Tüm sıralama algoritmaları
ALL_ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort,
    "Radix Sort": radix_sort
}

# O(n²) karmaşıklığa sahip algoritmalar
QUADRATIC_ALGORITHMS = {"Bubble Sort", "Selection Sort", "Insertion Sort"}

# O(n log n) ve O(nk) karmaşıklığa sahip algoritmalar
EFFICIENT_ALGORITHMS = {"Merge Sort", "Quick Sort", "Heap Sort", "Radix Sort"}

# Veri boyutları
SMALL_SIZES = [1_000, 5_000, 10_000]          # O(n²) algoritmalar için
LARGE_SIZES = [50_000, 100_000, 500_000]       # Verimli algoritmalar için
ALL_SIZES = SMALL_SIZES + LARGE_SIZES

# 11 basamaklı sayı aralığı
MIN_VALUE = 10_000_000_000  # 10^10 (11 basamak minimum)
MAX_VALUE = 99_999_999_999  # 10^11 - 1 (11 basamak maksimum)


# =============================================================================
# YARDIMCI FONKSİYONLAR
# =============================================================================

def generate_random_array(size):
    """11 basamaklı rastgele tam sayılardan oluşan dizi oluşturur."""
    return [random.randint(MIN_VALUE, MAX_VALUE) for _ in range(size)]


def measure_performance(sort_func, arr):
    """
    Bir sıralama algoritmasının çalışma süresini ve bellek kullanımını ölçer.

    Args:
        sort_func: Sıralama fonksiyonu
        arr: Sıralanacak dizinin kopyası

    Returns:
        tuple: (çalışma_süresi_saniye, bellek_kullanımı_byte, sıralanmış_dizi)
    """
    # Dizinin kopyasını al (orijinali değiştirmemek için)
    arr_copy = copy.deepcopy(arr)

    # Bellek ölçümünü başlat
    tracemalloc.start()

    # Zamanlama başlat
    start_time = time.perf_counter()

    # Sıralama işlemini gerçekleştir
    sorted_arr = sort_func(arr_copy)

    # Zamanlama bitir
    end_time = time.perf_counter()

    # Bellek kullanımı (mevcut ve zirve)
    current_memory, peak_memory = tracemalloc.get_traced_memory()

    # Bellek ölçümünü durdur
    tracemalloc.stop()

    elapsed_time = end_time - start_time

    return elapsed_time, peak_memory, sorted_arr


def verify_sorting(original, sorted_arr):
    """Sıralamanın doğru yapılıp yapılmadığını kontrol eder."""
    return sorted_arr == sorted(original)


def format_time(seconds):
    """Süreyi okunabilir formata cevirir."""
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.2f} us"
    elif seconds < 1:
        return f"{seconds * 1_000:.2f} ms"
    elif seconds < 60:
        return f"{seconds:.4f} s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes} dk {secs:.2f} s"


def format_memory(bytes_val):
    """Bellek kullanımını okunabilir formata çevirir."""
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024 * 1024:
        return f"{bytes_val / 1024:.2f} KB"
    else:
        return f"{bytes_val / (1024 * 1024):.2f} MB"


def format_size(n):
    """Veri boyutunu okunabilir formata çevirir."""
    if n >= 1_000_000:
        return f"{n // 1_000_000}M"
    elif n >= 1_000:
        return f"{n // 1_000}K"
    return str(n)


# =============================================================================
# ANA TEST FONKSİYONU
# =============================================================================

def run_tests():
    """Tüm testleri çalıştırır ve sonuçları toplar."""
    results = []  # [(algoritma_adı, veri_boyutu, süre, bellek, doğruluk)]

    print("=" * 80)
    print("SIRALAMA ALGORITMALARININ PERFORMANS KARSILASTIRMASI")
    print("=" * 80)
    print()

    # Her veri boyutu için test dizisi oluştur
    print("Test dizileri olusturuluyor...")
    test_data = {}
    for size in ALL_SIZES:
        print(f"  Boyut {format_size(size):>5s}: {size:>10,} elemanlik dizi olusturuluyor...", end=" ")
        test_data[size] = generate_random_array(size)
        print("[OK]")
    print()

    # Her algoritma için testleri çalıştır
    for algo_name, algo_func in ALL_ALGORITHMS.items():
        print(f"\n{'-' * 60}")
        print(f"  {algo_name} Test Ediliyor...")
        print(f"{'-' * 60}")

        # Bu algoritma için hangi boyutlar test edilecek?
        if algo_name in QUADRATIC_ALGORITHMS:
            sizes_to_test = SMALL_SIZES
            print(f"  (O(n^2) algoritma - yalnizca kucuk boyutlarda test edilecek)")
        else:
            sizes_to_test = ALL_SIZES
            print(f"  (Verimli algoritma - tum boyutlarda test edilecek)")

        for size in sizes_to_test:
            print(f"\n  Veri boyutu: {size:>10,} ...", end=" ", flush=True)

            try:
                # Performansı ölç
                elapsed, memory, sorted_arr = measure_performance(
                    algo_func, test_data[size]
                )

                # Doğruluk kontrolü
                is_correct = verify_sorting(test_data[size], sorted_arr)
                status = "[OK] Dogru" if is_correct else "[X] HATALI!"

                results.append({
                    'algorithm': algo_name,
                    'size': size,
                    'time': elapsed,
                    'memory': memory,
                    'correct': is_correct
                })

                print(f"Sure: {format_time(elapsed):>12s} | "
                      f"Bellek: {format_memory(memory):>10s} | {status}")

            except Exception as e:
                print(f"HATA: {str(e)}")
                results.append({
                    'algorithm': algo_name,
                    'size': size,
                    'time': None,
                    'memory': None,
                    'correct': False
                })

    return results


# =============================================================================
# SONUÇ TABLOSU
# =============================================================================

def print_results_table(results):
    """Sonuçları düzenli bir tablo halinde yazdırır."""
    print("\n\n")
    print("=" * 90)
    print("SONUC TABLOSU")
    print("=" * 90)

    # Baslik
    header = f"{'Algoritma':<18} {'Veri Boyutu':>12} {'Calisma Suresi':>16} {'Bellek Kullanimi':>18} {'Dogruluk':>10}"
    print(header)
    print("-" * 90)

    current_algo = ""
    for r in results:
        # Algoritma değiştiğinde ayırıcı çizgi
        if r['algorithm'] != current_algo:
            if current_algo:
                print("-" * 90)
            current_algo = r['algorithm']

        if r['time'] is not None:
            time_str = format_time(r['time'])
            mem_str = format_memory(r['memory'])
            correct_str = "[OK]" if r['correct'] else "[X]"
        else:
            time_str = "Calistirilamadi"
            mem_str = "-"
            correct_str = "-"

        print(f"{r['algorithm']:<18} {r['size']:>12,} {time_str:>16} {mem_str:>18} {correct_str:>10}")

    print("=" * 90)


# =============================================================================
# CSV ÇIKTISI
# =============================================================================

def save_results_csv(results, filename="sonuclar.csv"):
    """Sonuçları CSV dosyasına kaydeder."""
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['Algoritma', 'Veri Boyutu', 'Çalışma Süresi (saniye)',
                         'Bellek Kullanımı (byte)', 'Doğruluk'])
        for r in results:
            writer.writerow([
                r['algorithm'],
                r['size'],
                f"{r['time']:.6f}" if r['time'] is not None else "N/A",
                r['memory'] if r['memory'] is not None else "N/A",
                r['correct']
            ])
    print(f"\nSonuclar '{filename}' dosyasina kaydedildi.")


# =============================================================================
# GRAFİK OLUŞTURMA
# =============================================================================

def create_graphs(results):
    """Performans grafiklerini oluşturur ve kaydeder."""
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Renk paleti
    colors = {
        "Bubble Sort": "#e74c3c",
        "Selection Sort": "#e67e22",
        "Insertion Sort": "#f1c40f",
        "Merge Sort": "#2ecc71",
        "Quick Sort": "#3498db",
        "Heap Sort": "#9b59b6",
        "Radix Sort": "#1abc9c"
    }

    markers = {
        "Bubble Sort": "o",
        "Selection Sort": "s",
        "Insertion Sort": "^",
        "Merge Sort": "D",
        "Quick Sort": "v",
        "Heap Sort": "p",
        "Radix Sort": "*"
    }

    # ─────────────────────────────────────────────────────────────────────────
    # GRAFİK 1: Veri Boyutuna Göre Çalışma Süresi
    # ─────────────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#16213e')

    for algo_name in ALL_ALGORITHMS.keys():
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['time'] is not None]
        if algo_results:
            sizes = [r['size'] for r in algo_results]
            times = [r['time'] for r in algo_results]
            ax.plot(sizes, times,
                    color=colors[algo_name],
                    marker=markers[algo_name],
                    linewidth=2.5,
                    markersize=8,
                    label=algo_name,
                    alpha=0.9)

    ax.set_xlabel('Veri Boyutu (n)', fontsize=13, color='white', fontweight='bold')
    ax.set_ylabel('Çalışma Süresi (saniye)', fontsize=13, color='white', fontweight='bold')
    ax.set_title('Sıralama Algoritmalarının Çalışma Süreleri\n(Veri Boyutuna Göre)',
                 fontsize=16, color='white', fontweight='bold', pad=20)

    ax.legend(fontsize=11, loc='upper left', fancybox=True, shadow=True,
              facecolor='#0f3460', edgecolor='#e94560', labelcolor='white')
    ax.grid(True, alpha=0.3, color='#e94560', linestyle='--')
    ax.tick_params(colors='white')
    ax.spines['bottom'].set_color('#e94560')
    ax.spines['left'].set_color('#e94560')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # X ekseni formatı
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format_size(int(x))))

    plt.tight_layout()
    graph1_path = os.path.join(base_dir, 'grafik1_calisma_suresi.png')
    plt.savefig(graph1_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("\nGrafik 1 kaydedildi: grafik1_calisma_suresi.png")

    # ─────────────────────────────────────────────────────────────────────────
    # GRAFİK 2: Algoritmalara Göre Bellek Kullanımı
    # ─────────────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#16213e')

    # En büyük ortak veri boyutu üzerinde karşılaştır
    # Her algoritma için en büyük test edilen boyuttaki bellek kullanımı
    algo_names = []
    memory_values = []
    bar_colors = []

    for algo_name in ALL_ALGORITHMS.keys():
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['memory'] is not None]
        if algo_results:
            # 10.000 boyutundaki sonucu al (hepsi bunu test ediyor)
            result_10k = [r for r in algo_results if r['size'] == 10_000]
            if result_10k:
                algo_names.append(algo_name)
                memory_values.append(result_10k[0]['memory'] / (1024 * 1024))  # MB cinsinden
                bar_colors.append(colors[algo_name])

    bars = ax.bar(algo_names, memory_values, color=bar_colors, edgecolor='white',
                  linewidth=1.5, alpha=0.85, width=0.6)

    # Bar üzerinde değerleri göster
    for bar, val in zip(bars, memory_values):
        ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.01,
                f'{val:.2f} MB', ha='center', va='bottom',
                fontsize=10, color='white', fontweight='bold')

    ax.set_xlabel('Algoritma', fontsize=13, color='white', fontweight='bold')
    ax.set_ylabel('Bellek Kullanımı (MB)', fontsize=13, color='white', fontweight='bold')
    ax.set_title('Sıralama Algoritmalarının Bellek Kullanımı\n(10.000 Elemanlık Dizi)',
                 fontsize=16, color='white', fontweight='bold', pad=20)

    ax.grid(True, alpha=0.3, color='#e94560', linestyle='--', axis='y')
    ax.tick_params(colors='white')
    ax.spines['bottom'].set_color('#e94560')
    ax.spines['left'].set_color('#e94560')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    graph2_path = os.path.join(base_dir, 'grafik2_bellek_kullanimi.png')
    plt.savefig(graph2_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Grafik 2 kaydedildi: grafik2_bellek_kullanimi.png")

    # ─────────────────────────────────────────────────────────────────────────
    # GRAFİK 3 (Bonus): O(n²) vs O(n log n) Karşılaştırması
    # ─────────────────────────────────────────────────────────────────────────
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor('#1a1a2e')

    # Sol panel: O(n²) algoritmalar
    ax1.set_facecolor('#16213e')
    for algo_name in QUADRATIC_ALGORITHMS:
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['time'] is not None]
        if algo_results:
            sizes = [r['size'] for r in algo_results]
            times = [r['time'] for r in algo_results]
            ax1.plot(sizes, times,
                     color=colors[algo_name],
                     marker=markers[algo_name],
                     linewidth=2.5, markersize=8,
                     label=algo_name, alpha=0.9)

    ax1.set_xlabel('Veri Boyutu (n)', fontsize=12, color='white', fontweight='bold')
    ax1.set_ylabel('Çalışma Süresi (saniye)', fontsize=12, color='white', fontweight='bold')
    ax1.set_title('O(n²) Algoritmalar', fontsize=14, color='#e94560', fontweight='bold')
    ax1.legend(fontsize=10, fancybox=True, shadow=True,
               facecolor='#0f3460', edgecolor='#e94560', labelcolor='white')
    ax1.grid(True, alpha=0.3, color='#e94560', linestyle='--')
    ax1.tick_params(colors='white')
    ax1.spines['bottom'].set_color('#e94560')
    ax1.spines['left'].set_color('#e94560')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format_size(int(x))))

    # Sağ panel: O(n log n) algoritmalar
    ax2.set_facecolor('#16213e')
    for algo_name in EFFICIENT_ALGORITHMS:
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['time'] is not None]
        if algo_results:
            sizes = [r['size'] for r in algo_results]
            times = [r['time'] for r in algo_results]
            ax2.plot(sizes, times,
                     color=colors[algo_name],
                     marker=markers[algo_name],
                     linewidth=2.5, markersize=8,
                     label=algo_name, alpha=0.9)

    ax2.set_xlabel('Veri Boyutu (n)', fontsize=12, color='white', fontweight='bold')
    ax2.set_ylabel('Çalışma Süresi (saniye)', fontsize=12, color='white', fontweight='bold')
    ax2.set_title('O(n log n) / O(nk) Algoritmalar', fontsize=14, color='#2ecc71', fontweight='bold')
    ax2.legend(fontsize=10, fancybox=True, shadow=True,
               facecolor='#0f3460', edgecolor='#2ecc71', labelcolor='white')
    ax2.grid(True, alpha=0.3, color='#2ecc71', linestyle='--')
    ax2.tick_params(colors='white')
    ax2.spines['bottom'].set_color('#2ecc71')
    ax2.spines['left'].set_color('#2ecc71')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format_size(int(x))))

    plt.suptitle('Karmaşıklık Sınıflarına Göre Performans Karşılaştırması',
                 fontsize=16, color='white', fontweight='bold', y=1.02)
    plt.tight_layout()
    graph3_path = os.path.join(base_dir, 'grafik3_karmasiklik_karsilastirma.png')
    plt.savefig(graph3_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Grafik 3 kaydedildi: grafik3_karmasiklik_karsilastirma.png")

    # ─────────────────────────────────────────────────────────────────────────
    # GRAFİK 4 (Bonus): Tüm Boyutlarda Bellek Kullanımı Karşılaştırması
    # ─────────────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#16213e')

    for algo_name in ALL_ALGORITHMS.keys():
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['memory'] is not None]
        if algo_results:
            sizes = [r['size'] for r in algo_results]
            mems = [r['memory'] / (1024 * 1024) for r in algo_results]  # MB
            ax.plot(sizes, mems,
                    color=colors[algo_name],
                    marker=markers[algo_name],
                    linewidth=2.5, markersize=8,
                    label=algo_name, alpha=0.9)

    ax.set_xlabel('Veri Boyutu (n)', fontsize=13, color='white', fontweight='bold')
    ax.set_ylabel('Bellek Kullanımı (MB)', fontsize=13, color='white', fontweight='bold')
    ax.set_title('Sıralama Algoritmalarının Bellek Kullanımı\n(Veri Boyutuna Göre)',
                 fontsize=16, color='white', fontweight='bold', pad=20)

    ax.legend(fontsize=11, loc='upper left', fancybox=True, shadow=True,
              facecolor='#0f3460', edgecolor='#e94560', labelcolor='white')
    ax.grid(True, alpha=0.3, color='#e94560', linestyle='--')
    ax.tick_params(colors='white')
    ax.spines['bottom'].set_color('#e94560')
    ax.spines['left'].set_color('#e94560')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format_size(int(x))))

    plt.tight_layout()
    graph4_path = os.path.join(base_dir, 'grafik4_bellek_boyut.png')
    plt.savefig(graph4_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("Grafik 4 kaydedildi: grafik4_bellek_boyut.png")


# =============================================================================
# ANALİZ RAPORU
# =============================================================================

def print_analysis(results):
    """Detaylı analiz raporunu yazdırır."""
    print("\n\n")
    print("=" * 80)
    print("ANALIZ RAPORU")
    print("=" * 80)

    # 1. Küçük veri boyutlarında en iyi algoritma
    print("\n1. KUCUK VERI BOYUTLARINDA PERFORMANS (1.000 - 10.000)")
    print("-" * 60)
    for size in SMALL_SIZES:
        size_results = [r for r in results if r['size'] == size and r['time'] is not None]
        if size_results:
            best = min(size_results, key=lambda x: x['time'])
            print(f"   n = {size:>6,}: En hizli -> {best['algorithm']:<18} ({format_time(best['time'])})")

    # 2. Büyük veri boyutlarında en iyi algoritma
    print(f"\n2. BUYUK VERI BOYUTLARINDA PERFORMANS (50.000 - 500.000)")
    print("-" * 60)
    for size in LARGE_SIZES:
        size_results = [r for r in results if r['size'] == size and r['time'] is not None]
        if size_results:
            best = min(size_results, key=lambda x: x['time'])
            print(f"   n = {size:>8,}: En hizli -> {best['algorithm']:<18} ({format_time(best['time'])})")

    # 3. O(n²) algoritmalarının performans değişimi
    print(f"\n3. O(n^2) ALGORITMALARININ VERI BOYUTUNA GORE PERFORMANS DEGISIMI")
    print("-" * 60)
    for algo_name in QUADRATIC_ALGORITHMS:
        algo_results = [r for r in results if r['algorithm'] == algo_name and r['time'] is not None]
        if len(algo_results) >= 2:
            first = algo_results[0]
            last = algo_results[-1]
            if first['time'] > 0:
                ratio = last['time'] / first['time']
                size_ratio = last['size'] / first['size']
                print(f"   {algo_name:<18}: n={first['size']:,} -> n={last['size']:,}")
                print(f"     Sure artisi: {ratio:.1f}x (veri boyutu {size_ratio:.0f}x artti)")
                print(f"     Beklenen artis (O(n^2)): ~{size_ratio**2:.0f}x")
                print()

    # 4. Merge Sort, Quick Sort, Radix Sort karşılaştırması
    print(f"\n4. MERGE SORT vs QUICK SORT vs RADIX SORT KARSILASTIRMASI")
    print("-" * 60)
    compare_algos = ["Merge Sort", "Quick Sort", "Radix Sort"]
    for size in ALL_SIZES:
        compare_results = [r for r in results
                           if r['algorithm'] in compare_algos
                           and r['size'] == size
                           and r['time'] is not None]
        if compare_results:
            print(f"   n = {size:>8,}:")
            for r in sorted(compare_results, key=lambda x: x['time']):
                print(f"     {r['algorithm']:<18}: {format_time(r['time']):>12}")
            print()

    # 5. Bellek kullanımı karşılaştırması
    print(f"\n5. BELLEK KULLANIMI KARSILASTIRMASI (n = 10.000)")
    print("-" * 60)
    mem_results = [r for r in results if r['size'] == 10_000 and r['memory'] is not None]
    if mem_results:
        for r in sorted(mem_results, key=lambda x: x['memory']):
            print(f"   {r['algorithm']:<18}: {format_memory(r['memory']):>12}")

    # 6. Teorik karmaşıklık uyumu
    print(f"\n6. TEORIK ZAMAN KARMASIKLIKLARI ILE UYUM")
    print("-" * 60)
    print("""
   +------------------+--------------+--------------+--------------+
   | Algoritma        | En Iyi       | Ortalama     | En Kotu      |
   +------------------+--------------+--------------+--------------+
   | Bubble Sort      | O(n)         | O(n^2)       | O(n^2)       |
   | Selection Sort   | O(n^2)       | O(n^2)       | O(n^2)       |
   | Insertion Sort   | O(n)         | O(n^2)       | O(n^2)       |
   | Merge Sort       | O(n log n)   | O(n log n)   | O(n log n)   |
   | Quick Sort       | O(n log n)   | O(n log n)   | O(n^2)       |
   | Heap Sort        | O(n log n)   | O(n log n)   | O(n log n)   |
   | Radix Sort       | O(d*(n+k))   | O(d*(n+k))   | O(d*(n+k))   |
   +------------------+--------------+--------------+--------------+

   +------------------+----------------------------------------------+
   | Algoritma        | Ek Alan Karmasikligi                         |
   +------------------+----------------------------------------------+
   | Bubble Sort      | O(1) - Yerinde siralama                      |
   | Selection Sort   | O(1) - Yerinde siralama                      |
   | Insertion Sort   | O(1) - Yerinde siralama                      |
   | Merge Sort       | O(n) - Ek dizi gerektirir                    |
   | Quick Sort       | O(log n) - Yigin (stack) alani               |
   | Heap Sort        | O(1) - Yerinde siralama                      |
   | Radix Sort       | O(n + k) - Ek dizi gerektirir                |
   +------------------+----------------------------------------------+
""")

    # Genel değerlendirme
    print("7. GENEL DEGERLENDIRME")
    print("-" * 60)
    print("""
   * Kucuk veri boyutlarinda (n <= 10.000) Insertion Sort, dusuk sabit 
     maliyeti nedeniyle siklikla iyi performans gosterir.

   * Buyuk veri boyutlarinda (n >= 50.000) Quick Sort genellikle en hizli
     algoritmadir. Cache-friendly bellek erisim deseni sayesinde pratikte
     cok verimlidir.

   * Merge Sort her durumda O(n log n) garantisi verir ancak O(n) ek
     bellek kullanir. Bu durum buyuk veri setlerinde dezavantaj olabilir.

   * Heap Sort yerinde siralama yapar (O(1) ek bellek) ve O(n log n)
     garantisi verir, ancak cache-unfriendly yapisi nedeniyle pratikte
     Quick Sort'tan yavas olabilir.

   * Radix Sort, 11 basamakli sabit uzunluktaki tam sayilar icin
     O(d*(n+k)) karmasikligiyla calisir (d=11, k=10). Karsilastirma
     tabanli olmayan bu algoritma, buyuk veri setlerinde cok verimlidir
     ancak O(n+k) ek bellek gerektirir.

   * O(n^2) algoritmalar (Bubble, Selection, Insertion), veri boyutu
     arttikca dramatik sekilde yavaslar. 10.000 elemandan buyuk veri
     setlerinde kullanilmasi pratik degildir.

   * Bellek kullanimi acisindan Bubble Sort, Selection Sort, Insertion Sort
     ve Heap Sort avantajlidir (O(1) ek alan). Merge Sort ve Radix Sort
     ise O(n) ek bellek gerektirir.

   * Deneysel sonuclar genel olarak teorik zaman karmasikliklariyla
     uyumludur. O(n^2) algoritmalar veri boyutu 10x artirildiginda
     yaklasik 100x yavaslarken, O(n log n) algoritmalar cok daha yavas
     bir artis gosterir.
""")


# =============================================================================
# ANA PROGRAM
# =============================================================================

if __name__ == "__main__":
    print()
    print("+" + "=" * 66 + "+")
    print("|  SIRALAMA ALGORITMALARI PERFORMANS KARSILASTIRMASI              |")
    print("|  Algoritma Analizi Odevi                                       |")
    print("|  Programlama Dili: Python                                      |")
    print("+" + "=" * 66 + "+")
    print()

    # Python recursion limit'ini artır (Merge Sort için)
    sys.setrecursionlimit(1_000_000)

    # Testleri çalıştır
    results = run_tests()

    # Sonuç tablosunu yazdır
    print_results_table(results)

    # Sonuçları CSV'ye kaydet
    save_results_csv(results)

    # Grafikleri oluştur
    print("\nGrafikler olusturuluyor...")
    create_graphs(results)

    # Analiz raporunu yazdır
    print_analysis(results)

    print("\n" + "=" * 80)
    print("Program tamamlandi!")
    print("Olusturulan dosyalar:")
    print("  * sonuclar.csv              - Sonuc tablosu (CSV)")
    print("  * grafik1_calisma_suresi.png       - Calisma suresi grafigi")
    print("  * grafik2_bellek_kullanimi.png      - Bellek kullanimi grafigi")
    print("  * grafik3_karmasiklik_karsilastirma.png - Karmasiklik karsilastirmasi")
    print("  * grafik4_bellek_boyut.png          - Bellek/boyut grafigi")
    print("=" * 80)
