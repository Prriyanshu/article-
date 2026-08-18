import json
import os
import time

from pathlib import Path

from dotenv import load_dotenv

from google import genai
from google.genai import types
from google.genai.errors import ServerError


class GeminiService:
    """
    Generic Gemini Service.

    Supports
    ----------
    • Page Analysis
    • Image Analysis
    • Newspaper Intelligence

    Model
    -----
    Gemini 3.7 Flash

    Thinking
    --------
    Low thinking level is used initially for faster
    newspaper processing.
    """

    # =========================================================
    # CONFIGURATION
    # =========================================================

    MODEL = "gemini-3.7-flash"

    THINKING_LEVEL = "low"

    MAX_RETRIES = 5

    # =========================================================
    # INITIALIZATION
    # =========================================================

    def __init__(self):

        # -----------------------------------------------------
        # Locate project .env
        # -----------------------------------------------------

        env_path = (
            Path(__file__).resolve().parents[2]
            / ".env"
        )

        load_dotenv(
            env_path
        )

        # -----------------------------------------------------
        # API KEY
        # -----------------------------------------------------

        api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        if not api_key:

            raise ValueError(
                f"GEMINI_API_KEY not found in {env_path}"
            )

        # -----------------------------------------------------
        # Gemini client
        # -----------------------------------------------------

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = self.MODEL

        print()
        print("=" * 60)
        print("GEMINI SERVICE INITIALIZED")
        print("=" * 60)
        print(
            f"Model          : {self.model}"
        )
        print(
            f"Thinking level  : {self.THINKING_LEVEL}"
        )
        print("=" * 60)

    # =========================================================
    # INTERNAL GEMINI REQUEST
    # =========================================================

    def _generate(
        self,
        contents,
        operation: str = "Gemini Request",
    ):
        """
        Send a request to Gemini with retry handling.

        Returns
        -------
        dict
            Parsed JSON response.
        """

        print()
        print("=" * 60)
        print(operation)
        print("=" * 60)

        for attempt in range(
            self.MAX_RETRIES
        ):

            try:

                # -------------------------------------------------
                # Gemini request
                # -------------------------------------------------

                start_time = (
                    time.perf_counter()
                )

                response = (
                    self.client.models.generate_content(

                        model=self.model,

                        contents=contents,

                        config=(
                            types.GenerateContentConfig(

                                # Force JSON output.
                                response_mime_type=(
                                    "application/json"
                                ),

                                # Gemini 3.x thinking.
                                thinking_config=(
                                    types.ThinkingConfig(
                                        thinking_level=(
                                            self.THINKING_LEVEL
                                        )
                                    )
                                ),

                            )
                        ),

                    )
                )

                elapsed = (
                    time.perf_counter()
                    - start_time
                )

                print()
                print(
                    f"Gemini API time: "
                    f"{elapsed:.2f} sec"
                )

                # -------------------------------------------------
                # Empty response protection
                # -------------------------------------------------

                if not response.text:

                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                # -------------------------------------------------
                # Parse JSON
                # -------------------------------------------------

                try:

                    parsed = json.loads(
                        response.text
                    )

                except json.JSONDecodeError as exc:

                    print()
                    print("=" * 60)
                    print("INVALID JSON RETURNED")
                    print("=" * 60)

                    print(
                        response.text
                    )

                    raise RuntimeError(
                        "Gemini returned invalid JSON."
                    ) from exc

                # -------------------------------------------------
                # Success
                # -------------------------------------------------

                print()
                print("=" * 60)
                print("GEMINI RESPONSE PARSED")
                print("=" * 60)

                return parsed

            # =====================================================
            # GEMINI SERVER ERROR
            # =====================================================

            except ServerError as exc:

                if (
                    attempt
                    == self.MAX_RETRIES - 1
                ):

                    print()
                    print("=" * 60)
                    print(
                        "GEMINI UNAVAILABLE"
                    )
                    print("=" * 60)

                    raise exc

                wait = (
                    2 ** attempt
                )

                print()
                print("=" * 60)
                print(
                    f"Gemini server error "
                    f"(503)."
                )
                print(
                    f"Retrying in "
                    f"{wait} seconds..."
                )
                print("=" * 60)

                time.sleep(
                    wait
                )

            # =====================================================
            # OTHER EXCEPTIONS
            # =====================================================

            except Exception as exc:

                print()
                print("=" * 60)
                print("GEMINI REQUEST FAILED")
                print("=" * 60)

                print(
                    f"Error: {exc}"
                )

                # Do not retry programming errors,
                # authentication errors, invalid model errors,
                # etc.

                raise

        raise RuntimeError(
            "Gemini request failed after "
            f"{self.MAX_RETRIES} attempts."
        )

    # =========================================================
    # PAGE ANALYSIS
    # =========================================================

    def analyze_page(
        self,
        image_path,
        json_path,
        prompt,
    ):
        """
        Analyze one newspaper page.

        Parameters
        ----------
        image_path:
            Path to newspaper page image.

        json_path:
            Path to page JSON containing
            YOLO/RapidOCR blocks.

        prompt:
            Gemini analysis prompt.

        Returns
        -------
        dict
            Gemini JSON response.
        """

        print()
        print("=" * 60)
        print("PAGE ANALYSIS")
        print("=" * 60)

        # -----------------------------------------------------
        # Load page JSON
        # -----------------------------------------------------

        with open(
            json_path,
            "r",
            encoding="utf-8",
        ) as f:

            page_json = json.load(
                f
            )

        # -----------------------------------------------------
        # Load page image
        # -----------------------------------------------------

        with open(
            image_path,
            "rb",
        ) as f:

            image_bytes = f.read()

        print(
            f"Image : {image_path}"
        )

        print(
            f"JSON  : {json_path}"
        )

        print(
            f"Blocks: "
            f"{len(page_json.get('blocks', []))}"
        )

        # -----------------------------------------------------
        # Build request
        # -----------------------------------------------------

        contents = [

            # Newspaper image.
            types.Part.from_bytes(

                data=image_bytes,

                mime_type="image/png",

            ),

            # Page layout JSON.
            json.dumps(

                page_json,

                ensure_ascii=False,

                separators=(
                    ",",
                    ":"
                ),

            ),

            # Instructions.
            prompt,

        ]

        # -----------------------------------------------------
        # Gemini
        # -----------------------------------------------------

        return self._generate(

            contents,

            operation=(
                "CALLING GEMINI PAGE ANALYSIS"
            ),

        )

    # =========================================================
    # IMAGE ANALYSIS
    # =========================================================

    def analyze_image(
        self,
        image_path,
        prompt,
    ):
        """
        Analyze a single image without page JSON.
        """

        print()
        print("=" * 60)
        print("IMAGE ANALYSIS")
        print("=" * 60)

        # -----------------------------------------------------
        # Load image
        # -----------------------------------------------------

        with open(
            image_path,
            "rb",
        ) as f:

            image_bytes = f.read()

        print(
            f"Image: {image_path}"
        )

        # -----------------------------------------------------
        # Build request
        # -----------------------------------------------------

        contents = [

            types.Part.from_bytes(

                data=image_bytes,

                mime_type="image/png",

            ),

            prompt,

        ]

        # -----------------------------------------------------
        # Gemini
        # -----------------------------------------------------

        return self._generate(

            contents,

            operation=(
                "CALLING GEMINI IMAGE ANALYSIS"
            ),

        )

    # =========================================================
    # NEWSPAPER INTELLIGENCE
    # =========================================================

    def analyze_newspaper(
        self,
        newspaper_json,
        page_images,
        prompt,
    ):
        """
        Analyze a complete newspaper.

        Parameters
        ----------
        newspaper_json:
            Newspaper metadata / structured JSON.

        page_images:
            List of page image paths.

        prompt:
            Gemini intelligence prompt.

        Returns
        -------
        dict
            Parsed Gemini response.
        """

        print()
        print("=" * 60)
        print("NEWSPAPER INTELLIGENCE")
        print("=" * 60)

        # -----------------------------------------------------
        # Build request
        # -----------------------------------------------------

        contents = [

            prompt,

            json.dumps(

                newspaper_json,

                ensure_ascii=False,

                separators=(
                    ",",
                    ":"
                ),

            ),

        ]

        # -----------------------------------------------------
        # Attach page images
        # -----------------------------------------------------

        for index, image_path in enumerate(
            page_images,
            start=1
        ):

            print(
                f"Loading page "
                f"{index}: "
                f"{image_path}"
            )

            with open(
                image_path,
                "rb",
            ) as f:

                image_bytes = f.read()

            contents.append(

                types.Part.from_bytes(

                    data=image_bytes,

                    mime_type="image/png",

                )

            )

        print(
            f"Pages attached: "
            f"{len(page_images)}"
        )

        # -----------------------------------------------------
        # Gemini
        # -----------------------------------------------------

        return self._generate(

            contents,

            operation=(
                "CALLING GEMINI "
                "NEWSPAPER INTELLIGENCE"
            ),

        )