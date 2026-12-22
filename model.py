"""Locally packaged EfficientNetB0 candidate for the 51-class analysis."""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

from preprocessing import center_crop, resize


def load_efficient_model(folder=Path('.efficient51')):
    folder = Path(folder)
    archive = folder / 'keras/models/efficientnetb0_notop.h5'
    head_file = folder / 'head.npz'
    labels_file = folder / 'classes.json'
    if any(not path.is_file() for path in (archive, head_file, labels_file)):
        raise FileNotFoundError('EfficientNet model dosyaları eksik.')
    os.environ['KERAS_HOME'] = str((folder / 'keras').resolve())
    import tensorflow as tf
    from keras.src.backend import config as keras_config

    # Keras bu dizini ilk importta önbelleğe alır; önce başka model açılmış olabilir.
    keras_config._KERAS_DIR = os.environ['KERAS_HOME']

    labels = json.loads(labels_file.read_text())
    base = tf.keras.applications.EfficientNetB0(
        include_top=False, weights='imagenet', input_shape=(160, 160, 3), pooling='avg')
    with np.load(head_file) as weights:
        saved = [weights[key] for key in weights.files]
    if len(saved) not in (2, 6):
        raise ValueError('EfficientNet sınıflandırma ağırlıkları geçersiz.')
    inputs = tf.keras.Input((1280,))
    linear = tf.keras.layers.Dense(len(labels), activation='softmax')(
        tf.keras.layers.Dropout(.2)(inputs))
    linear_head = tf.keras.Model(inputs, linear)
    linear_head.set_weights(saved[:2])
    if len(saved) == 2:
        head = linear_head
    elif len(saved) == 6:
        x = tf.keras.layers.Dropout(.25)(inputs)
        x = tf.keras.layers.Dense(256, activation='relu',
                                  kernel_regularizer=tf.keras.regularizers.l2(1e-4))(x)
        x = tf.keras.layers.Dropout(.35)(x)
        nonlinear = tf.keras.layers.Dense(len(labels), activation='softmax')(x)
        nonlinear_head = tf.keras.Model(inputs, nonlinear)
        nonlinear_head.set_weights(saved[2:])
        head = tf.keras.Model(inputs, .8 * linear + .2 * nonlinear)
    return base, head, labels


def scores_efficient(rgb, model):
    base, head, labels = model
    images = np.stack((resize(rgb), resize(center_crop(rgb)))).astype('float32')
    features = base(images, training=False)
    values = head(features, training=False).numpy().mean(0)
    if len(values) != len(labels) or not np.isfinite(values).all() or not np.isclose(values.sum(), 1):
        raise ValueError('Model skorları geçersiz.')
    order = np.argsort(-values)[:3]
    return [(labels[i], float(values[i])) for i in order]


def load_fungi_b3(folder=Path('.fungib351')):
    import timm
    import torch

    folder = Path(folder)
    checkpoint = folder / 'model/pytorch_model.bin'
    head_file = folder / 'head.npz'
    classes_file = folder / 'classes.json'
    if not all(path.is_file() for path in (checkpoint, head_file, classes_file)):
        raise FileNotFoundError('Mantar ön eğitimli model dosyaları eksik.')
    labels = json.loads(classes_file.read_text())
    backbone = timm.create_model('tf_efficientnet_b3.ap_in1k', pretrained=False,
                                 num_classes=2829)
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    backbone.load_state_dict(state, strict=True)
    backbone.reset_classifier(0)
    backbone.eval()
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    backbone.to(device)
    with np.load(head_file) as archive:
        kernel1, bias1, kernel2, bias2 = [archive[key] for key in archive.files]
    if kernel1.shape != (backbone.num_features, 512) or kernel2.shape != (512, len(labels)):
        raise ValueError('Mantar modelinin sınıf ağırlıkları uyumsuz.')
    return backbone, (kernel1, bias1, kernel2, bias2), labels, device


def scores_fungi_b3(rgb, model):
    import torch
    from torchvision import transforms

    backbone, (kernel1, bias1, kernel2, bias2), labels, device = model
    photo = Image.fromarray(rgb.astype('uint8'), 'RGB')
    transform = transforms.Compose([
        transforms.Resize((384, 384)), transforms.ToTensor(),
        transforms.Normalize((.5, .5, .5), (.5, .5, .5))])
    with torch.inference_mode():
        feature = backbone(transform(photo).unsqueeze(0).to(device)).cpu().numpy()[0]
    probabilities = probabilities_from_features(feature[None],
                                                (kernel1, bias1, kernel2, bias2))[0]
    if not np.isfinite(probabilities).all():
        raise ValueError('Model skorları geçersiz.')
    order = np.argsort(-probabilities)[:3]
    return [(labels[i], float(probabilities[i])) for i in order]


def probabilities_from_features(features, weights):
    kernel1, bias1, kernel2, bias2 = weights
    hidden = np.maximum(np.asarray(features, dtype='float32') @ kernel1 + bias1, 0)
    logits = hidden @ kernel2 + bias2
    shifted = logits - logits.max(axis=-1, keepdims=True)
    probabilities = np.exp(shifted)
    return probabilities / probabilities.sum(axis=-1, keepdims=True)
