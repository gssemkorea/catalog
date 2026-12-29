import re


def test_default_view_is_set_before_any_card_is_painted(client):
    """CSS hides .v-shape unless body.shape is set, so the class must not wait for catalog.js."""
    html = client.get("/").get_data(as_text=True)
    assert '<body class="shape">' in html
    assert html.index("osteofit.view") < html.index('class="top"')


def test_known_misspellings_are_gone_from_visible_text(client):
    html = client.get("/").get_data(as_text=True)
    text = re.sub(r"window\.CAT=.*?</script>", "", html, flags=re.S)
    text = re.sub(r'(?:src|srcset|data-img)="[^"]*"', "", text)
    found = re.findall(r"complation|calvanium|retactor", text, re.I)
    assert not found, found


def test_corrected_names_are_searchable(client):
    html = client.get("/").get_data(as_text=True)
    for term in ("compression plate 4 hole", "calvarium small", "cheek retractor"):
        assert re.search(rf'data-d="[^"]*{term}', html), term
