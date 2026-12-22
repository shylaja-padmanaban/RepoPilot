
from collections import defaultdict
from pathlib import Path

from repopilot.change_detector import detect_changes
from repopilot.chunking import chunk_repository
from repopilot.embedding import generate_embeddings, load_embedding_model
from repopilot.embedding_cache import (
    load_cached_embeddings,
    save_cached_embeddings,
)
from repopilot.hash_store import (
    load_file_hashes,
    save_file_hashes,
)
from repopilot.pipeline import ask_repository
from repopilot.vector_store import (
    create_vector_index,
    load_vector_store,
    save_vector_store,
)


class RepoPilotEngine:
    """Main engine that coordinates repository understanding."""

    def __init__(self, embedding_model=None):

        if embedding_model is None:
            embedding_model = load_embedding_model()

        self.embedding_model = embedding_model
        self.index = None
        self.metadata = []

    def index_repository(
        self,
        root_path: str | Path,
        storage_path: str | Path | None = None
    ) -> int:
        """Index a repository, reusing unchanged file embeddings."""

        chunks = chunk_repository(root_path)

        if not chunks:
            raise ValueError("No code chunks found in repository.")

        # Without persistent storage, perform a normal full indexing.
        if storage_path is None:
            embedded_chunks = generate_embeddings(
                chunks,
                self.embedding_model
            )

        else:
            storage_path = Path(storage_path)

            previous_hashes = load_file_hashes(storage_path)

            changes = detect_changes(
                root_path,
                previous_hashes
            )

            current_hashes = changes["current_hashes"]

            # Group code chunks by their source file.
            chunks_by_file = defaultdict(list)

            for chunk in chunks:
                chunks_by_file[chunk["file"]].append(chunk)

            embedded_chunks = []

            # Process every currently existing Python file.
            for file_path, file_hash in current_hashes.items():

                file_chunks = chunks_by_file.get(file_path, [])

                # Remove stale cache if the file has no code chunks.
                if not file_chunks:
                    save_cached_embeddings(
                        file_path,
                        [],
                        storage_path
                    )
                    continue

                unchanged = (
                    previous_hashes.get(file_path) == file_hash
                )

                cached = []

                if unchanged:
                    cached = load_cached_embeddings(
                        file_path,
                        storage_path
                    )

                if cached:
                    # Reuse previously generated embeddings.
                    embedded_chunks.extend(cached)

                else:
                    # Generate embeddings for new or changed files.
                    new_embeddings = generate_embeddings(
                        file_chunks,
                        self.embedding_model
                    )

                    save_cached_embeddings(
                        file_path,
                        new_embeddings,
                        storage_path
                    )

                    embedded_chunks.extend(new_embeddings)

            # Remove cache entries belonging to deleted files.
            for file_path in changes["deleted"]:
                save_cached_embeddings(
                    file_path,
                    [],
                    storage_path
                )

            if not embedded_chunks:
                raise ValueError("No code chunks found in repository.")

        self.index, self.metadata = create_vector_index(
            embedded_chunks
        )

        # Save hashes only after successful index creation.
        if storage_path is not None:
            save_file_hashes(
                current_hashes,
                storage_path
            )

        return len(self.metadata)

    def save_index(self, storage_path: str | Path) -> None:
        """Save the repository index to disk."""

        if self.index is None:
            raise RuntimeError("No repository index available.")

        save_vector_store(
            index=self.index,
            metadata=self.metadata,
            storage_path=storage_path
        )

    def load_index(self, storage_path: str | Path) -> None:
        """Load a previously saved repository index."""

        self.index, self.metadata = load_vector_store(storage_path)

    def ask(self, query: str, client=None, top_k: int = 5) -> str:
        """Answer questions about the indexed repository."""

        if self.index is None:
            raise RuntimeError(
                "Repository has not been indexed yet."
            )

        return ask_repository(
            query=query,
            embedding_model=self.embedding_model,
            index=self.index,
            metadata=self.metadata,
            client=client,
            top_k=top_k
        )
