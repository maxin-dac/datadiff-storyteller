"""DataDiff Storyteller - app-specific i18n helpers.

Session language, category labels and FR/EN narration templates (each nar_*
function returns (title, narrative, recommendation)). Plain translations live
in i18n/fr.json + i18n/en.json and are served by i18n.catalog (suite-shared
loader — byte-identical across the four apps of the Data Suite).
"""
from __future__ import annotations

from typing import Any, Optional  # noqa: F401  (used by narration signatures)

try:
    import streamlit as _st
except Exception:
    _st = None

from i18n.catalog import DEFAULT_LANG, LANGS, t  # noqa: F401  (t re-exported)


def _session_lang() -> str:
    if _st is None:
        return DEFAULT_LANG
    try:
        value = _st.session_state.get("lang", DEFAULT_LANG)
    except Exception:
        value = DEFAULT_LANG
    return value if value in LANGS else DEFAULT_LANG


def get_lang() -> str:
    return _session_lang()


def category_label(category: str, lang: Optional[str] = None) -> str:
    return t(f"cat_{category}", lang=lang)


# ---------------------------------------------------------------------------
# Narration templates (FR / EN). Each returns (title, narrative, recommendation).
# ---------------------------------------------------------------------------
def _pct(value, lang):
    if value is None:
        return "n/a"
    return f"{value:.1%}" if lang == "fr" else f"{value:.1%}"


def _fnum(value, digits=2):
    if value is None:
        return "n/a"
    return f"{value:.{digits}f}"


def nar_volume(lang, rows_b, rows_c, delta_rows, delta_pct):
    if lang == "fr":
        direction = "augmenté" if delta_rows > 0 else "diminué" if delta_rows < 0 else "resté stable"
        narrative = (
            f"Le volume de lignes est {direction} de {abs(delta_rows):,} lignes, "
            f"passant de {rows_b:,} à {rows_c:,} ({_pct(delta_pct, lang)})."
        ).replace(",", " ")
        title = "Évolution du volume de lignes"
        reco = (
            "Vérifier si le changement de volume est attendu "
            "(nouvelle période, nouveau périmètre, filtrage, duplication)."
        )
    else:
        direction = "increased" if delta_rows > 0 else "decreased" if delta_rows < 0 else "stayed stable"
        narrative = (
            f"The row volume {direction} by {abs(delta_rows):,} rows, "
            f"going from {rows_b:,} to {rows_c:,} ({_pct(delta_pct, lang)})."
        )
        title = "Row volume change"
        reco = "Check whether the volume change is expected (new period, new scope, filtering, duplication)."
    return title, narrative, reco


def nar_schema_added(lang, column):
    if lang == "fr":
        return (
            f"Colonne ajoutée : {column}",
            f"La colonne {column} est présente uniquement dans la seconde version.",
            "Vérifier si cette colonne doit être intégrée aux modèles aval, aux rapports ou aux tests de qualité.",
        )
    return (
        f"Added column: {column}",
        f"The column {column} is present only in the second version.",
        "Check whether this column should be integrated into downstream models, reports or quality tests.",
    )


def nar_schema_removed(lang, column):
    if lang == "fr":
        return (
            f"Colonne supprimée : {column}",
            f"La colonne {column} était présente dans la première version mais absente de la seconde.",
            "Confirmer que la suppression est intentionnelle et qu'aucune dépendance aval ne casse.",
        )
    return (
        f"Removed column: {column}",
        f"The column {column} was present in the first version but missing in the second.",
        "Confirm the removal is intentional and that no downstream dependency breaks.",
    )


def nar_schema_renamed(lang, b, c, confidence):
    if lang == "fr":
        return (
            f"Colonne possiblement renommée : {b} -> {c}",
            f"La colonne {b} semble avoir été renommée en {c}. Le score de correspondance est de {confidence:.2f}.",
            "Valider le renommage avec le producteur du dataset et mettre à jour les requêtes ou pipelines dépendants.",
        )
    return (
        f"Possible renamed column: {b} -> {c}",
        f"The column {b} seems to have been renamed to {c}. The match score is {confidence:.2f}.",
        "Validate the rename with the dataset producer and update dependent queries or pipelines.",
    )


def nar_schema_type(lang, b, c, dtype_b, dtype_c, interpretation):
    if lang == "fr":
        return (
            f"Type modifié sur {c}",
            (
                f"La colonne {b} avait le type {dtype_b} dans la première version, alors que {c} "
                f"a le type {dtype_c} dans la seconde. Il s'agit d'un {interpretation}."
            ),
            "Vérifier les conversions implicites, notamment sur les identifiants, montants, dates et téléphones.",
        )
    return (
        f"Modified type on {c}",
        (
            f"The column {b} had type {dtype_b} in the first version, while {c} "
            f"has type {dtype_c} in the second. This is a {interpretation}."
        ),
        "Check implicit conversions, especially on identifiers, amounts, dates and phones.",
    )


def nar_schema_no_common(lang):
    if lang == "fr":
        return (
            "Aucune colonne commune détectée",
            (
                "Les deux datasets ne partagent aucune colonne après normalisation des noms. "
                "La comparaison de contenu est donc limitée au schéma et au volume."
            ),
            "Vérifier que les deux fichiers correspondent au même périmètre métier ou déclarer manuellement des correspondances de colonnes.",
        )
    return (
        "No common column detected",
        (
            "The two datasets share no column after name normalization. "
            "Content comparison is therefore limited to schema and volume."
        ),
        "Verify both files cover the same business scope or declare column mappings manually.",
    )


def nar_nulls(lang, column, rate_b, rate_c, delta, increasing):
    if lang == "fr":
        if increasing:
            title = f"Augmentation des valeurs manquantes sur {column}"
            narrative = (
                f"La colonne {column} a vu son taux de valeurs manquantes passer de "
                f"{_pct(rate_b, lang)} à {_pct(rate_c, lang)}, soit une hausse de {_pct(delta, lang)}."
            )
            reco = "Identifier la source d'alimentation de cette colonne et vérifier si un champ obligatoire est devenu optionnel."
        else:
            title = f"Diminution des valeurs manquantes sur {column}"
            narrative = (
                f"La colonne {column} a vu son taux de valeurs manquantes passer de "
                f"{_pct(rate_b, lang)} à {_pct(rate_c, lang)}, soit une amélioration de {_pct(abs(delta), lang)}."
            )
            reco = "Cette amélioration est positive, mais vérifier qu'elle ne résulte pas d'un remplacement par des valeurs par défaut non significatives."
    else:
        if increasing:
            title = f"Increase in missing values on {column}"
            narrative = (
                f"The column {column} saw its missing-value rate go from "
                f"{_pct(rate_b, lang)} to {_pct(rate_c, lang)}, an increase of {_pct(delta, lang)}."
            )
            reco = "Identify the source feeding this column and check whether a mandatory field became optional."
        else:
            title = f"Decrease in missing values on {column}"
            narrative = (
                f"The column {column} saw its missing-value rate go from "
                f"{_pct(rate_b, lang)} to {_pct(rate_c, lang)}, an improvement of {_pct(abs(delta), lang)}."
            )
            reco = "This improvement is positive, but check it does not result from replacement by non-meaningful default values."
    return title, narrative, reco


def nar_dist_numeric(lang, column, psi, med_b, med_c, mean_b, mean_c, strength):
    if lang == "fr":
        return (
            f"Changement de distribution numérique sur {column}",
            (
                f"La distribution numérique de {column} a changé. Le PSI est de {psi:.3f}, ce qui indique un déplacement {strength}. "
                f"La médiane passe de {_fnum(med_b)} à {_fnum(med_c)}. La moyenne passe de {_fnum(mean_b)} à {_fnum(mean_c)}."
            ),
            "Analyser si ce déplacement correspond à une évolution métier réelle ou à un problème d'extraction, de filtre ou d'encodage.",
        )
    return (
        f"Numeric distribution change on {column}",
        (
            f"The numeric distribution of {column} changed. The PSI is {psi:.3f}, indicating a {strength} shift. "
            f"The median moves from {_fnum(med_b)} to {_fnum(med_c)}. The mean moves from {_fnum(mean_b)} to {_fnum(mean_c)}."
        ),
        "Assess whether this shift reflects a real business evolution or an extraction, filter or encoding issue.",
    )


def nar_dist_categorical(lang, column, parts):
    joined = " ".join(parts)
    if lang == "fr":
        return (
            f"Changement de distribution catégorielle sur {column}",
            f"La distribution catégorielle de {column} a évolué. {joined}",
            "Vérifier si les nouvelles catégories sont autorisées par le référentiel métier et si les mappings aval les prennent en charge.",
        )
    return (
        f"Categorical distribution change on {column}",
        f"The categorical distribution of {column} evolved. {joined}",
        "Check whether new categories are allowed by the business reference and whether downstream mappings support them.",
    )


def nar_outliers(lang, column, count, lower, upper, rate_b, rate_c):
    if lang == "fr":
        return (
            f"Apparition de valeurs extrêmes sur {column}",
            (
                f"La colonne {column} contient {count} valeurs hors des bornes observées dans la première version "
                f"[{_fnum(lower)}, {_fnum(upper)}]. Le taux de valeurs extrêmes passe de {_pct(rate_b, lang)} à {_pct(rate_c, lang)}."
            ),
            "Contrôler les valeurs extrêmes nouvelles et déterminer si elles résultent d'une erreur de saisie, d'un problème d'unité ou d'une réelle évolution métier.",
        )
    return (
        f"Emergence of extreme values on {column}",
        (
            f"The column {column} contains {count} values outside the bounds observed in the first version "
            f"[{_fnum(lower)}, {_fnum(upper)}]. The extreme-value rate moves from {_pct(rate_b, lang)} to {_pct(rate_c, lang)}."
        ),
        "Control the new extreme values and determine whether they come from a typo, a unit issue or a real business evolution.",
    )


def nar_rule_age(lang, column, invalid_c, invalid_b, new_invalid):
    if lang == "fr":
        return (
            f"Valeurs d'âge invalides sur {column}",
            (
                f"La colonne {column} contient {invalid_c} valeurs hors plage [0, 120], contre {invalid_b} dans la première version. "
                f"Cela représente {new_invalid} valeurs invalides supplémentaires."
            ),
            "Ajouter une contrainte de plage sur l'âge et tracer la source des valeurs supérieures à 120 ou négatives.",
        )
    return (
        f"Invalid age values on {column}",
        (
            f"The column {column} contains {invalid_c} values outside the [0, 120] range, against {invalid_b} in the first version. "
            f"That is {new_invalid} additional invalid values."
        ),
        "Add a range constraint on age and trace the source of values above 120 or negative.",
    )


def nar_rule_email(lang, column, invalid_c, rate_c):
    if lang == "fr":
        return (
            f"Adresses email invalides sur {column}",
            f"La colonne {column} contient {invalid_c} valeurs sans symbole @, soit {_pct(rate_c, lang)} des emails non nuls.",
            "Mettre en place une validation de format email à l'ingestion et contrôler les sources de saisie manuelle.",
        )
    return (
        f"Invalid email addresses on {column}",
        f"The column {column} contains {invalid_c} values without an @ symbol, i.e. {_pct(rate_c, lang)} of non-null emails.",
        "Set up email format validation at ingestion and control manual entry sources.",
    )


def nar_rule_negative(lang, column, neg_c, neg_b):
    if lang == "fr":
        return (
            f"Valeurs négatives sur {column}",
            f"La colonne {column} contient {neg_c} valeurs négatives, contre {neg_b} dans la première version.",
            "Vérifier si les valeurs négatives sont autorisées (avoirs, remboursements) ou si elles indiquent une anomalie.",
        )
    return (
        f"Negative values on {column}",
        f"The column {column} contains {neg_c} negative values, against {neg_b} in the first version.",
        "Check whether negative values are allowed (credits, refunds) or indicate an anomaly.",
    )


def nar_dup_rows(lang, rate_b, rate_c, increasing):
    if lang == "fr":
        direction = "augmenté" if increasing else "diminué"
        return (
            "Évolution des doublons de lignes complètes",
            f"Le taux de doublons de lignes complètes a {direction}, passant de {_pct(rate_b, lang)} à {_pct(rate_c, lang)}.",
            "Vérifier les étapes d'append, les jointures et les exports partiels pouvant générer des lignes dupliquées.",
        )
    direction = "increased" if increasing else "decreased"
    return (
        "Full-row duplicate evolution",
        f"The full-row duplicate rate {direction}, going from {_pct(rate_b, lang)} to {_pct(rate_c, lang)}.",
        "Check append steps, joins and partial exports that may generate duplicated rows.",
    )


def nar_dup_key(lang, column, dup_b, dup_c, rate_b, rate_c):
    if lang == "fr":
        return (
            f"Doublons sur la clé {column}",
            (
                f"Le nombre de lignes dupliquées sur {column} est passé de {dup_b} à {dup_c}. "
                f"Le taux de doublons passe de {_pct(rate_b, lang)} à {_pct(rate_c, lang)}."
            ),
            "Contrôler l'unicité de cette clé avant agrégation, jointure ou chargement dans un data warehouse.",
        )
    return (
        f"Duplicates on key {column}",
        (
            f"The number of duplicated rows on {column} went from {dup_b} to {dup_c}. "
            f"The duplicate rate moves from {_pct(rate_b, lang)} to {_pct(rate_c, lang)}."
        ),
        "Control the uniqueness of this key before aggregation, join or loading into a data warehouse.",
    )


def nar_quality_all_null(lang, column, rate_c):
    if lang == "fr":
        return (
            f"Colonne devenue entièrement nulle : {column}",
            f"La colonne {column} est désormais quasiment entièrement nulle, avec un taux de valeurs manquantes de {_pct(rate_c, lang)}.",
            "Bloquer temporairement l'usage de cette colonne et investiguer l'étape d'extraction responsable.",
        )
    return (
        f"Column became entirely null: {column}",
        f"The column {column} is now almost entirely null, with a missing-value rate of {_pct(rate_c, lang)}.",
        "Temporarily block the use of this column and investigate the responsible extraction step.",
    )


def nar_quality_constant(lang, column, unique_b):
    if lang == "fr":
        return (
            f"Colonne devenue constante : {column}",
            f"La colonne {column} ne contient plus qu'une valeur unique principale, contre {unique_b} valeurs uniques auparavant.",
            "Vérifier si un filtre, une jointure ou une valeur par défaut a écrasé la variabilité attendue.",
        )
    return (
        f"Column became constant: {column}",
        f"The column {column} now holds a single main unique value, against {unique_b} unique values before.",
        "Check whether a filter, join or default value overwrote the expected variability.",
    )


def nar_quality_cardinality(lang, column, unique_b, unique_c):
    if lang == "fr":
        return (
            f"Forte baisse de cardinalité sur {column}",
            f"Le nombre de valeurs uniques de {column} est passé de {unique_b} à {unique_c}.",
            "Contrôler si cette réduction est liée à un filtrage métier ou à une perte de données.",
        )
    return (
        f"Strong cardinality drop on {column}",
        f"The number of unique values of {column} went from {unique_b} to {unique_c}.",
        "Check whether this reduction is due to business filtering or data loss.",
    )
