"""Manual smoke test that calls the configured embedding provider."""
from dotenv import load_dotenv


if __name__ == "__main__":
    load_dotenv()
    from app.utils.embedding_util import generate_embedding

    vector = generate_embedding("Show monthly sales")
    if not vector:
        raise SystemExit("Embedding failed. Check ALIYUN_EMBEDDING_API_KEY.")
    print(f"Embedding dimensions: {len(vector)}")
