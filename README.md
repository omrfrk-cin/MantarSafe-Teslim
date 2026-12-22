# MantarSafe

## Proje Hakkında

MantarSafe, dijital görüntü işleme ve derin öğrenme
teknikleri kullanılarak geliştirilen bir mantar türü
sınıflandırma uygulamasıdır.

## Projenin Amacı

Doğada bulunan mantarların yanlış tanımlanması
ciddi sağlık sorunlarına neden olabilmektedir.
Bu proje, mantar görüntülerinin yapay zekâ
yardımıyla analiz edilmesini ve kullanıcıların
mantar türleri hakkında bilinçlendirilmesini amaçlar.

## Temel Özellikler

- Görüntü yükleme ve analiz
- Görüntü ön işleme
- Derin öğrenme ile tür sınıflandırma
- Alternatif model seçenekleri
- Tahmin sonuçlarının görüntülenmesi
- Grad-CAM ile açıklanabilir yapay zekâ
- Mantar türleri hakkında bilgilendirme
- Güvenlik uyarıları
- Streamlit tabanlı kullanıcı arayüzü

## Kullanılan Teknolojiler

- Python
- Streamlit
- TensorFlow
- Keras
- PyTorch
- Torchvision
- OpenCV
- NumPy
- Pandas
- Pillow
- TIMM

## Sistemin Çalışma Mantığı

1. Kullanıcı mantar görüntüsünü sisteme yükler.
2. Görüntü ön işleme aşamasından geçirilir.
3. Hazırlanan görüntü modele gönderilir.
4. Model olası mantar türlerini tahmin eder.
5. Tahmin sonuçları kullanıcıya sunulur.

## Proje Dosya Yapısı

    MantarSafe/
    ├── app.py
    ├── model.py
    ├── preprocessing.py
    ├── safety.py
    ├── requirements.txt
    ├── .efficient51/
    ├── .fungib351/
    ├── .general51/
    ├── data/
    └── docs/

## Kurulum

    git clone https://github.com/omrfrk-cin/MantarSafe-Teslim.git
    cd MantarSafe-Teslim
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Uygulamayı Çalıştırma

    streamlit run app.py

## Model Performansı ve Teknik Rapor

Model değerlendirmeleri, deneysel çalışmalar,
test sonuçları ve açıklanabilirlik analizleri
proje raporunda açıklanmaktadır.

[Detaylı Proje Raporu](docs/PROJECT_REPORT.md)

## Güvenlik ve Sınırlılıklar

Bu proje eğitim ve araştırma amacıyla geliştirilmiştir.

Model tahminleri kesin tür teşhisi değildir.
Bir mantarın yenilebilir veya zehirli olduğuna
yalnızca uygulamanın sonucuna bakılarak karar
verilmemelidir.

Grad-CAM görselleştirmeleri de tahminin doğru
olduğunu garanti etmez.

## Proje Durumu

- Sadeleştirilmiş final sürümü
- Aralık 2026
- Dijital Görüntü Çözümleme dersi
- Akademik proje
