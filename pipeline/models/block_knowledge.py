from dataclasses import dataclass, field


@dataclass
class BlockKnowledge:
    """
    Enriched information derived from a single layout block.

    This object is immutable knowledge about the block
    and is reused by the graph, article assembly,
    Gemini metadata generation, and search.
    """

    block_id: int

    # OCR
    text: str = ""
    confidence: float = 0.0
    language: str = ""

    # Sentence features
    first_sentence: str = ""
    last_sentence: str = ""

    # NLP
    entities: list = field(default_factory=list)
    keywords: list = field(default_factory=list)

    # Classification
    title_probability: float = 0.0
    caption_probability: float = 0.0

    # Semantic representation
    embedding: list[float] = field(default_factory=list)