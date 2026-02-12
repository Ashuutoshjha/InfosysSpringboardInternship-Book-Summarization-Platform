from summarizer import fast_summarize


class Summarizer:
    def summarize(self, text, min_len, max_len):
        raise NotImplementedError("Summarize method not implemented")


class HFSummarizer(Summarizer):
    def summarize(self, text, min_len, max_len):
        return fast_summarize(
            text,
            min_length=min_len,
            max_length=max_len
        )
class OrchestratedSummarizer(Summarizer):
    def __init__(self, base_summarizer):
        self.base = base_summarizer

    def summarize_chunks(self, chunks, min_len, max_len):
        chunk_summaries = []

        for chunk in chunks:
            summary = self.base.summarize(
                chunk,
                min_len=min_len,
                max_len=max_len
            )
            if summary:
                chunk_summaries.append(summary)

        if not chunk_summaries:
            return ""

        combined = " ".join(chunk_summaries)

        # Final coherence pass
        return self.base.summarize(
            combined,
            min_len=min_len,
            max_len=max_len
        )

