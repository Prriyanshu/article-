import json
import sys
from pathlib import Path


def main():

    if len(sys.argv) != 2:
        print(
            "Usage:\n"
            "python check_gemini_blocks.py "
            "path/to/file.json"
        )
        sys.exit(1)

    path = Path(sys.argv[1])

    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as f:
        data = json.load(f)

    print()
    print("=" * 80)
    print("GEMINI BLOCK DIAGNOSTIC")
    print("=" * 80)

    blocks = data.get("blocks", [])
    articles = data.get("articles", [])

    print(f"Total blocks   : {len(blocks)}")
    print(f"Total articles : {len(articles)}")
    print()

    block_lookup = {
        block.get("id"): block
        for block in blocks
    }

    for article in articles:

        article_id = article.get(
            "article_id"
        )

        block_ids = article.get(
            "blocks",
            []
        )

        print()
        print("-" * 80)
        print(
            f"ARTICLE {article_id}"
        )
        print(
            f"Blocks: {block_ids}"
        )
        print("-" * 80)

        xs = []
        ys = []

        for block_id in block_ids:

            block = block_lookup.get(
                block_id
            )

            if block is None:
                print(
                    f"[MISSING] block {block_id}"
                )
                continue

            bbox = block.get(
                "bbox",
                {}
            )

            x1 = bbox.get("x1")
            y1 = bbox.get("y1")
            x2 = bbox.get("x2")
            y2 = bbox.get("y2")

            xs.extend(
                [
                    x1,
                    x2,
                ]
            )

            ys.extend(
                [
                    y1,
                    y2,
                ]
            )

            role = block.get(
                "role",
                block.get(
                    "class",
                    ""
                )
            )

            text = (
                block.get("text")
                or block.get("ocr_text")
                or ""
            )

            text = " ".join(
                str(text).split()
            )

            if len(text) > 100:
                text = text[:100] + "..."

            print()
            print(
                f"Block {block_id}"
            )

            print(
                f"  role : {role}"
            )

            print(
                f"  bbox : "
                f"({x1}, {y1}, "
                f"{x2}, {y2})"
            )

            print(
                f"  text : {text}"
            )

        valid_x = [
            x for x in xs
            if isinstance(
                x,
                (int, float)
            )
        ]

        valid_y = [
            y for y in ys
            if isinstance(
                y,
                (int, float)
            )
        ]

        if valid_x and valid_y:

            print()
            print(
                "CALCULATED ARTICLE BOUNDARY:"
            )

            print(
                f"  x1 = {min(valid_x)}"
            )

            print(
                f"  y1 = {min(valid_y)}"
            )

            print(
                f"  x2 = {max(valid_x)}"
            )

            print(
                f"  y2 = {max(valid_y)}"
            )

    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
