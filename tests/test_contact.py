from digest import build, config


def test_contact_links_use_the_form_only_once_it_is_set_up():
    site = {"owner": {"contact_url": "https://fallback.example"}, "contact_form": {"access_key": ""}}
    assert build.contact_link(site, "../") == "https://fallback.example"
    site["contact_form"]["access_key"] = "k"
    assert build.contact_link(site, "../") == "../contact/index.html"


def test_contact_page_is_built_with_the_key(monkeypatch, tmp_path):
    site = config.load_site()
    site["contact_form"] = {"access_key": "test-key"}
    monkeypatch.setattr(config, "load_site", lambda: site)
    monkeypatch.setattr(build, "DIST_DIR", tmp_path / "dist")
    build.build_site()
    page = (tmp_path / "dist/contact/index.html").read_text(encoding="utf-8")
    assert 'value="test-key"' in page and "https://api.web3forms.com/submit" in page
    assert (tmp_path / "dist/contact/thanks/index.html").exists()
    assert "../contact/index.html" in (tmp_path / "dist/about/index.html").read_text(encoding="utf-8")
