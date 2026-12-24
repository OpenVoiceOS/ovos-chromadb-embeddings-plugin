[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/OpenVoiceOS/ovos-chromadb-embeddings-plugin)

# ovos-chromadb-embeddings-plugin
<!-- agent-hint
covers: what the plugin does, how to install it, its entry point, its config keys and one example
source: ovos_chromadb_embeddings/__init__.py, pyproject.toml, examples/quickstart.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) plugin is a vector store on [ChromaDB](https://www.trychroma.com/).
It implements the `EmbeddingsDB` class of `ovos-plugin-manager`.
It stores and searches vectors, and it does not compute them.

A second component computes the vectors.
For text, an example is the `ovos-gguf-embeddings-plugin` entry point of [ovos-gguf-plugin](https://github.com/OpenVoiceOS/ovos-gguf-plugin).
For voices, an example is [ovos-voice-embeddings-plugin](https://github.com/OpenVoiceOS/ovos-voice-embeddings-plugin).

## Install

```bash
uv pip install --prerelease=allow ovos-chromadb-embeddings-plugin
```

The flag is necessary because the stable release 0.0.0 on PyPI does not have the `config` argument or the collections.
Install the package in the Python environment of the program that uses the store.

## Configuration

The plugin registers this entry point.

| Entry point group | Name | Class |
| :--- | :--- | :--- |
| `opm.embeddings` | `ovos-chromadb-embeddings-plugin` | `ovos_chromadb_embeddings:ChromaEmbeddingsDB` |

The plugin does not read `mycroft.conf`.
The program that loads the store gives it a `config` dict.

One such program is the persona memory plugin `ovos-memory-plugin-local-rag`.
In an [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) persona file, this block selects the store and sets its directory.
The persona file also needs its other keys, such as `handlers`.

```json
{
  "memory_module": "ovos-memory-plugin-local-rag",
  "ovos-memory-plugin-local-rag": {
    "embeddings_db_plugin": "ovos-chromadb-embeddings-plugin",
    "embeddings_db_config": {
      "path": "/home/ovos/.local/share/ovos/chromadb"
    }
  }
}
```

This memory setup is in prereleases of the two packages.

```bash
uv pip install --prerelease=allow ovos-persona 'ovos-memory-plugins[local-rag]'
```

The `config` dict has these keys.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `path` | `"./chromadb_storage"` | The directory of the local database. A relative path starts at the working directory of the process. |
| `host` | none | The host of a ChromaDB server. When the dict has this key, the plugin uses the server and ignores `path`. |
| `port` | `8000` | The port of the server. The plugin reads it only with `host`. |
| `default_collection_name` | `"embeddings"` | The collection that the plugin creates at start. A call without `collection_name` uses it. |

## Example

```python
import tempfile

import numpy as np
from ovos_chromadb_embeddings import ChromaEmbeddingsDB

with tempfile.TemporaryDirectory() as tmp:
    db = ChromaEmbeddingsDB(config={"path": tmp})

    db.add_embeddings("apple", np.array([0.9, 0.1, 0.0, 0.0], dtype=np.float32))
    db.add_embeddings("banana", np.array([0.0, 0.9, 0.1, 0.0], dtype=np.float32))
    db.add_embeddings("cherry", np.array([0.0, 0.0, 0.9, 0.1], dtype=np.float32))

    results = db.query(np.array([0.85, 0.15, 0.0, 0.0], dtype=np.float32), top_k=2)
    print(results[0][0])  # apple
```

`query` returns `(id, distance)` tuples.
A lower distance is a closer match.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configuration](docs/configuration.md) | local and server mode, the distance metric, and the OpenVoiceOS components that load the store |
| [Use from Python](docs/usage.md) | collections, add, read, query, delete, and the method list |
| [Technical manual](https://openvoiceos.github.io/beta-technical-manual/agent-plugins-reference/) | this plugin in the list of agent plugins |

## Credits

[TigreGótico](https://tigregotico.pt) originally developed this plugin for [OpenVoiceOS](https://openvoiceos.org),
sponsored by VisioLab. The [NGI0 Commons Fund](https://nlnet.nl/commonsfund) / [NLnet](https://nlnet.nl) funded the modernization.

<img src="https://github.com/user-attachments/assets/809588a2-32a2-406c-98c0-f88bf7753cb4" width="220" alt="VisioLab"/>

> This work was sponsored by VisioLab, part of [Royal Dutch Visio](https://visio.org/). Royal Dutch Visio is the test, education, and research center in the field of (innovative) assistive technology for blind and visually impaired people and professionals. We explore (new) technological developments such as Voice, VR and AI and make the knowledge and expertise we gain available to everyone.

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[MIT](LICENSE)
