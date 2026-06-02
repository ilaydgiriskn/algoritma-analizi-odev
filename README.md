# Algoritma Analizi Ödevi 1: Sıralama Algoritmalarının Performans Karşılaştırması

Bu proje, bir Bilgisayar Mühendisliği / Yazılım "Algoritma Analizi" dersi kapsamında hazırlanmıştır. Projenin temel amacı, temel ve gelişmiş sıralama algoritmalarının performanslarını (çalışma süresi ve bellek kullanımı) farklı veri boyutları üzerinde test etmek ve teorik karmaşıklıklarını deneysel sonuçlarla kıyaslamaktır.

## 📌 Proje Kapsamında İncelenen Algoritmalar

Projede toplamda 7 farklı sıralama algoritması Python kullanılarak sıfırdan implemente edilmiştir:

**O(n²) Karmaşıklığa Sahip Algoritmalar:**
1. Bubble Sort
2. Selection Sort
3. Insertion Sort

**O(n log n) ve O(nk) Karmaşıklığa Sahip Algoritmalar:**
4. Merge Sort
5. Quick Sort (Stack overflow önlemi için iteratif olarak kodlanmıştır)
6. Heap Sort
7. Radix Sort (LSD)

## 🛠️ Kullanılan Teknolojiler

*   **Dil:** Python 3.x
*   **Zaman Ölçümü:** `time.perf_counter()`
*   **Bellek Ölçümü:** `tracemalloc`
*   **Görselleştirme:** `matplotlib`
*   **Veri Dışa Aktarımı:** `csv`

## 📊 Test Metodolojisi

Algoritmalar, tamamen rastgele üretilmiş **11 basamaklı tam sayılardan** oluşan diziler üzerinde test edilmiştir.
*   **O(n²) Algoritmalar için Test Boyutları:** 1.000, 5.000, 10.000 eleman
*   **Verimli Algoritmalar için Test Boyutları:** 1.000'den başlayarak 500.000 elemana kadar

*Not: O(n²) algoritmaların 10.000'den büyük veri setlerindeki çalışma süreleri makul süreyi (saatler) aşacağı için test kapsamı 10.000 ile sınırlandırılmıştır.*

## 🚀 Projeyi Çalıştırma

Kodları kendi bilgisayarınızda çalıştırmak için:

1.  Bilgisayarınızda Python'un kurulu olduğundan emin olun.
2.  Grafiklerin oluşturulabilmesi için gerekli kütüphaneyi yükleyin:
    ```bash
    pip install matplotlib
    ```
3.  Projeyi indirin ve terminalde ana dosyayı çalıştırın:
    ```bash
    python main.py
    ```

Program tamamlandığında sonuçları içeren `sonuclar.csv` dosyası ve performans grafiklerini gösteren 4 adet `.png` resmi otomatik olarak klasörünüze kaydedilecektir.

## 📝 Deneysel Bulgular ve Sonuçlar

1.  **En Hızlı Algoritma:** 500.000 elemanlı dizilerde bile **Heap Sort**, **Quick Sort** ve **Merge Sort** en iyi performansı göstermiş olup süreleri birbirine çok yakındır.
2.  **Bellek Kullanımı:** `Insertion Sort`, `Selection Sort` ve `Heap Sort` yerinde (in-place) sıralama yaptıkları için bellek kullanımları O(1)'dir (Ekstra bellek kullanmazlar). Ancak `Merge Sort` ve `Radix Sort` doğası gereği boyut arttıkça bellek kullanımını da (O(n)) ciddi şekilde artırır.
3.  **Teorik Doğrulama:** O(n²) algoritmaların, veri boyutu 10 katına çıktığında (1.000 -> 10.000) çalışma sürelerinin yaklaşık 100 kat arttığı deneysel olarak gözlemlenmiş ve teorik matematiksel hesaplamalarla birebir uyuştuğu kanıtlanmıştır.
