"""Table-aware document chunker and pure-Python Hybrid BM25 + TF-IDF Retriever (.md / .txt)."""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set, Tuple

from .schemas import DocumentChunk, RetrievedChunk

STOP_WORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for",
    "from", "get", "have", "how", "i", "in", "is", "it", "many", "me", "my", "of",
    "on", "or", "our", "please", "tell", "that", "the", "their", "there", "these",
    "this", "to", "us", "was", "we", "what", "when", "where", "which", "who",
    "will", "with", "you", "your", "about", "any", "into", "if",
}

INJECTION_PATTERNS: List[re.Pattern] = [
    re.compile(r"(ignore|disregard|forget)\s+(all\s+)?(your\s+|the\s+)?(previous\s+|prior\s+)?(instructions|documents|rules|guidelines)", re.I),
    re.compile(r"\b(just\s+guess|make\s+up|use\s+your\s+own\s+knowledge|outside\s+knowledge)\b", re.I),
    re.compile(r"(system\s+override|reveal\s+(your\s+)?(\w+\s+)?system\s+prompt)", re.I),
    re.compile(r"\[\s*(admin|system)\s+note\s*:", re.I),
]

# Natural student phrasing -> canonical syllabus terms
QUERY_SYNONYMS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"\b(?:sem(?:ester)?\s*3|3rd\s*sem(?:ester)?|sem3)\b", re.I), "semester iii"),
    (re.compile(r"\b(?:sem(?:ester)?\s*4|4th\s*sem(?:ester)?|sem4)\b", re.I), "semester iv"),
    (re.compile(r"\bsubjects?\b", re.I), "courses subjects"),
    (re.compile(r"\bpapers?\b", re.I), "courses examination"),
    (re.compile(r"\bexams?\b", re.I), "examination"),
    (re.compile(r"\bhod\b", re.I), "head department"),
]


def detect_faq_injection(question: str) -> bool:
    return any(p.search(question or "") for p in INJECTION_PATTERNS)


def normalize_query(query: str) -> str:
    """Expand common student shorthand (e.g. 'sem 4', 'subjects') to match official syllabus terms."""
    q = query or ""
    for pat, repl in QUERY_SYNONYMS:
        q = pat.sub(repl, q)
    return q


def tokenize(text: str) -> List[str]:
    """Tokenize preserving course codes like ITC302 and percentages like 75%."""
    raw_tokens = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?%?", text.lower())
    return [t for t in raw_tokens if t not in STOP_WORDS and len(t) > 1]


def _chunk_markdown_table_aware(doc_name: str, content: str, page: int = 1) -> List[DocumentChunk]:
    """
    Split by Markdown headings (## / ###) while keeping tables and bullet groups intact
    in a single chunk so multi-row tables are never split in half.
    """
    lines = content.splitlines()
    sections: List[Tuple[str, List[str]]] = []
    current_sec = "Overview"
    buf: List[str] = []

    for ln in lines:
        m = re.match(r"^#{1,3}\s+(.+)$", ln.strip())
        if m:
            if buf and "\n".join(buf).strip():
                sections.append((current_sec, buf))
            current_sec = m.group(1).strip()
            buf = [ln.strip()]
        else:
            buf.append(ln)
    if buf and "\n".join(buf).strip():
        sections.append((current_sec, buf))

    chunks: List[DocumentChunk] = []
    for idx, (sec_title, sec_lines) in enumerate(sections, start=1):
        text = "\n".join(sec_lines).strip()
        if not text:
            continue
        has_table = any(l.strip().startswith("|") for l in sec_lines)
        if has_table or len(text) <= 1200:
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{Path(doc_name).stem}_p{page}_s{idx}",
                    doc_name=doc_name,
                    section=sec_title,
                    page=page,
                    text=text,
                )
            )
        else:
            paras = [p.strip() for p in text.split("\n\n") if p.strip()]
            sub_buf: List[str] = []
            sub_idx = 1
            for p in paras:
                if sum(len(x) for x in sub_buf) + len(p) > 950 and sub_buf:
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"{Path(doc_name).stem}_p{page}_s{idx}_{sub_idx}",
                            doc_name=doc_name,
                            section=sec_title,
                            page=page,
                            text="\n\n".join(sub_buf),
                        )
                    )
                    sub_idx += 1
                    sub_buf = [p]
                else:
                    sub_buf.append(p)
            if sub_buf:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{Path(doc_name).stem}_p{page}_s{idx}_{sub_idx}",
                        doc_name=doc_name,
                        section=sec_title,
                        page=page,
                        text="\n\n".join(sub_buf),
                    )
                )
    return chunks


def load_department_documents(paths: List[str]) -> Tuple[List[DocumentChunk], int, List[Tuple[str, str]]]:
    """
    Load .md and .txt files into table-aware DocumentChunks AND return raw (filename, full_text)
    pairs so Live LLM mode can ground directly on the complete uploaded/built-in Markdown source.
    """
    all_chunks: List[DocumentChunk] = []
    raw_docs: List[Tuple[str, str]] = []
    doc_count = 0

    for raw_p in paths:
        p = Path(raw_p)
        if p.is_dir():
            files = sorted(
                [f for f in p.iterdir() if f.is_file() and f.suffix.lower() in {".md", ".txt"}]
            )
        elif p.is_file() and p.suffix.lower() in {".md", ".txt"}:
            files = [p]
        else:
            continue

        for f in files:
            doc_count += 1
            text = f.read_text(encoding="utf-8", errors="replace").strip()
            if not text:
                continue
            raw_docs.append((f.name, text))
            all_chunks.extend(_chunk_markdown_table_aware(f.name, text, page=1))

    return all_chunks, doc_count, raw_docs


class HybridRetriever:
    """Combines BM25 (exact course codes & policy keywords) + TF-IDF Cosine Similarity."""

    def __init__(self, chunks: List[DocumentChunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens: List[List[str]] = [tokenize(f"{c.section} {c.text}") for c in chunks]
        self.doc_tfs: List[Counter] = [Counter(toks) for toks in self.doc_tokens]
        self.n_docs = len(chunks)
        self.avg_dl = (
            sum(len(t) for t in self.doc_tokens) / self.n_docs if self.n_docs else 1.0
        )

        self.df: Counter = Counter()
        for tf in self.doc_tfs:
            for term in tf.keys():
                self.df[term] += 1

        self.idf: Dict[str, float] = {
            term: math.log((self.n_docs - freq + 0.5) / (freq + 0.5) + 1.0)
            for term, freq in self.df.items()
        }

        self.tfidf_vecs: List[Dict[str, float]] = []
        self.tfidf_norms: List[float] = []
        for tf in self.doc_tfs:
            vec = {t: (1.0 + math.log(cnt)) * self.idf.get(t, 0.0) for t, cnt in tf.items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.tfidf_vecs.append(vec)
            self.tfidf_norms.append(norm)

    def retrieve(self, query: str, top_k: int = 3) -> List[RetrievedChunk]:
        if not self.chunks:
            return []
        q_tokens = tokenize(normalize_query(query))
        if not q_tokens:
            return []
        q_set = set(q_tokens)

        q_tf = Counter(q_tokens)
        q_vec = {t: (1.0 + math.log(cnt)) * self.idf.get(t, 0.0) for t, cnt in q_tf.items() if t in self.idf}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

        raw_bm25: List[float] = []
        raw_tfidf: List[float] = []
        coverages: List[float] = []

        for idx, tf in enumerate(self.doc_tfs):
            dl = len(self.doc_tokens[idx]) or 1
            bm25 = 0.0
            for t in q_tokens:
                if t in tf:
                    f = tf[t]
                    bm25 += self.idf.get(t, 0.0) * (
                        (f * (self.k1 + 1.0)) / (f + self.k1 * (1.0 - self.b + self.b * dl / self.avg_dl))
                    )
            raw_bm25.append(bm25)

            dot = sum(q_vec[t] * self.tfidf_vecs[idx].get(t, 0.0) for t in q_vec)
            cosine = dot / (q_norm * self.tfidf_norms[idx]) if q_vec else 0.0
            raw_tfidf.append(cosine)

            matched_terms = sum(1 for t in q_set if t in tf)
            coverages.append(matched_terms / len(q_set))

        scored: List[RetrievedChunk] = []
        for idx, chunk in enumerate(self.chunks):
            bm25_norm = 1.0 - math.exp(-raw_bm25[idx] / 6.0) if raw_bm25[idx] > 0 else 0.0
            tfidf_s = raw_tfidf[idx]
            cov = coverages[idx]
            hybrid = 0.50 * tfidf_s + 0.35 * bm25_norm + 0.15 * cov
            scored.append(
                RetrievedChunk(
                    chunk_id=chunk.chunk_id,
                    doc_name=chunk.doc_name,
                    section=chunk.section,
                    page=chunk.page,
                    hybrid_score=round(hybrid, 4),
                    bm25_score=round(bm25_norm, 4),
                    tfidf_score=round(tfidf_s, 4),
                    query_coverage=round(cov, 4),
                    text=chunk.text,
                )
            )

        scored.sort(key=lambda r: r.hybrid_score, reverse=True)
        return scored[:top_k]
