"""Give our own style files a link that changes when the file changes.

Phones keep a copy of stylesheets/extra.css. The link never changed, so after an
update they could keep showing the old design. "?v=<hash of the file>" makes the
browser fetch the new file as soon as it loads a new page.
"""
import hashlib
import pathlib


def on_config(config, **kwargs):
    docs = pathlib.Path(config["docs_dir"])
    out = []
    for path in config["extra_css"]:
        name = str(path).split("?")[0]
        f = docs / name
        if "://" not in name and f.is_file():
            name += "?v=" + hashlib.sha256(f.read_bytes()).hexdigest()[:10]
            out.append(name)
        else:
            out.append(path)
    config["extra_css"] = out
    return config
