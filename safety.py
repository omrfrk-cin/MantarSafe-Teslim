"""Elle belirtilen tür adını seçili modelin sınıf listesiyle karşılaştır."""
LOBSTER = 'Hypomyces lactifluorum'
ALIASES = {'lobster mushroom': LOBSTER, 'lobster mantarı': LOBSTER,
           'lobster': LOBSTER, 'ıstakoz mantarı': LOBSTER}


def outside_classes(name, labels):
    normalized = ' '.join(name.casefold().split())
    candidate = ALIASES.get(normalized, normalized)
    if candidate and candidate.casefold() not in {label.casefold() for label in labels}:
        return candidate
    return None
