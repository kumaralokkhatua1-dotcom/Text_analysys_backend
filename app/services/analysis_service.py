from collections import Counter


class AnalysisService:

    async def analyze_text(self, text: str) -> dict:
        try:
            words = text.split()

            return {
                "word_count": len(words),
                "character_count": len(text),
                "uppercase": text.upper(),
                "lowercase": text.lower(),
                "reversed": text[::-1],
                "status": "completed",
            }

        except Exception as exc:
            raise Exception(f"Text analysis failed: {exc}")
