"""MantarSafe pilotunun yerel Streamlit arayüzü."""
import json
import hashlib
import os
from pathlib import Path

os.environ['KERAS_HOME'] = str(Path('.efficient51/keras').resolve())
import pandas as pd
import streamlit as st
from PIL import Image

from safety import outside_classes
from model import load_efficient_model, scores_efficient, load_fungi_b3, scores_fungi_b3
from preprocessing import histogram, laboratory, read_rgb

st.set_page_config(page_title='MantarSafe', page_icon='🍄', layout='wide')
st.title('MantarSafe')
st.caption('Dijital Görüntü Çözümleme · Akademik pilot')
page = st.sidebar.radio('Bölümler', ['Ana Sayfa', 'Mantar Analizi',
    'Görüntü İşleme Laboratuvarı', 'Model Performansı', 'Mantar Kütüphanesi', 'Proje Hakkında'])


@st.cache_resource
def efficient_model(folder, weight_stamp):
    return load_efficient_model(folder)


@st.cache_resource
def fungi_b3_model(folder, weight_stamp):
    return load_fungi_b3(folder)


def input_image(camera=False, experiment=Path('.')):
    manifest = experiment / 'data/manifests/split.csv'
    options = ['Dosya', 'Kamera'] if camera else ['Dosya']
    if manifest.is_file():
        options.append('Yerel pilot örneği')
    mode = st.radio('Görsel kaynağı', options, horizontal=True)
    if mode == 'Yerel pilot örneği':
        rows = pd.read_csv(manifest).query("split == 'test'").sort_values('species')
        paths = {row.species: experiment / row.path
                 for row in rows.groupby('species').first().reset_index().itertuples()
                 if (experiment / row.path).is_file()}
        if not paths:
            st.info('Yerel test fotoğrafları bulunamadı.')
            return None
        label = st.selectbox('Etiketi bilinen test örneği', list(paths))
        file = paths[label]
    elif mode == 'Kamera':
        file = st.camera_input('Fotoğraf çek')
    else:
        file = st.file_uploader('JPEG veya PNG yükle', type=['jpg', 'jpeg', 'png'])
    if file is None:
        return None
    try:
        return read_rgb(file)
    except (ValueError, OSError, Image.DecompressionBombError):
        st.error('Görüntü açılamadı. Kısa kenarı en az 128 piksel olan bir JPEG veya PNG kullanın.')
        return None


if page == 'Ana Sayfa':
    st.header('Fotoğraftan mantar türü sınıflandırma')
    st.write('Yerel analizde 51 tür için mantar fotoğraflarıyla önceden eğitilmiş deneysel model kullanılır.')
    st.warning('Fotoğraftan tüketim güvenliği doğrulanamaz. Zehirlenme şüphesinde acil sağlık desteğine başvurun.')
elif page == 'Mantar Analizi':
    st.header(page)
    st.warning('Bu sonuçla mantar yenmez. Model zehirli mantarı başka bir tür olarak da sıralayabilir. Tür teşhisi için uzman incelemesi gerekir.')
    experiment = model_folder = Path('.fungib351')
    required = [model_folder / name for name in ('model/pytorch_model.bin', 'head.npz', 'classes.json')]
    required += [Path('.efficient51') / name for name in ('keras/models/efficientnetb0_notop.h5', 'head.npz', 'classes.json')]
    if not all(path.is_file() for path in required):
        st.error('Güncel model veya ikinci görüş ağırlıkları eksik.')
        st.stop()
    classes_file = model_folder / 'classes.json'
    supported = json.loads(classes_file.read_text()) if classes_file.is_file() else []
    with st.expander(f'Modelin eğitimde gördüğü türler · {len(supported)}'):
        st.write(', '.join(supported) if supported else 'Sınıf dosyası eksik.')
    suspected = st.text_input('Kontrol etmek istediğiniz tür adı (isteğe bağlı)',
                              placeholder='Örnek · Lobster mushroom')
    outside = outside_classes(suspected, supported)
    if outside:
        st.warning(f'{outside} seçili modelin eğitim listesinde yok. Bu tür için fotoğraf tahmini gösterilmez.')
    rgb = input_image(camera=True, experiment=Path('.general51'))
    if rgb is not None and not outside:
        st.image(rgb, caption='Seçilen görüntü', width='stretch')
        image_key = hashlib.sha256(rgb.tobytes()).hexdigest()
        result_key = (str(experiment), image_key)
        if st.button('Pilot modeli çalıştır', type='primary'):
            st.session_state['analysis_result_key'] = result_key
        if st.session_state.get('analysis_result_key') == result_key:
            try:
                weights_file = model_folder / 'head.npz'
                model = fungi_b3_model(model_folder, weights_file.stat().st_mtime_ns)
                predictions = scores_fungi_b3(rgb, model)
                previous = efficient_model(Path('.efficient51'), Path('.efficient51/head.npz').stat().st_mtime_ns)
                second_opinion = scores_efficient(rgb, previous)
            except (FileNotFoundError, ValueError, OSError) as error:
                st.error(str(error))
            else:
                if second_opinion[0][0] != predictions[0][0]:
                    st.warning('Deneysel ağ ile önceki ağ farklı türleri öne çıkarıyor. Bu fotoğrafta sonuç özellikle belirsiz.')
                st.caption('Deneysel ağın 2025–2026 tarihli sekiz tür testinde 564/638 ilk adayı doğruydu. Diğer türler ve gerçek saha koşulları için bu oran geçerli olmayabilir.')
                st.warning('Tür doğrulanamadı. Model yalnızca eğitim listesindeki türleri sıralar. '
                           'Fotoğraf farklı bir türe ait olabilir.')
                with st.expander('Teknik inceleme · Modelin sınıf skorları'):
                    st.caption('Bu değerler yalnızca eğitimdeki sınıflar arasındaki göreli skorlardır. '
                               'Bir türün doğrulanma olasılığı olarak yorumlanamaz.')
                    st.dataframe(pd.DataFrame(predictions, columns=['Eğitim sınıfı', 'Göreli skor']),
                                 hide_index=True)
                records = json.loads(Path('data/species_info.json').read_text())
                candidates = {name for name, _ in predictions}
                for row in records:
                    if row['scientific_name'] in candidates and row['known_toxicity'] == 'Zehirli':
                        st.error(f"{row['scientific_name']} olası adaylar arasında. {row['known_risk_notes']}")
                        st.link_button(row['toxicity_source_name'], row['toxicity_source_url'])
elif page == 'Görüntü İşleme Laboratuvarı':
    st.header(page)
    rgb = input_image()
    if rgb is not None:
        threshold = st.slider('Sabit eşik', 0, 255, 127)
        block = st.slider('Yerel pencere', 3, 51, 21, step=2)
        bias = st.slider('Yerel eşik düzeltmesi', -20, 20, 5)
        outputs = laboratory(rgb, threshold, block, bias)
        method = st.selectbox('Yöntem', list(outputs), index=5)
        left, right = st.columns(2)
        left.image(rgb, caption='Orijinal', width='stretch')
        right.image(outputs[method], caption=method, width='stretch')
        st.line_chart(pd.DataFrame(histogram(rgb).T, columns=['Kırmızı', 'Yeşil', 'Mavi']))
        st.caption('Eşikleme arka planı ve mantarı aynı bölgeye atayabilir. Renkli RGB görüntü model girdisi olarak korunur.')
    mask_report = Path('docs/threshold_masks.json')
    if mask_report.is_file():
        measured = json.loads(mask_report.read_text())
        st.subheader(f"Referans maske karşılaştırması · {measured['n']} gözlem")
        st.bar_chart(pd.Series(measured['mean_iou'], name='Ortalama IoU'))
        st.caption('IoU, eşik maskesinin FungiTastic referans maskesiyle kesişim alanının birleşim alanına oranıdır.')

elif page == 'Model Performansı':
    st.header(page)
    st.subheader('EfficientNetB3 · 51 tür')
    # Önceden kaydedilmiş değerlendirme sonuçları; canlı test değildir.
    tests = [('İç test', 2058, 2240), ('FungiTastic', 168, 191),
             ('Galeri testi', 89, 100)]
    for column, (name, correct, total) in zip(st.columns(3), tests):
        column.metric(name, f'{correct / total:.2%}', f'{correct}/{total}', delta_color='off')
    st.caption('Kaynak: .fungib351/evaluation.json. Test kümeleri farklıdır.')
    st.subheader('İkinci görüş ve güvenlik')
    st.write('EfficientNetB0, ana modelin ilk adayını karşılaştırmak için kullanılır.')
    st.write('Kayıtlı iki model değerlendirmesinde eğitim dışı 120 örneğin 87’si uyarı aldı.')
    st.warning('Kayıtlı ortak iç testte bir zehirli mantar yanlış ve uyarısız sınıflandırıldı. '
               'Bu sonuçlar tüketim güvenliğini kanıtlamaz.')
    st.caption('Kaynak: .fungib351/consensus_result.json. Mevcut arayüzde yeniden ölçülmedi.')

elif page == 'Mantar Kütüphanesi':
    st.header(page)
    search = st.text_input('Bilimsel ad veya familya ara').casefold()
    records = json.loads(Path('data/species_info.json').read_text())
    family = st.selectbox('Familya', ['Tümü', *sorted({r['family'] for r in records})])
    for row in records:
        name = row['scientific_name']
        if search not in f"{name} {row['family']}".casefold():
            continue
        if family != 'Tümü' and family != row['family']:
            continue
        with st.expander(name):
            st.write(f"Familya · {row['family']}")
            st.write(f"Zehirlilik bilgisi · {row['known_toxicity']}")
            st.write(row['known_risk_notes'])
            st.link_button(row['source_name'], row['source_url'])
            if 'toxicity_source_url' in row:
                st.link_button(row['toxicity_source_name'], row['toxicity_source_url'])
else:
    st.header(page)
    st.markdown(Path('docs/PROJECT_REPORT.md').read_text())
