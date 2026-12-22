# MantarSafe · İlk aşama raporu

## Amaç ve kapsam

MantarSafe, gözlem fotoğraflarında tür sınıflandırmasını ve mantar zehirlenmesine ilişkin farkındalığı bir araya getiren bir ders projesidir. Fotoğraf üzerinden kesin teşhis veya tüketim onayı verilemez. Zehirlenme şüphesinde acil sağlık desteği gerekir.

## Veri ve yöntem

Bilimsel adları topluluk doğrulamasından geçmiş iNaturalist gözlemleri GBIF üzerinden seçildi. Görsel lisansları ayrı ayrı kaydedildi. Her türde 20 fotoğraf ve 20 ayrı gözlem kullanıldı. SHA-256 ve DCT tabanlı yakın kopya kontrollerini gözlem temelli %70/%15/%15 ayrımı izledi. Kaynaklar ve lisanslar [veri kartında](DATASET_CARD.md) yer alır.

İki yöntem hattı kuruldu. OpenCV laboratuvarı gri görüntüde eşikleme yöntemlerini ve parlaklık değişimine duyarlılığı inceler. RGB sınıflandırıcı 160×160 görüntüyü −1…1 aralığına ölçekler. ImageNet ağırlıklı MobileNetV2 evrişim katmanları sabit kalır. Global ortalama ile 1.280 özellik elde edilir. Dropout ve 10 çıkışlı Softmax katmanı bu gözlemlerle eğitilir. Yatay çevirme yalnızca eğitimde kullanılır.

## Sınırlamalar

Test bölümünde tür başına üç örnek vardır. Bu örneklem farklı coğrafyalara, kameralara ve bilinmeyen türlere genelleme hakkında sınırlı kanıt sağlar. Eşikleme deneyi referans segmentasyon maskesi içermiyor. pHash yakın kopya kontrolü kırpılmış veya yoğun düzenlenmiş kopyaları kaçırabilir. Ayrı dış test, benzer tür karşılaştırmaları ve belirsizlik değerlendirmesi sonraki aşamadadır. Deney kayıtları [test raporunda](TEST_REPORT.md) yer alır.

## Pilot model karşılaştırması

| Model | Parametre | Top-1 | Top-3 |
|---|---:|---:|---:|
| Dondurulmuş MobileNetV2 ve başlık | 2.270.794 toplam, 12.810 eğitilebilir | %73,33 | %93,33 |
| Özgün CNN | 25.994 eğitilebilir | %20,00 | %60,00 |

İki model aynı 140 eğitim, 30 doğrulama ve 30 test gözlemini kullandı.
Özgün CNN, 128×128 RGB girdiyi 0…1 aralığında işledi. 15 tur sınırında en
düşük doğrulama kaybını 15. tur üretti. Bu deney küçük veri ve sabit tur
bütçesindeki performansı gösterir. Ana arayüz MobileNetV2 ağırlıklarını kullanır.

[Karşılaştırma grafiği](figures/karsilastirma.png) · [Eğitim eğrileri](figures/egitim.png) · [Karışıklık matrisi](figures/karisiklik.png)

## Genişletilmiş 30 tür deneyi

MobileNetV2, 30 tür ve temizleme sonrası 1.199 fotoğrafla ayrı bir deneyde
yeniden eğitildi. Kendi 180 görüntülük test bölümünde 104 doğru ilk aday
(%57,78) ve 140 doğru ilk üç aday (%77,78) üretildi. Daha fazla tür içeren
ayrı test bölümü kullanıldı. Aynı 30 mantar dışı deneme fotoğrafında
belirsizlik uyarısı 13 kez çıktı. Uyarı mekanizması 17 örnekte mantar dışı
görüntüyü uyarmadan bir mantar türüne yakın gördü.

[Toplu sonuç](expanded_summary.json) · [Gözlem dağılımı](expanded_counts.csv)

## 50 türlük deney

2.000 gerçek fotoğraf indirildi, 1.999 fotoğraf temizleme sonrası ayrıldı.
Test bölümündeki 300 farklı gözlemde 148 doğru ilk aday (%49,33) ve
215 doğru ilk üç aday (%71,67) elde edildi. Toplu fotoğraf okuma ve
çıkarım ortalaması 21,75 ms. Test bölümünde tür başına altı örnek bulunur.
50 tür modeli kendi test bölümüyle değerlendirilmiştir. Önceki
deneylerle gözlem ve sınıf kapsamı farklıdır.

[Ölçümler](wide_summary.json) · [Tür bazında sayılar](wide_counts.csv)

## Bağımsız kaynak ve segmentasyon

50 türlük 1.999 fotoğraf deneyi, Danimarka Mantar Atlası'na dayanan
FungiTastic Mini'nin 191 ortak tür gözleminde yeniden sınandı. İlk aday
doğruluğu %32,46 ve ilk üç doğruluğu %56,54 oldu. DNA alt kümesi, örnek
sayısı 10 olduğu için ayrı verildi. Eğitim dışındaki 64 türden derlenen
120 gözlemde mevcut belirsizlik eşikleri %48,33 oranında uyarı üretti.
Bu sonuçlar modelin fotoğraftaki mantarı güvenle doğrulayamadığını gösterir.

Ayrı bir eşikleme deneyinde 120 referans maskesi kullanıldı. Triangle
ortalama 0,482 IoU, uyarlamalı iki yöntem yaklaşık 0,259 IoU üretti.
Önceki parlaklık deneyinde yerel yöntemler daha kararlıydı. Düşük maske
değişimi tek başına doğru nesne segmentasyonu anlamına gelmez.

## Kaynakça

- Picek ve ark. FungiTastic, CVPR Workshops, 2025. [Makale](https://openaccess.thecvf.com/content/CVPR2025W/FGVC/papers/Picek_FungiTastic_A_Multi-Modal_Dataset_and_Benchmark_for_Image_Categorization_CVPRW_2025_paper.pdf)
- Picek ve ark. Danish Fungi 2020, WACV, 2022. [Makale](https://openaccess.thecvf.com/content/WACV2022/papers/Picek_Danish_Fungi_2020_-_Not_Just_Another_Image_Recognition_Dataset_WACV_2022_paper.pdf)
- iNaturalist Research-grade Observations, DOI 10.15468/ab3s5x. [GBIF veri kartı](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7)
- CDC, Amanita Species Mushroom Poisonings, MMWR. [Klinik bildirim](https://www.cdc.gov/mmwr/volumes/75/wr/mm7520a2.htm)
- Wennig ve ark. Mushroom Poisoning. [Klinik derleme](https://pmc.ncbi.nlm.nih.gov/articles/PMC7868946/)

## 14.933 fotoğraflık son deney

50 türün 10.453 eğitim, 2.240 doğrulama ve 2.240 test görüntüsü kullanıldı.
MobileNetV2 tabanı sabit tutuldu. 64.050 ağırlık parametresi içeren başlık
eğitildi. En iyi doğrulama kaybı ilk turda görüldü. Dört tur iyileşme
olmadığı için 5. turda durdu. Testte 1.289 ilk aday isabeti (%57,54),
1.795 ilk üç isabeti (%80,13), %57,57 dengeli doğruluk ve %57,14 macro F1
elde edildi. Toplu okuma ve çıkarım süresi görüntü başına 10,64 ms.

FungiTastic Mini ortak tür testinde yakın kopya adayı elendikten sonra
191 farklı gözlem kullanıldı. İlk aday 70, ilk üç aday 111 gözlemde
doğruydu. Eğitim dışındaki 64 türden 120 fotoğrafın 50'sinde uyarı
çıktı. Mantar dışı 30 görüntünün 11'inde uyarı çıktı. Bu sonuçlar
tür tahmini ve tüketim güvenliği arasında ayrım yapılmasını gerektirir.

[İç test ve veri özeti](large_summary.json) · [FungiTastic testi](large_fungitastic_test.json)

## Açıklanabilirlik

Analiz ekranında isteğe bağlı Grad-CAM bulunur. Isı haritası seçili modelin
ilk adayına ait pozitif skor katkısının uzamsal dağılımını gösterir.
MobileNetV2'nin son 5×5 özellik haritası kullanıldığı için görüntüye
büyütülen sonuç kabadır. Yerel örnekte etiket Amanita citrina iken modelin
ilk adayı Pluteus cervinus oldu. Bu yanlış tahminde de ısı haritası üretildi.
Harita tür doğruluğunu veya segmentasyon kalitesini doğrulamak için
kullanılamaz.
