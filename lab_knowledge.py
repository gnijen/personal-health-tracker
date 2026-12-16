# Short, general descriptions of common lab tests.
# Source: MedlinePlus Lab Tests (U.S. National Library of Medicine), https://medlineplus.gov/lab-tests/
# Ranges are NOT stored here: we use the reference range from the user's own lab report.

LAB_TESTS = {
    "vitamin d": {
        "aliases": ["25-hydroxy vitamin d", "vit d", "25(oh)d"],
        "measures": "the amount of vitamin D in the blood. Vitamin D helps the body absorb calcium and keep bones strong.",
        "low": "a low level can mean the body is not getting enough vitamin D from sunlight, food or supplements.",
        "high": "a high level is uncommon and is usually linked to taking too much vitamin D in supplements.",
    },
    "hba1c": {
        "aliases": ["a1c", "hemoglobin a1c", "glycated hemoglobin"],
        "measures": "the average blood sugar level over roughly the past two to three months.",
        "low": "a low result is uncommon and is usually not a concern on its own.",
        "high": "a high result means blood sugar has been higher than usual over the past few months.",
    },
    "glucose": {
        "aliases": ["fasting glucose", "blood sugar", "fasting blood sugar"],
        "measures": "the amount of sugar (glucose) in the blood, often measured after not eating.",
        "low": "a low level means blood sugar is lower than usual at the time of the test.",
        "high": "a high level means blood sugar is higher than usual at the time of the test.",
    },
    "ldl cholesterol": {
        "aliases": ["ldl", "ldl-c"],
        "measures": "LDL cholesterol, often called 'bad' cholesterol, which can build up in blood vessels.",
        "low": "a low LDL level is generally considered favorable.",
        "high": "a high LDL level is linked to a higher risk of heart disease over time.",
    },
    "hdl cholesterol": {
        "aliases": ["hdl", "hdl-c"],
        "measures": "HDL cholesterol, often called 'good' cholesterol, which helps remove other cholesterol from the blood.",
        "low": "a low HDL level is linked to a higher risk of heart disease.",
        "high": "a higher HDL level is generally considered favorable.",
    },
    "total cholesterol": {
        "aliases": ["cholesterol"],
        "measures": "the total amount of cholesterol in the blood.",
        "low": "a low total cholesterol is usually not a concern on its own.",
        "high": "a high total cholesterol can be linked to a higher risk of heart disease.",
    },
    "triglycerides": {
        "aliases": ["trig", "tg"],
        "measures": "triglycerides, a type of fat in the blood that the body uses for energy.",
        "low": "a low level is usually not a concern on its own.",
        "high": "a high level can be linked to a higher risk of heart disease.",
    },
    "tsh": {
        "aliases": ["thyroid stimulating hormone", "thyroid-stimulating hormone"],
        "measures": "a hormone that tells the thyroid gland how much thyroid hormone to make.",
        "low": "a low TSH can be a sign that the thyroid is more active than usual.",
        "high": "a high TSH can be a sign that the thyroid is less active than usual.",
    },
    "hemoglobin": {
        "aliases": ["hgb", "hb"],
        "measures": "hemoglobin, the protein in red blood cells that carries oxygen around the body.",
        "low": "a low level can be a sign of anemia, meaning fewer working red blood cells than usual.",
        "high": "a high level is less common and can have several causes.",
    },
    "vitamin b12": {
        "aliases": ["b12", "cobalamin"],
        "measures": "vitamin B12, which the body needs to make red blood cells and keep nerves healthy.",
        "low": "a low level can mean the body is not getting or absorbing enough B12.",
        "high": "a high level is uncommon and is often linked to supplements.",
    },
    "creatinine": {
        "aliases": ["serum creatinine"],
        "measures": "creatinine, a waste product from muscles that the kidneys filter out of the blood.",
        "low": "a low level is usually not a concern on its own.",
        "high": "a high level can be a sign that the kidneys are not filtering as well as usual.",
    },
    "ferritin": {
        "aliases": ["serum ferritin"],
        "measures": "ferritin, a protein that shows how much iron the body has stored.",
        "low": "a low level can mean the body's iron stores are low.",
        "high": "a high level can have several causes, including inflammation.",
    },
}


def find_test_info(test_name):
    """Return the knowledge entry for a test name, or None if we don't know the test."""
    name = test_name.strip().lower()
    for key, info in LAB_TESTS.items():
        if name == key or name in info["aliases"]:
            return info
    return None