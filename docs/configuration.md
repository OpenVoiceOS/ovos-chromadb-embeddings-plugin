# Configuration
<!-- agent-hint
covers: the config keys, local and server mode, the distance metric, and the components that pass the config
source: ovos_chromadb_embeddings/__init__.py, examples/remote_server.py
generated: no
verify: python3 docs/check_examples.py
see: usage.md
-->

This page tells you how to use a local database or a ChromaDB server, and how to set the distance metric.
It also lists OpenVoiceOS components that load the store.

## Config keys

You give the `config` dict to `ChromaEmbeddingsDB(config=...)`.
The plugin ignores all other keys.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `path` | `"./chromadb_storage"` | The directory of the local database. |
| `host` | none | The host of a ChromaDB server. The presence of this key selects server mode. |
| `port` | `8000` | The port of the server, in server mode only. |
| `default_collection_name` | `"embeddings"` | The collection that the plugin creates at start. |

## Local mode

The plugin uses local mode when the dict has no `host` key.
ChromaDB keeps the data in the `path` directory, so the data stays after a restart.

```python
from ovos_chromadb_embeddings import ChromaEmbeddingsDB

db = ChromaEmbeddingsDB(config={
    "path": "/home/ovos/.local/share/ovos/chromadb",
    "default_collection_name": "memories",
})
```

The plugin gives `path` to ChromaDB as it is, and it does not expand `~`.
Use an absolute path, because a relative path starts at the working directory of the process.

In local mode, the plugin sets the ChromaDB option `anonymized_telemetry` to `False`.

## Server mode

The plugin uses server mode when the dict has a `host` key.

```python
from ovos_chromadb_embeddings import ChromaEmbeddingsDB

db = ChromaEmbeddingsDB(config={
    "host": "192.168.1.10",
    "port": 8000,
    "default_collection_name": "shared_embeddings",
})
```

The server must answer when you make the object, because the plugin creates the default collection at that time.

The plugin gives `host` and `port` to the ChromaDB HTTP client with `ssl=False`.
When `host` is a host name or an IP address, the client connects with plain HTTP.

`host` can also be a full URL, such as `https://chroma.example.com`.
ChromaDB then uses the scheme of the URL and ignores `port`.
If the server does not listen on the standard port of that scheme, put the port in the URL.

The `config` dict has no separate key for TLS, and it has no key for authentication.
The plugin uses the default tenant and the default database of ChromaDB.

The `chromadb` package has a command that starts a server.

```bash
uv pip install chromadb
chroma run --host 0.0.0.0 --port 8000 --path /data/chroma
```

This command listens on all network interfaces.
Use it only on a network that you trust.

## Distance metric

Each collection has one distance metric, which the `hnsw:space` key of the collection metadata sets.
The plugin uses `cosine` when the metadata has no `hnsw:space`.

`hnsw:space` is not a key of the `config` dict.
The plugin creates the default collection with `cosine`.
To use a different metric, create a collection with that metadata, and give its name as `collection_name`.

```python
db.create_collection("voices", metadata={"hnsw:space": "l2"})
```

ChromaDB defines the accepted values, for example `cosine`, `l2` and `ip`.
Set the metric when you create the collection.

## Components that load the store

### Persona memory

The `ovos-memory-plugin-local-rag` plugin of [ovos-memory-plugins](https://github.com/OpenVoiceOS/ovos-memory-plugins) loads this store by default.
It gives the `embeddings_db_config` dict of its own config to the store as `config`.
It keeps its documents in the collection that its `collection` key names, and the default name is `ovos_local_rag`.
The [README](../README.md#configuration) shows the persona block.

### Persona server

The Vector Stores endpoints of [ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) use this store by default.
Each vector store is one collection.
These endpoints are in prereleases.

```bash
uv pip install --prerelease=allow 'ovos-persona-server[rag]' \
  ovos-gguf-plugin ovos-chromadb-embeddings-plugin
```

The server reads two environment variables for the store.

| Variable | Default | Effect on the store |
| :--- | :--- | :--- |
| `EMBEDDINGS_DB_PLUGIN` | `ovos-chromadb-embeddings-plugin` | The entry point name of the store. |
| `FILE_STORAGE_PATH` | `~/.cache/ovos-persona-server/files` | The server sets `path` to the `embeddings_db` directory below this one. |

The server gives no `host` key, so the store runs in local mode.

---
[Home](index.md) · [Use from Python →](usage.md)
