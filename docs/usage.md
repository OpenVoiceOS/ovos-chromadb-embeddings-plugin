# Use from Python
<!-- agent-hint
covers: how to load the store, use collections, add, read, query and delete vectors, and the method signatures
source: ovos_chromadb_embeddings/__init__.py, test/test_chromadb.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows each task with `ChromaEmbeddingsDB` and lists its methods.

## Make a store

Import the class, and give it a `config` dict.
The [configuration page](configuration.md) lists the keys.

```python
import tempfile

import numpy as np
from ovos_chromadb_embeddings import ChromaEmbeddingsDB

db = ChromaEmbeddingsDB(config={"path": tempfile.mkdtemp()})
```

As an alternative, load the class by its entry point name through `ovos-plugin-manager`.

```python
from ovos_plugin_manager.embeddings import load_embeddings_db_plugin

store_class = load_embeddings_db_plugin("ovos-chromadb-embeddings-plugin")
db = store_class(config={"path": "/tmp/chroma-demo"})
```

`load_embeddings_db_plugin` returns `None` when it does not find the plugin.

## Collections

A collection is a separate set of vectors with its own distance metric.
The plugin creates only the default collection at start.
Create each other collection before you use it.
`get_collection` and the methods for vectors raise `ValueError` when the collection does not exist.

```python
db.create_collection("faces")
db.create_collection("voices", metadata={"hnsw:space": "l2"})

for collection in db.list_collections():
    print(collection.name)

faces = db.get_collection("faces")
db.delete_collection("faces")
```

`create_collection` returns the collection, and it also does so when the collection exists.
If you delete the default collection, a call without `collection_name` raises `ValueError` until you create it again.

## Add vectors

A vector is a `numpy.ndarray` or a list of numbers.
Each vector has a key.
If the key exists in the collection, the new vector replaces the old one.

```python
vector = np.array([0.1, 0.2, 0.3, 0.4], dtype=np.float32)

db.add_embeddings("user:42", vector, metadata={"name": "Alice"})
db.add_embeddings("speaker:7", vector, collection_name="voices")

db.add_embeddings_batch(
    ["item:1", "item:2"],
    [vector, vector * 2],
    metadata=[{"tag": "a"}, {"tag": "b"}],
)
```

ChromaDB requires that all vectors of one collection have the same length.
ChromaDB also limits the types of the metadata values.

## Read vectors

```python
embedding = db.get_embeddings("user:42")
embedding, metadata = db.get_embeddings("user:42", return_metadata=True)

for key, embedding, metadata in db.get_embeddings_batch(["item:1", "item:2"], return_metadata=True):
    print(key, embedding.shape, metadata)
```

`get_embeddings` returns a `numpy.ndarray`.
For a key that does not exist, it returns `None`, or `(None, None)` with `return_metadata=True`.

`get_embeddings_batch` returns one tuple for each key that it finds, and it leaves out a missing key.
Read the key from each tuple, and do not assume the order of your list.

## Query

`query` finds the vectors that are nearest to your vector.

```python
query_vector = np.array([0.12, 0.22, 0.31, 0.41], dtype=np.float32)

for key, distance in db.query(query_vector, top_k=5):
    print(key, distance)

for key, distance, metadata in db.query(query_vector, top_k=5, return_metadata=True):
    print(key, distance, metadata)
```

A lower distance is a closer match.
The value depends on the [distance metric](configuration.md#distance-metric) of the collection.

## Delete and count

```python
db.delete_embeddings("user:42")
db.delete_embeddings_batch(["item:1", "item:2"])

print(db.count_embeddings_in_collection())
print(db.count_embeddings_in_collection("voices"))
```

## Methods

| Method | Effect |
| :--- | :--- |
| `create_collection(name, metadata=None)` | Create a collection, or get it when it exists. |
| `get_collection(name)` | Get a collection. |
| `delete_collection(name)` | Delete a collection. |
| `list_collections()` | List the collections. |
| `add_embeddings(key, embedding, metadata=None, collection_name=None)` | Add or replace one vector, and return it. |
| `add_embeddings_batch(keys, embeddings, metadata=None, collection_name=None)` | Add or replace many vectors. |
| `get_embeddings(key, collection_name=None, return_metadata=False)` | Read one vector. |
| `get_embeddings_batch(keys, collection_name=None, return_metadata=False)` | Read many vectors. |
| `delete_embeddings(key, collection_name=None)` | Delete one vector. |
| `delete_embeddings_batch(keys, collection_name=None)` | Delete many vectors. |
| `query(embeddings, top_k=5, return_metadata=False, collection_name=None)` | Find the nearest vectors. |
| `count_embeddings_in_collection(collection_name=None)` | Count the vectors of a collection. |

## Example scripts

| Script | What it shows |
| :--- | :--- |
| [quickstart.py](../examples/quickstart.py) | add vectors to a temporary store and query them |
| [collections.py](../examples/collections.py) | two collections with different metrics |
| [remote_server.py](../examples/remote_server.py) | server mode, with the `CHROMA_HOST` and `CHROMA_PORT` variables of the script |

---
[← Configuration](configuration.md) · [Home](index.md)
