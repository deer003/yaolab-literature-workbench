"""Literature fetcher for Yao Lab Literature Workbench.

Queries PubMed E-utilities and OpenAlex across a configurable date window,
deduplicates, scores and classifies articles into Yao Lab's 4 subgroups
(细胞组, 蛋白组, 探针组, Cas组), detects cross-group overlaps, and outputs:
  - data/papers.json
  - docs/data/papers.json
  - docs/data/papers.js

Uses pure Python standard library so it runs identically on Windows and GitHub Actions.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

# Ensure local imports work regardless of current working directory
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (
    CAS_ALLOWED_JOURNALS,
    CAS_ALLOWED_PREPRINTS,
    CAS_CRISPR_SCREEN_EXCLUDE_TERMS,
    CAS_DESIGN_ORIENTED_KEYWORDS,
    CAS_DETECTION_OR_ENG_ANCHORS,
    CAS_KNOCKOUT_ONLY_TERMS,
    CAS_PURE_STRUCTURE_PREDICTION_TERMS,
    CAS_TRACKED_SCHOLARS,
    CELL_REQUIRED_ANCHORS,
    CELL_REQUIRED_CONTEXT,
    NEGATIVE_KEYWORDS,
    PREPRINT_HINTS,
    PROBE_RNA_EXTRA_JOURNALS,
    PROTEIN_REQUIRED_ANCHORS,
    RNA_IMAGING_TRIGGERS,
    RNA_PROBE_APPLICATION_TRIGGERS,
    RNA_PROBE_CONTEXT_TERMS,
    RNA_PROBE_DISCOVERY_ENG_TRIGGERS,
    RNA_PROBE_EXCLUDE_TERMS,
    RNA_PROBE_FAMILY_TERMS,
    RNA_PROBE_STRONG_PHRASES,
    SUBGROUPS,
    TIER_A_EXCLUDE,
    TIER_A_JOURNALS,
    TIER_A_PREFIXES,
    TIER_S_JOURNALS,
    TIER_S_SUBSTRINGS,
    YAOLAB_ALLOWED_JOURNALS,
    YAOLAB_ALLOWED_PREPRINTS,
)
from summarizer import enrich_payload_with_summaries, load_dotenv

USER_AGENT = "YaolabLiteratureWorkbench/1.0 (Hunan University YAO LAB; mailto:yaolab-monitor@example.org)"
OPENALEX_MAILTO = "yaolab-monitor@example.org"


def safe_print(msg: str) -> None:
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("ascii", "replace").decode("ascii"))


def http_get(url: str, timeout: int = 25, retries: int = 2) -> bytes:
    last_err: Exception | None = None
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                raise RuntimeError(f"HTTP 429 rate-limited for {url[:100]}") from exc
            last_err = exc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as exc:
            last_err = exc
            # Fallback to system curl (Windows Schannel) when Python OpenSSL hits SSLEOFError
            if curl_bin:
                try:
                    proc = subprocess.run(
                        [curl_bin, "-fsSL", "--max-time", str(timeout), "-A", USER_AGENT, url],
                        capture_output=True,
                        timeout=timeout + 5,
                    )
                    if proc.returncode == 0 and proc.stdout:
                        return proc.stdout
                    err_txt = proc.stderr.decode("utf-8", errors="replace")
                    if "429" in err_txt:
                        raise RuntimeError(f"HTTP 429 rate-limited for {url[:100]}")
                    last_err = RuntimeError(f"curl rc={proc.returncode}: {err_txt.strip()[:120]}")
                except RuntimeError:
                    raise
                except Exception as cexc:
                    last_err = cexc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"HTTP GET failed for {url[:120]}: {last_err}")


def http_post_form(
    url: str,
    params: dict[str, str],
    timeout: int = 25,
    retries: int = 2,
) -> bytes:
    last_err: Exception | None = None
    encoded_str = urllib.parse.urlencode(params)
    encoded_bytes = encoded_str.encode("utf-8")
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                url,
                data=encoded_bytes,
                headers={
                    "User-Agent": USER_AGENT,
                    "Content-Type": "application/x-www-form-urlencoded",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                raise RuntimeError(f"HTTP 429 rate-limited for {url[:100]}") from exc
            last_err = exc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as exc:
            last_err = exc
            if curl_bin:
                try:
                    proc = subprocess.run(
                        [
                            curl_bin, "-fsSL", "--max-time", str(timeout),
                            "-A", USER_AGENT, "-X", "POST", "--data-raw", encoded_str, url,
                        ],
                        capture_output=True,
                        timeout=timeout + 5,
                    )
                    if proc.returncode == 0 and proc.stdout:
                        return proc.stdout
                    err_txt = proc.stderr.decode("utf-8", errors="replace")
                    if "429" in err_txt:
                        raise RuntimeError(f"HTTP 429 rate-limited for {url[:100]}")
                    last_err = RuntimeError(f"curl rc={proc.returncode}: {err_txt.strip()[:120]}")
                except RuntimeError:
                    raise
                except Exception as cexc:
                    last_err = cexc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"HTTP POST failed for {url[:120]}: {last_err}")


def normalize_doi(doi: str | None) -> str:
    if not doi:
        return ""
    d = doi.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    return d.strip()


def normalize_title(title: str | None) -> str:
    if not title:
        return ""
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def clean_whitespace(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def _normalize_journal_name(journal: str) -> str:
    j = (journal or "").strip().lower()
    # Strip trailing parentheticals such as "(cambridge, england)" or "(international ed. in english)"
    j = re.sub(r"\s*\([^)]*\)\s*", " ", j).strip()
    # Strip subtitle after " : " (common in PubMed titles)
    if " : " in j:
        j = j.split(" : ", 1)[0].strip()
    return re.sub(r"\s+", " ", j)


def classify_journal_tier(journal: str, is_preprint: bool = False) -> str:
    raw_j = (journal or "").strip().lower()
    j = _normalize_journal_name(journal)
    if is_preprint or any(h in raw_j for h in PREPRINT_HINTS):
        return "preprint"
    if j in TIER_S_JOURNALS or any(sub in j for sub in TIER_S_SUBSTRINGS):
        return "S"
    if (
        j.startswith("nature ")
        and any(k in j for k in ("biotech", "method", "chem", "nanotech", "biomed", "commun", "struct", "mater", "cell", "immun", "med", "metab", "catal", "synth", "photon", "phys"))
    ):
        return "S"
    if any(ex in j for ex in TIER_A_EXCLUDE):
        return "standard"
    if j in TIER_A_JOURNALS or j.startswith(TIER_A_PREFIXES):
        return "A"
    return "standard"


def journal_priority(tier: str) -> int:
    return {"S": 4, "A": 3, "preprint": 2, "standard": 1}.get(tier, 1)


def tier_label_zh(tier: str) -> str:
    return {
        "S": "CNS / JACS / Angew",
        "A": "ACS / 高分子 / 权威",
        "preprint": "预印本",
        "standard": "专业期刊",
    }.get(tier, "专业期刊")


def passes_core_journal_allowlist(
    journal: str,
    is_preprint: bool = False,
    allow_probe_rna_extra: bool = False,
) -> bool:
    raw_j = (journal or "").strip().lower()
    j = _normalize_journal_name(journal)
    if any(p in raw_j for p in YAOLAB_ALLOWED_PREPRINTS):
        return True
    if j in YAOLAB_ALLOWED_JOURNALS or any(sub in j for sub in TIER_S_SUBSTRINGS):
        return True
    if allow_probe_rna_extra and j in PROBE_RNA_EXTRA_JOURNALS:
        return True
    return False


def is_correction_or_retraction(rec: dict[str, Any]) -> bool:
    pub_types = [pt.lower() for pt in (rec.get("pub_types") or [])]
    if any(pt in ("published erratum", "retracted publication", "retraction of publication") for pt in pub_types):
        return True
    if (rec.get("oa_type") or "").lower() in ("erratum", "retraction"):
        return True
    t = (rec.get("title") or "").strip().lower()
    return t.startswith((
        "correction to", "correction for", "corrigendum", "erratum",
        "retraction:", "retraction note", "author correction", "publisher correction",
    ))


def is_non_research_article(rec: dict[str, Any]) -> bool:
    if is_correction_or_retraction(rec):
        return True
    pub_types = [pt.lower() for pt in (rec.get("pub_types") or [])]
    if any(pt in ("review", "systematic review", "editorial", "news", "comment", "biography", "interview") for pt in pub_types):
        return True
    if (rec.get("oa_type") or "").lower() in ("review", "editorial", "paratext"):
        return True
    t = (rec.get("title") or "").strip().lower()
    if any(
        marker in t
        for marker in (
            ": a review", "a comprehensive review", "recent advances in",
            "progress and prospects", "principles, engineering, applications",
            "news & views", "editorial:", "commentary:",
        )
    ) or t.startswith("review:"):
        return True
    return False


# Backwards-compatible aliases
passes_cas_journal_allowlist = passes_core_journal_allowlist
is_non_research_for_cas = is_non_research_article


def passes_cell_gate(title: str, abstract: str) -> bool:
    """Require both a nucleic-acid/aptamer/DNA-logic anchor and a cell/membrane/receptor context."""
    combined = f"{title} {abstract}".lower()
    has_anchor = any(_kw_in_text(a, combined) for a in CELL_REQUIRED_ANCHORS)
    if not has_anchor:
        return False
    return any(_kw_in_text(c, combined) for c in CELL_REQUIRED_CONTEXT)


def passes_protein_gate(title: str, abstract: str) -> bool:
    """Require at least one protein/peptide/enzyme/metalloprotein anchor."""
    combined = f"{title} {abstract}".lower()
    return any(_kw_in_text(a, combined) for a in PROTEIN_REQUIRED_ANCHORS)


def is_crispr_screen_noise(title: str, abstract: str) -> bool:
    """Detect CRISPR genetic/knockout/CRISPRi screening or knockout-only papers unrelated to detection/engineering."""
    combined = f"{title} {abstract}".lower()
    strong_cas_det = (
        "trans-cleavage", "collateral cleavage", "cis-cleavage",
        "biosensor", "biosensing", "aptasensor", "nucleic acid detection",
        "molecular diagnostics", "detectr", "sherlock", "pam-free",
        "point-of-care",
    )
    if any(ex in combined for ex in CAS_CRISPR_SCREEN_EXCLUDE_TERMS):
        if not any(det in combined for det in strong_cas_det):
            return True

    has_crispr_or_cas9 = ("crispr" in combined) or ("cas9" in combined)
    if has_crispr_or_cas9 and any(k in combined for k in CAS_KNOCKOUT_ONLY_TERMS):
        if not any(anc in combined for anc in CAS_DETECTION_OR_ENG_ANCHORS):
            return True

    return False


def passes_cas_gate(title: str, abstract: str) -> bool:
    """Filter out CRISPR genetic/knockout screening papers while preserving Cas detection engineering & biosensing."""
    return not is_crispr_screen_noise(title, abstract)


def is_rna_probe_paper(title: str, abstract: str) -> bool:
    """Detect genuine RNA-as-probe / fluorescent-RNA discovery, engineering, and application work."""
    combined = f"{title} {abstract}".lower()
    if any(ex in combined for ex in RNA_PROBE_EXCLUDE_TERMS):
        unambiguous_overrides = (
            "fluorogenic rna", "fluorescent rna", "light-up aptamer",
            "light-up rna", "rhobast", "pepper-binding", "dfhbi",
        )
        if not any(ov in combined for ov in unambiguous_overrides):
            return False

    if any(ph in combined for ph in RNA_PROBE_STRONG_PHRASES):
        return True

    has_rna = re.search(r"\brna\b", combined) is not None
    if not has_rna:
        return False

    matched_family = [t for t in RNA_PROBE_FAMILY_TERMS if _kw_in_text(t, combined)]
    if not matched_family:
        return False

    if matched_family == ["rna aptamer"] or all(t in ("rna aptamer", "riboswitch") for t in matched_family):
        probe_ctx = (
            "fluorescen", "fluorogen", "fluorophore", "light-up",
            "biosensor", "sensor", "probe", "imaging", "proximity labeling",
        )
        return any(ctx in combined for ctx in probe_ctx)

    return any(ctx in combined for ctx in RNA_PROBE_CONTEXT_TERMS)


def reconstruct_openalex_abstract(inv_index: dict[str, list[int]] | None) -> str:
    if not inv_index or not isinstance(inv_index, dict):
        return ""
    positions: list[tuple[int, str]] = []
    for word, pos_list in inv_index.items():
        if not isinstance(pos_list, list):
            continue
        for pos in pos_list:
            positions.append((pos, word))
    if not positions:
        return ""
    positions.sort(key=lambda x: x[0])
    return clean_whitespace(" ".join(w for _, w in positions))


def fetch_pubmed_query(
    query: str,
    start_date: str,
    end_date: str,
    retmax: int = 35,
    include_pdat: bool = False,
) -> list[dict[str, Any]]:
    s_pm = start_date.replace("-", "/")
    e_pm = end_date.replace("-", "/")
    if include_pdat:
        full_term = f"({query}) AND (({s_pm}:{e_pm}[CRDT]) OR ({s_pm}:{e_pm}[DP]))"
    else:
        full_term = f"({query}) AND ({s_pm}:{e_pm}[CRDT])"
    raw = http_post_form(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
        {
            "db": "pubmed",
            "term": full_term,
            "retmax": str(retmax),
            "sort": "date",
            "retmode": "json",
        },
    )
    data = json.loads(raw.decode("utf-8", errors="replace"))
    pmids = data.get("esearchresult", {}).get("idlist", [])
    if not pmids:
        return []

    time.sleep(0.38)
    efetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + urllib.parse.urlencode(
        {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
        }
    )
    xml_bytes = http_get(efetch_url, timeout=30)
    root = ET.fromstring(xml_bytes)

    records: list[dict[str, Any]] = []
    for article_node in root.findall(".//PubmedArticle"):
        pmid = clean_whitespace(article_node.findtext(".//MedlineCitation/PMID"))
        title_el = article_node.find(".//Article/ArticleTitle")
        title = clean_whitespace("".join(title_el.itertext())) if title_el is not None else ""
        if not title:
            continue

        abstract_parts: list[str] = []
        for ab_el in article_node.findall(".//Article/Abstract/AbstractText"):
            part_txt = clean_whitespace("".join(ab_el.itertext()))
            if not part_txt:
                continue
            label = ab_el.attrib.get("Label")
            if label:
                abstract_parts.append(f"{label}: {part_txt}")
            else:
                abstract_parts.append(part_txt)
        abstract = " ".join(abstract_parts)

        journal = clean_whitespace(
            article_node.findtext(".//Article/Journal/Title")
            or article_node.findtext(".//MedlineCitation/MedlineJournalInfo/MedlineTA")
            or "PubMed"
        )

        # Publication date resolution
        pub_date = _parse_pubmed_date(article_node, fallback=end_date)

        # Authors
        authors: list[str] = []
        for au in article_node.findall(".//Article/AuthorList/Author"):
            last = clean_whitespace(au.findtext("LastName"))
            ini = clean_whitespace(au.findtext("Initials"))
            coll = clean_whitespace(au.findtext("CollectiveName"))
            if last:
                authors.append(f"{last} {ini}".strip())
            elif coll:
                authors.append(coll)

        doi = ""
        for aid in article_node.findall(".//PubmedData/ArticleIdList/ArticleId"):
            if aid.attrib.get("IdType") == "doi":
                doi = normalize_doi(aid.text)
                break

        pub_types = [
            clean_whitespace(pt.text).lower()
            for pt in article_node.findall(".//Article/PublicationTypeList/PublicationType")
            if pt.text
        ]
        url = f"https://doi.org/{doi}" if doi else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        records.append(
            {
                "id": f"doi:{doi}" if doi else f"pmid:{pmid}",
                "pmid": pmid,
                "doi": doi,
                "title": title.rstrip("."),
                "abstract": abstract,
                "authors": authors[:8],
                "journal": journal,
                "pub_date": pub_date,
                "pub_types": pub_types,
                "oa_type": "",
                "source": "PubMed",
                "is_preprint": "preprint" in journal.lower() or "biorxiv" in journal.lower() or "medrxiv" in journal.lower(),
                "url": url,
                "pdf_url": "",
            }
        )
    return records


def _parse_pubmed_date(article_node: ET.Element, fallback: str) -> str:
    month_map = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "may": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "oct": "10", "nov": "11", "dec": "12",
    }
    # Prefer electronic / article date if present
    for path in (
        ".//Article/ArticleDate",
        ".//PubmedData/History/PubMedPubDate[@PubStatus='entrez']",
        ".//Article/Journal/JournalIssue/PubDate",
    ):
        node = article_node.find(path)
        if node is None:
            continue
        y = clean_whitespace(node.findtext("Year"))
        m = clean_whitespace(node.findtext("Month"))
        d = clean_whitespace(node.findtext("Day")) or "01"
        if y and y.isdigit():
            m_num = month_map.get(m.lower()[:3], m.zfill(2) if m.isdigit() else "01")
            d_num = d.zfill(2) if d.isdigit() else "01"
            return f"{y}-{m_num}-{d_num}"
    return fallback


def is_design_oriented_paper(title: str, abstract: str) -> bool:
    """Filter for protein design work and exclude pure structure prediction."""
    combined = f"{title} {abstract}".lower()
    has_design_kw = any(kw in combined for kw in CAS_DESIGN_ORIENTED_KEYWORDS)
    if not has_design_kw:
        return False
    is_pure_struct = any(term in combined for term in CAS_PURE_STRUCTURE_PREDICTION_TERMS)
    if is_pure_struct:
        explicit_design = any(
            kw in combined
            for kw in ("design", "binder", "de novo", "generative", "engineer", "scaffold", "switch")
        )
        if not explicit_design:
            return False
    return True


def _openalex_work_to_record(work: dict[str, Any], fallback_date: str) -> dict[str, Any] | None:
    title = clean_whitespace(work.get("display_name") or work.get("title"))
    if not title:
        return None
    abstract = reconstruct_openalex_abstract(work.get("abstract_inverted_index"))
    doi = normalize_doi(work.get("doi"))
    loc = work.get("primary_location") or {}
    src = loc.get("source") or {}
    journal = clean_whitespace(src.get("display_name") or "")
    if not journal:
        journal = "Preprint" if work.get("type") == "preprint" else "OpenAlex"
    is_preprint = (
        work.get("type") == "preprint"
        or any(h in journal.lower() for h in PREPRINT_HINTS)
    )
    authors: list[str] = []
    for auth in (work.get("authorships") or [])[:8]:
        name = ((auth or {}).get("author") or {}).get("display_name")
        if name:
            authors.append(clean_whitespace(name))
    oa = work.get("open_access") or {}
    pdf_url = oa.get("oa_url") or loc.get("pdf_url") or ""
    landing = loc.get("landing_page_url") or ""
    link = f"https://doi.org/{doi}" if doi else (landing or work.get("id") or "")
    pub_date = work.get("publication_date") or fallback_date
    oa_id = (work.get("id") or "").rsplit("/", 1)[-1]
    return {
        "id": f"doi:{doi}" if doi else f"oa:{oa_id}",
        "pmid": "",
        "doi": doi,
        "title": title.rstrip("."),
        "abstract": abstract,
        "authors": authors,
        "journal": journal,
        "pub_date": pub_date,
        "pub_types": [],
        "oa_type": (work.get("type") or "").lower(),
        "source": "OpenAlex",
        "is_preprint": is_preprint,
        "url": link,
        "pdf_url": pdf_url,
    }


def _strip_tags(text: str | None) -> str:
    if not text:
        return ""
    return clean_whitespace(re.sub(r"<[^>]+>", " ", text))


def _match_tracked_scholar_by_authors(author_objs: list[dict[str, Any]], title: str, abstract: str) -> tuple[dict[str, Any], str] | tuple[None, str]:
    if not author_objs or not is_design_oriented_paper(title, abstract):
        return None, ""
    endpoints: list[tuple[dict[str, Any], str]] = []
    if len(author_objs) >= 1:
        endpoints.append((author_objs[0], "一作"))
    if len(author_objs) >= 2:
        endpoints.append((author_objs[-1], "通讯/末作"))

    for au, role in endpoints:
        full_name = clean_whitespace(au.get("fullName") or "").lower()
        last_name = clean_whitespace(au.get("lastName") or "").lower()
        first_name = clean_whitespace(au.get("firstName") or "").lower()
        aff = clean_whitespace(au.get("affiliation") or "").lower()
        for sch in CAS_TRACKED_SCHOLARS:
            en = sch["name_en"].lower()
            parts = en.split()
            sch_last = parts[-1]
            sch_first = parts[0]
            name_hit = (
                en == full_name
                or (last_name == sch_last and first_name and sch_first and first_name[0] == sch_first[0])
            )
            if not name_hit:
                continue
            hint = sch.get("institution_hint", "").lower()
            if hint and aff and hint not in aff:
                continue
            if not sch.get("openalex_id") and (not aff or hint not in aff):
                continue
            return sch, role
    return None, ""


def fetch_epmc_preprints(query: str, start_date: str, end_date: str, page_size: int = 20) -> list[dict[str, Any]]:
    full_q = f"({query}) AND FIRST_PDATE:[{start_date} TO {end_date}]"
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
        {
            "query": full_q,
            "resultType": "core",
            "pageSize": str(page_size),
            "format": "json",
            "sort": "P_PDATE_D desc",
        }
    )
    raw = http_get(url, timeout=25)
    data = json.loads(raw.decode("utf-8", errors="replace"))
    records: list[dict[str, Any]] = []

    for item in (data.get("resultList") or {}).get("result", []):
        title = _strip_tags(item.get("title"))
        if not title:
            continue
        abstract = _strip_tags(item.get("abstractText"))
        doi = normalize_doi(item.get("doi"))
        publisher = clean_whitespace(
            (item.get("bookOrReportDetails") or {}).get("publisher")
            or item.get("journalTitle")
            or "Preprint"
        )
        author_objs = ((item.get("authorList") or {}).get("author") or [])
        authors = [
            clean_whitespace(a.get("fullName") or f"{a.get('lastName', '')} {a.get('initials', '')}")
            for a in author_objs[:8]
            if a.get("fullName") or a.get("lastName")
        ]
        pdf_url = ""
        for ft in ((item.get("fullTextUrlList") or {}).get("fullTextUrl") or []):
            if (ft.get("documentStyle") or "").lower() == "pdf":
                pdf_url = ft.get("url") or ""
                break
        pub_date = item.get("firstPublicationDate") or end_date
        ppr_id = item.get("id") or normalize_title(title)[:24]
        link = f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/PPR/{ppr_id}"
        rec: dict[str, Any] = {
            "id": f"doi:{doi}" if doi else f"ppr:{ppr_id}",
            "pmid": "",
            "doi": doi,
            "title": title.rstrip("."),
            "abstract": abstract,
            "authors": authors,
            "journal": publisher,
            "pub_date": pub_date,
            "pub_types": [clean_whitespace(item.get("pubType") or "preprint").lower()],
            "oa_type": "preprint",
            "source": "EuropePMC(预印本)",
            "is_preprint": True,
            "url": link,
            "pdf_url": pdf_url,
        }
        matched_sch, role = _match_tracked_scholar_by_authors(author_objs, rec["title"], rec["abstract"])
        if matched_sch:
            rec["source"] = "EuropePMC(学者追踪)"
            rec["force_group"] = "cas"
            rec["tracked_scholar"] = {
                "name_zh": matched_sch["name_zh"],
                "name_en": matched_sch["name_en"],
                "institution": matched_sch["institution"],
                "line": matched_sch["line"],
                "role": role,
            }
        records.append(rec)
    return records


def fetch_openalex_query(query: str, start_date: str, end_date: str, per_page: int = 25) -> list[dict[str, Any]]:
    params = {
        "filter": f"from_publication_date:{start_date},to_publication_date:{end_date},title_and_abstract.search:{query}",
        "per-page": str(per_page),
        "sort": "publication_date:desc",
        "mailto": OPENALEX_MAILTO,
    }
    oa_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if oa_key:
        params["api_key"] = oa_key
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    raw = http_get(url, timeout=25)
    data = json.loads(raw.decode("utf-8", errors="replace"))

    records: list[dict[str, Any]] = []
    for work in data.get("results", []):
        rec = _openalex_work_to_record(work, end_date)
        if rec:
            records.append(rec)
    return records


def fetch_cas_tracked_scholars(start_date: str, end_date: str) -> list[dict[str, Any]]:
    """Fetch first/corresponding-author design-oriented papers for the 31 tracked scholars."""
    by_oaid = {
        s["openalex_id"]: s
        for s in CAS_TRACKED_SCHOLARS
        if s.get("openalex_id")
    }
    id_list = list(by_oaid.keys())
    records: list[dict[str, Any]] = []
    seen_work_ids: set[str] = set()

    # Batch OpenAlex author IDs in chunks of 15
    for idx in range(0, len(id_list), 15):
        chunk = id_list[idx : idx + 15]
        author_filter = "|".join(chunk)
        params = {
            "filter": f"from_publication_date:{start_date},to_publication_date:{end_date},authorships.author.id:{author_filter}",
            "per-page": "50",
            "sort": "publication_date:desc",
            "mailto": OPENALEX_MAILTO,
        }
        oa_key = os.environ.get("OPENALEX_API_KEY", "").strip()
        if oa_key:
            params["api_key"] = oa_key
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        raw = http_get(url, timeout=25)
        data = json.loads(raw.decode("utf-8", errors="replace"))

        for work in data.get("results", []):
            wid = work.get("id") or ""
            if wid in seen_work_ids:
                continue
            seen_work_ids.add(wid)

            # Check if a tracked scholar is first or last/corresponding author
            matched_scholar = None
            role = ""
            for auth in work.get("authorships") or []:
                aid_raw = ((auth or {}).get("author") or {}).get("id") or ""
                aid = aid_raw.rsplit("/", 1)[-1]
                if aid not in by_oaid:
                    continue
                pos = (auth.get("author_position") or "").lower()
                is_corr = bool(auth.get("is_corresponding"))
                if pos == "first":
                    matched_scholar = by_oaid[aid]
                    role = "一作"
                    break
                if pos == "last" or is_corr:
                    matched_scholar = by_oaid[aid]
                    role = "通讯/末作"
                    break
            if not matched_scholar:
                continue

            rec = _openalex_work_to_record(work, end_date)
            if not rec:
                continue
            if not is_design_oriented_paper(rec["title"], rec["abstract"]):
                continue

            rec["source"] = "OpenAlex(学者追踪)"
            rec["force_group"] = "cas"
            rec["tracked_scholar"] = {
                "name_zh": matched_scholar["name_zh"],
                "name_en": matched_scholar["name_en"],
                "institution": matched_scholar["institution"],
                "line": matched_scholar["line"],
                "role": role,
            }
            records.append(rec)
        time.sleep(0.2)
    return records


def _kw_in_text(kw: str, text_low: str) -> bool:
    if len(kw) <= 5 and kw.isalpha():
        return re.search(rf"\b{re.escape(kw)}\b", text_low) is not None
    return kw in text_low


def score_paper_for_group(title: str, abstract: str, group_cfg: dict[str, Any]) -> tuple[float, list[str]]:
    t_low = (title or "").lower()
    a_low = (abstract or "").lower()
    score = 0.0
    matched: list[str] = []

    for kw, weight in group_cfg["keywords"].items():
        in_title = _kw_in_text(kw, t_low)
        in_abs = _kw_in_text(kw, a_low)
        if in_title or in_abs:
            matched.append(kw)
            if in_title:
                score += weight * 2.5
            if in_abs:
                score += weight * 1.0

    # Negative filter penalties
    combined = f"{t_low} {a_low}"
    for neg, penalty in NEGATIVE_KEYWORDS.items():
        if neg in combined:
            score += penalty

    return round(score, 2), matched


def infer_subtopics(title: str, abstract: str, group_cfg: dict[str, Any]) -> list[str]:
    text = f"{title} {abstract}".lower()
    hits: list[str] = []
    for label, triggers in group_cfg.get("subtopic_rules", []):
        if any(_kw_in_text(trg, text) for trg in triggers):
            hits.append(label)
    if not hits:
        hits.append(group_cfg["name"] + "核心相关")
    return hits[:3]


def build_zh_reason(
    primary_cfg: dict[str, Any],
    matched_kws: list[str],
    subtopics: list[str],
    cross_names: list[str],
    tier: str,
) -> str:
    kw_preview = "、".join(matched_kws[:4]) if matched_kws else "核心主题词"
    topic_str = " / ".join(subtopics[:2])
    tier_str = tier_label_zh(tier)
    cross_str = f"；同时交叉关联{'、'.join(cross_names)}" if cross_names else ""
    return f"【{tier_str}】契合{primary_cfg['name']}「{topic_str}」方向，命中关键技术/靶点：{kw_preview}{cross_str}。"


def deduplicate_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_key: dict[str, dict[str, Any]] = {}
    for rec in records:
        doi = normalize_doi(rec.get("doi"))
        ntitle = normalize_title(rec.get("title"))
        key = f"doi:{doi}" if doi else f"title:{ntitle}"
        if not ntitle:
            continue
        existing = by_key.get(key)
        if not existing:
            by_key[key] = rec
        else:
            # Merge richer fields (prefer PubMed abstract/authors + OpenAlex PDF link)
            if len(rec.get("abstract", "")) > len(existing.get("abstract", "")):
                existing["abstract"] = rec["abstract"]
            if not existing.get("pmid") and rec.get("pmid"):
                existing["pmid"] = rec["pmid"]
            if not existing.get("pdf_url") and rec.get("pdf_url"):
                existing["pdf_url"] = rec["pdf_url"]
            if existing.get("journal") in ("OpenAlex", "Preprint", "PubMed") and rec.get("journal") not in ("OpenAlex", "Preprint", "PubMed"):
                existing["journal"] = rec["journal"]
            if rec.get("source") not in existing.get("source", ""):
                existing["source"] = f"{existing['source']}+{rec['source']}"
            if len(rec.get("authors", [])) > len(existing.get("authors", [])):
                existing["authors"] = rec["authors"]
            if rec.get("tracked_scholar") and not existing.get("tracked_scholar"):
                existing["tracked_scholar"] = rec["tracked_scholar"]
            if rec.get("force_group") and not existing.get("force_group"):
                existing["force_group"] = rec["force_group"]
            if rec.get("pub_types") and not existing.get("pub_types"):
                existing["pub_types"] = rec["pub_types"]
            if rec.get("oa_type") and not existing.get("oa_type"):
                existing["oa_type"] = rec["oa_type"]
    return list(by_key.values())


def load_archived_keys(output_root: Path) -> tuple[set[str], set[str]]:
    """Load all paper IDs, normalized DOI keys, and normalized titles from data/archive/*.json."""
    arch_dir = output_root / "data" / "archive"
    archived_ids: set[str] = set()
    archived_titles: set[str] = set()
    if not arch_dir.exists():
        return archived_ids, archived_titles
    for shard_path in sorted(arch_dir.glob("*.json")):
        if not re.match(r"^\d{4}-\d{2}$", shard_path.stem):
            continue
        try:
            shard_data = json.loads(shard_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for plist in (shard_data.get("papers") or {}).values():
            for item in plist or []:
                pid = item.get("id")
                if pid:
                    archived_ids.add(pid)
                ndoi = normalize_doi(item.get("doi"))
                if ndoi:
                    archived_ids.add(f"doi:{ndoi}")
                ntitle = normalize_title(item.get("title"))
                if ntitle:
                    archived_titles.add(ntitle)
    return archived_ids, archived_titles


def fetch_all(
    start_date: str,
    end_date: str,
    max_per_group: int = 20,
    min_score: float = 4.0,
    exclude_ids: set[str] | None = None,
    exclude_titles: set[str] | None = None,
    rna_lookback_days: int = 45,
) -> dict[str, Any]:
    load_dotenv(REPO_ROOT / ".env")
    raw_pool: list[dict[str, Any]] = []
    source_stats: dict[str, Any] = {
        "pubmed_queries": 0,
        "epmc_preprint_queries": 0,
        "openalex_queries": 0,
        "cas_scholar_hits": 0,
        "openalex_rate_limited": False,
        "errors": [],
    }
    openalex_rate_limited = False

    rna_start_date = start_date
    if rna_lookback_days > 0:
        end_dt = dt.date.fromisoformat(end_date)
        lb_start = (end_dt - dt.timedelta(days=rna_lookback_days)).strftime("%Y-%m-%d")
        rna_start_date = min(start_date, lb_start)

    for gid, gcfg in SUBGROUPS.items():
        safe_print(f"[{gid}] Querying PubMed, EuropePMC Preprints & OpenAlex for {start_date} .. {end_date} ...")
        for q in gcfg["pubmed_queries"]:
            try:
                recs = fetch_pubmed_query(q, start_date, end_date, retmax=40)
                raw_pool.extend(recs)
                source_stats["pubmed_queries"] += 1
                time.sleep(0.38)
            except Exception as exc:
                msg = f"PubMed error ({gid}): {exc}"
                safe_print("  ! " + msg)
                source_stats["errors"].append(msg)

        epmc_q = gcfg.get("epmc_preprint_query")
        if epmc_q:
            try:
                recs = fetch_epmc_preprints(epmc_q, start_date, end_date, page_size=20)
                raw_pool.extend(recs)
                source_stats["epmc_preprint_queries"] += 1
                time.sleep(0.3)
            except Exception as exc:
                msg = f"EuropePMC preprint error ({gid}): {exc}"
                safe_print("  ! " + msg)
                source_stats["errors"].append(msg)

        for q in gcfg.get("rna_probe_pubmed_queries", []):
            try:
                recs = fetch_pubmed_query(q, rna_start_date, end_date, retmax=30, include_pdat=True)
                raw_pool.extend(recs)
                source_stats["pubmed_queries"] += 1
                time.sleep(0.38)
            except Exception as exc:
                msg = f"PubMed RNA-probe error ({gid}): {exc}"
                safe_print("  ! " + msg)
                source_stats["errors"].append(msg)

        rna_epmc_q = gcfg.get("rna_probe_epmc_query")
        if rna_epmc_q:
            try:
                recs = fetch_epmc_preprints(rna_epmc_q, rna_start_date, end_date, page_size=20)
                raw_pool.extend(recs)
                source_stats["epmc_preprint_queries"] += 1
                time.sleep(0.3)
            except Exception as exc:
                msg = f"EuropePMC RNA-probe error ({gid}): {exc}"
                safe_print("  ! " + msg)
                source_stats["errors"].append(msg)

        if not openalex_rate_limited:
            for q in gcfg["openalex_queries"]:
                try:
                    recs = fetch_openalex_query(q, start_date, end_date, per_page=25)
                    raw_pool.extend(recs)
                    source_stats["openalex_queries"] += 1
                    time.sleep(0.35)
                except Exception as exc:
                    msg = f"OpenAlex error ({gid}): {exc}"
                    safe_print("  ! " + msg)
                    source_stats["errors"].append(msg)
                    if "429" in str(exc):
                        openalex_rate_limited = True
                        source_stats["openalex_rate_limited"] = True
                        safe_print("  ! OpenAlex daily limit reached; skipping remaining OpenAlex queries (PubMed + EuropePMC active).")
                        break

    if not openalex_rate_limited:
        safe_print(f"[cas-scholars] Querying 31 tracked protein-design scholars for {start_date} .. {end_date} ...")
        try:
            scholar_recs = fetch_cas_tracked_scholars(start_date, end_date)
            raw_pool.extend(scholar_recs)
            source_stats["cas_scholar_hits"] = len(scholar_recs)
            safe_print(f"  -> Matched {len(scholar_recs)} design-oriented papers from tracked scholars")
        except Exception as exc:
            msg = f"Cas scholar tracker error: {exc}"
            safe_print("  ! " + msg)
            source_stats["errors"].append(msg)
            if "429" in str(exc):
                source_stats["openalex_rate_limited"] = True
    else:
        epmc_scholars = sum(1 for r in raw_pool if r.get("tracked_scholar"))
        source_stats["cas_scholar_hits"] = epmc_scholars
        safe_print(f"[cas-scholars] Matched {epmc_scholars} tracked-scholar preprints via EuropePMC fallback")

    unique_records = deduplicate_records(raw_pool)
    safe_print(f"Deduplicated raw papers: {len(raw_pool)} -> {len(unique_records)}")

    excluded_count = 0
    if exclude_ids or exclude_titles:
        ex_ids = exclude_ids or set()
        ex_titles = exclude_titles or set()
        kept_records: list[dict[str, Any]] = []
        for rec in unique_records:
            rid = rec.get("id") or ""
            ndoi = normalize_doi(rec.get("doi"))
            doi_key = f"doi:{ndoi}" if ndoi else ""
            ntitle = normalize_title(rec.get("title"))
            if (rid and rid in ex_ids) or (doi_key and doi_key in ex_ids) or (ntitle and ntitle in ex_titles):
                excluded_count += 1
                continue
            kept_records.append(rec)
        safe_print(f"Excluded already-archived papers: {excluded_count} ({len(unique_records)} -> {len(kept_records)})")
        unique_records = kept_records

    buckets: dict[str, list[dict[str, Any]]] = {gid: [] for gid in SUBGROUPS}

    for rec in unique_records:
        title = rec.get("title", "")
        abstract = rec.get("abstract", "")
        if not abstract and len(title) < 20:
            continue
        if rec.get("journal") in ("OpenAlex", "Preprint", "") and not rec.get("doi") and not abstract:
            continue
        rna_probe_hit = is_rna_probe_paper(title, abstract)
        if is_non_research_article(rec):
            continue
        if not passes_core_journal_allowlist(
            rec.get("journal", ""),
            bool(rec.get("is_preprint")),
            allow_probe_rna_extra=rna_probe_hit,
        ):
            continue

        scores: dict[str, float] = {}
        matched_map: dict[str, list[str]] = {}
        for gid, gcfg in SUBGROUPS.items():
            sc, kws = score_paper_for_group(title, abstract, gcfg)
            if gid == "cell" and not passes_cell_gate(title, abstract):
                sc = 0.0
                kws = []
            if gid == "protein" and not passes_protein_gate(title, abstract):
                sc = 0.0
                kws = []
            if gid == "cas" and not passes_cas_gate(title, abstract):
                sc = 0.0
                kws = []
            scores[gid] = sc
            matched_map[gid] = kws

        # Route directed evolution papers preferentially to Cas 组 (unless Lanmodulin/uranyl/crystal)
        if "directed evolution" in f"{title} {abstract}".lower():
            if not any(m in f"{title} {abstract}".lower() for m in ("lanmodulin", "uranyl", "rare earth", "protein crystal")):
                scores["cas"] = max(scores["cas"], scores["protein"] + 2.0)

        if rna_probe_hit:
            scores["probe"] = round(
                max(scores["probe"] + 8.0, scores["cas"] + 3.0, scores["cell"] + 3.0, 11.0),
                2,
            )

        tier = classify_journal_tier(rec.get("journal", ""), bool(rec.get("is_preprint")))
        j_prio = journal_priority(tier)
        tier_bonus = {"S": 10.0, "A": 5.0, "preprint": 0.5, "standard": 0.0}[tier]

        ts = rec.get("tracked_scholar")
        is_probe_rna_focus = False
        if rec.get("force_group") == "cas" and ts:
            primary_gid = "cas"
            primary_score = max(scores["cas"], scores["protein"], 8.0) + 12.0
            total_score = round(primary_score + tier_bonus, 2)
            cross_groups = [
                gid for gid, sc in scores.items()
                if gid != "cas" and sc >= 4.5
            ]
            if "protein" not in cross_groups and scores["protein"] >= 2.0:
                cross_groups.insert(0, "protein")
            cross_names = [SUBGROUPS[g]["name"] for g in cross_groups]
            primary_cfg = SUBGROUPS["cas"]
            subtopics = [f"蛋白设计·{ts['line']}"] + [
                s for s in infer_subtopics(title, abstract, primary_cfg)
                if not s.startswith("蛋白设计·")
            ]
            subtopics = subtopics[:3]
            matched_kws = list(dict.fromkeys(matched_map["cas"] + matched_map["protein"]))[:8]
            zh_reason = (
                f"【{tier_label_zh(tier)}】命中 Cas 组追踪学者 {ts['name_zh']}（{ts['institution']}·{ts['line']}·{ts['role']}），"
                f"方向契合「{' / '.join(subtopics[:2])}」。"
            )
        else:
            ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
            primary_gid, primary_score = ranked[0]
            if primary_score < min_score:
                continue

            total_score = round(primary_score + tier_bonus, 2)
            cross_groups = [
                gid for gid, sc in ranked[1:]
                if sc >= max(4.5, primary_score * 0.55)
            ]
            cross_names = [SUBGROUPS[g]["name"] for g in cross_groups]

            primary_cfg = SUBGROUPS[primary_gid]
            subtopics = infer_subtopics(title, abstract, primary_cfg)
            if primary_gid == "probe" and rna_probe_hit:
                is_probe_rna_focus = True
                combined_low = f"{title} {abstract}".lower()
                rna_subs: list[str] = []
                if any(trg in combined_low for trg in RNA_PROBE_DISCOVERY_ENG_TRIGGERS):
                    rna_subs.append("荧光RNA结构改造")
                if any(trg in combined_low for trg in RNA_IMAGING_TRIGGERS):
                    rna_subs.append("RNA成像/活细胞示踪")
                if any(trg in combined_low for trg in RNA_PROBE_APPLICATION_TRIGGERS):
                    rna_subs.append("荧光RNA发现与应用")
                if not rna_subs:
                    rna_subs = ["荧光RNA结构改造"]
                merged_subs = list(dict.fromkeys(rna_subs + [s for s in subtopics if s != "探针组核心相关"]))
                subtopics = merged_subs[:3]

            matched_kws = matched_map[primary_gid][:8]
            zh_reason = build_zh_reason(
                primary_cfg,
                matched_map[primary_gid],
                subtopics,
                cross_names,
                tier,
            )
            if is_probe_rna_focus:
                zh_reason = f"【RNA成像/探针专项】{zh_reason}"

        enriched = {
            **rec,
            "primary_group": primary_gid,
            "cross_groups": cross_groups,
            "scores": scores,
            "total_score": total_score,
            "matched_keywords": matched_kws,
            "zh_subtopics": subtopics,
            "zh_reason": zh_reason,
            "journal_tier": tier,
            "journal_priority": j_prio,
            "journal_tier_label": tier_label_zh(tier),
            "rna_probe_focus": is_probe_rna_focus,
        }
        buckets[primary_gid].append(enriched)

    # Sort each bucket with priority journals first (CNS/JACS/Angew -> ACS/Polymer/Top -> Preprint -> Standard)
    def _bucket_sort_key(item: dict[str, Any]) -> tuple[float, float, str]:
        jp = item["journal_priority"]
        if item.get("tracked_scholar"):
            eff = 4.5 if jp >= 4 else 3.5
        elif item.get("rna_probe_focus"):
            if jp >= 4:
                eff = 4.3
            elif jp == 3:
                eff = 3.3
            elif jp == 2:
                eff = 2.5
            else:
                eff = 1.5
        else:
            eff = float(jp)
        return (eff, item["total_score"], item.get("pub_date", ""))

    groups_payload: dict[str, list[dict[str, Any]]] = {}
    counts: dict[str, int] = {}
    for gid in SUBGROUPS:
        sorted_items = sorted(buckets[gid], key=_bucket_sort_key, reverse=True)
        if gid == "cas":
            scholar_items = [x for x in sorted_items if x.get("tracked_scholar")][:10]
            scholar_ids = {x["id"] for x in scholar_items}
            other_items = [x for x in sorted_items if x["id"] not in scholar_ids]
            items = sorted((scholar_items + other_items)[:max_per_group], key=_bucket_sort_key, reverse=True)
        elif gid == "probe":
            rna_items = [x for x in sorted_items if x.get("rna_probe_focus")][:12]
            rna_ids = {x["id"] for x in rna_items}
            other_items = [x for x in sorted_items if x["id"] not in rna_ids]
            items = sorted((rna_items + other_items)[:max_per_group], key=_bucket_sort_key, reverse=True)
        else:
            items = sorted_items[:max_per_group]
        groups_payload[gid] = items
        counts[gid] = len(items)
        safe_print(f"  -> {SUBGROUPS[gid]['name']} ({gid}): {len(items)} papers")

    now_iso = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "meta": {
            "lab": "YAO LAB",
            "title": "YAO LAB 文献情报工作台",
            "updated_at": now_iso,
            "window_start": start_date,
            "window_end": end_date,
            "total_raw": len(raw_pool),
            "total_unique": len(unique_records),
            "total_selected": sum(counts.values()),
            "counts": counts,
            "incremental_only": bool(exclude_ids or exclude_titles),
            "excluded_archived_count": excluded_count,
            "source_stats": source_stats,
        },
        "subgroups": {
            gid: {
                "id": cfg["id"],
                "name": cfg["name"],
                "full_name": cfg["full_name"],
                "pi": cfg["pi"],
                "accent": cfg["accent"],
                "accent_soft": cfg["accent_soft"],
                "tagline": cfg["tagline"],
                "positioning": cfg["positioning"],
                "sub_directions": cfg["sub_directions"],
                "core_tools": cfg["core_tools"],
                "benchmark_labs": cfg["benchmark_labs"],
            }
            for gid, cfg in SUBGROUPS.items()
        },
        "papers": groups_payload,
    }
    return payload


def _sort_key_for_group(gid: str, item: dict[str, Any]) -> tuple[float, float, str]:
    if gid == "cas" and item.get("tracked_scholar"):
        prio = 4.5 if item.get("journal_priority", 1) >= 4 else max(float(item.get("journal_priority", 1)), 3.5)
    else:
        prio = float(item.get("journal_priority", 1))
    return (prio, float(item.get("total_score", 0.0)), str(item.get("pub_date", "")))


def _month_label_zh(month_str: str) -> str:
    m = re.match(r"^(\d{4})-(\d{2})$", month_str)
    if not m:
        return month_str
    return f"{m.group(1)}年{int(m.group(2))}月 归档"


def update_monthly_archive(payload: dict[str, Any], output_root: Path) -> dict[str, Any]:
    """Incrementally merge newly fetched papers into YYYY-MM archive shards (append-only / upsert)."""
    meta = payload.get("meta") or {}
    end_date = str(meta.get("window_end") or dt.date.today().strftime("%Y-%m-%d"))
    archive_month = end_date[:7] if re.match(r"^\d{4}-\d{2}", end_date) else dt.date.today().strftime("%Y-%m")

    data_arch_dir = output_root / "data" / "archive"
    docs_arch_dir = output_root / "docs" / "data" / "archive"
    data_arch_dir.mkdir(parents=True, exist_ok=True)
    docs_arch_dir.mkdir(parents=True, exist_ok=True)

    arch_file = data_arch_dir / f"{archive_month}.json"
    existing_arch: dict[str, Any] = {}
    if arch_file.exists():
        try:
            existing_arch = json.loads(arch_file.read_text(encoding="utf-8"))
        except Exception:
            existing_arch = {}

    now_iso = meta.get("updated_at") or dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing_papers = existing_arch.get("papers") or {}

    # Global cross-group deduplication across all 4 subgroups (by id and normalized title)
    canonical_entries: dict[str, tuple[str, dict[str, Any]]] = {}
    title_to_key: dict[str, str] = {}

    for gid in SUBGROUPS:
        for old_p in existing_papers.get(gid, []):
            pid = old_p.get("id")
            if not pid:
                continue
            ntitle = normalize_title(old_p.get("title"))
            canon_key = title_to_key.get(ntitle, pid) if ntitle else pid
            if ntitle and ntitle not in title_to_key:
                title_to_key[ntitle] = canon_key
            item = dict(old_p)
            if canon_key not in canonical_entries:
                canonical_entries[canon_key] = (gid, item)
            else:
                prev_gid, prev_item = canonical_entries[canon_key]
                prev_ai = (prev_item.get("zh_summary") or {}).get("source") == "ai"
                curr_ai = (item.get("zh_summary") or {}).get("source") == "ai"
                prefer_curr = (
                    (item.get("primary_group") == gid and prev_item.get("primary_group") != prev_gid)
                    or (curr_ai and not prev_ai)
                )
                merged_item = dict(item if prefer_curr else prev_item)
                merged_item["archived_at"] = prev_item.get("archived_at") or item.get("archived_at") or now_iso
                if prev_ai and (merged_item.get("zh_summary") or {}).get("source") != "ai":
                    merged_item["zh_summary"] = prev_item["zh_summary"]
                canonical_entries[canon_key] = (gid if prefer_curr else prev_gid, merged_item)

    for gid in SUBGROUPS:
        for new_p in (payload.get("papers") or {}).get(gid, []):
            pid = new_p.get("id")
            if not pid:
                continue
            ntitle = normalize_title(new_p.get("title"))
            canon_key = pid
            if canon_key not in canonical_entries and ntitle and ntitle in title_to_key:
                canon_key = title_to_key[ntitle]
            if ntitle and ntitle not in title_to_key:
                title_to_key[ntitle] = canon_key

            incoming = dict(new_p)
            prev_pair = canonical_entries.get(canon_key)
            if prev_pair:
                _, old_p = prev_pair
                incoming["archived_at"] = old_p.get("archived_at") or now_iso
                old_sum = old_p.get("zh_summary") or {}
                new_sum = incoming.get("zh_summary") or {}
                if old_sum.get("source") == "ai" and new_sum.get("source") != "ai":
                    incoming["zh_summary"] = old_sum
            else:
                incoming["archived_at"] = now_iso
            canonical_entries[canon_key] = (gid, incoming)

    grouped_items: dict[str, list[dict[str, Any]]] = {gid: [] for gid in SUBGROUPS}
    for owner_gid, item in canonical_entries.values():
        target_gid = owner_gid if owner_gid in grouped_items else (item.get("primary_group") or "cas")
        if target_gid in grouped_items:
            grouped_items[target_gid].append(item)

    merged_papers: dict[str, list[dict[str, Any]]] = {}
    counts: dict[str, int] = {}
    for gid in SUBGROUPS:
        sorted_list = sorted(
            grouped_items[gid],
            key=lambda x: _sort_key_for_group(gid, x),
            reverse=True,
        )
        merged_papers[gid] = sorted_list
        counts[gid] = len(sorted_list)

    arch_payload = {
        "meta": {
            "lab": meta.get("lab", "YAO LAB"),
            "title": f"YAO LAB · {_month_label_zh(archive_month)}",
            "archive_month": archive_month,
            "window_start": existing_arch.get("meta", {}).get("window_start") or meta.get("window_start"),
            "window_end": end_date,
            "updated_at": now_iso,
            "total_selected": sum(counts.values()),
            "counts": counts,
        },
        "subgroups": payload.get("subgroups") or {},
        "papers": merged_papers,
    }

    arch_serialized = json.dumps(arch_payload, ensure_ascii=False, indent=2)
    arch_file.write_text(arch_serialized, encoding="utf-8")
    (docs_arch_dir / f"{archive_month}.json").write_text(arch_serialized, encoding="utf-8")

    # Rebuild archive_index.json across all YYYY-MM shards
    months_entries: list[dict[str, Any]] = []
    total_archived = 0
    for shard_path in sorted(data_arch_dir.glob("*.json"), reverse=True):
        m_name = shard_path.stem
        if not re.match(r"^\d{4}-\d{2}$", m_name):
            continue
        try:
            shard_data = json.loads(shard_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        s_meta = shard_data.get("meta") or {}
        s_counts = s_meta.get("counts") or {
            gid: len((shard_data.get("papers") or {}).get(gid, []))
            for gid in SUBGROUPS
        }
        s_total = sum(int(v) for v in s_counts.values())
        total_archived += s_total
        months_entries.append(
            {
                "month": m_name,
                "label": _month_label_zh(m_name),
                "file": f"data/archive/{m_name}.json",
                "total": s_total,
                "counts": s_counts,
                "updated_at": s_meta.get("updated_at", ""),
            }
        )

    archive_index = {
        "updated_at": now_iso,
        "total_archived": total_archived,
        "months": months_entries,
    }
    idx_serialized = json.dumps(archive_index, ensure_ascii=False, indent=2)
    (output_root / "data" / "archive_index.json").write_text(idx_serialized, encoding="utf-8")
    (output_root / "docs" / "data" / "archive_index.json").write_text(idx_serialized, encoding="utf-8")
    return archive_index


def write_outputs(payload: dict[str, Any], output_root: Path) -> list[Path]:
    data_json = output_root / "data" / "papers.json"
    docs_json = output_root / "docs" / "data" / "papers.json"
    docs_js = output_root / "docs" / "data" / "papers.js"

    for p in (data_json, docs_json, docs_js):
        p.parent.mkdir(parents=True, exist_ok=True)

    archive_index = update_monthly_archive(payload, output_root)

    serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    idx_serialized = json.dumps(archive_index, ensure_ascii=False, indent=2)
    data_json.write_text(serialized, encoding="utf-8")
    docs_json.write_text(serialized, encoding="utf-8")
    docs_js.write_text(
        "// Auto-generated by scripts/fetcher.py for file:// offline static viewing\n"
        f"window.__YAOLAB_PAPERS__ = {serialized};\n"
        f"window.__YAOLAB_ARCHIVE_INDEX__ = {idx_serialized};\n",
        encoding="utf-8",
    )
    return [
        data_json,
        docs_json,
        docs_js,
        output_root / "data" / "archive_index.json",
        output_root / "docs" / "data" / "archive_index.json",
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch latest literature for Yao Lab's 4 subgroups.")
    parser.add_argument("--days", type=int, default=7, help="Lookback days ending today (default: 7)")
    parser.add_argument("--start", type=str, default="", help="Explicit start date YYYY-MM-DD")
    parser.add_argument("--end", type=str, default="", help="Explicit end date YYYY-MM-DD")
    parser.add_argument("--max-per-group", type=int, default=20, help="Max papers per subgroup (default: 20)")
    parser.add_argument("--min-score", type=float, default=4.0, help="Minimum relevance score (default: 4.0)")
    parser.add_argument("--output-root", type=str, default=str(REPO_ROOT), help="Output repository root")
    parser.add_argument("--refresh-summaries-only", action="store_true", help="Re-apply summaries to existing data/papers.json without fetching")
    parser.add_argument("--exclude-archived", action="store_true", help="Exclude papers already present in data/archive/*.json from current selection")
    parser.add_argument("--rna-lookback-days", type=int, default=45, help="Extended rolling lookback days for probe fluorescent-RNA/RNA-imaging channels (default: 45)")
    args = parser.parse_args()

    out_root = Path(args.output_root)
    if args.refresh_summaries_only:
        existing_path = out_root / "data" / "papers.json"
        if not existing_path.exists():
            raise FileNotFoundError(f"Missing {existing_path}")
        payload = json.loads(existing_path.read_text(encoding="utf-8"))
        enrich_payload_with_summaries(payload, out_root)
        written = write_outputs(payload, out_root)
        safe_print("Refreshed summaries and written files:")
        for path in written:
            safe_print(f"  - {path}")
        return 0

    today = dt.date.today()
    end_date = args.end or today.strftime("%Y-%m-%d")
    if args.start:
        start_date = args.start
    else:
        end_dt = dt.date.fromisoformat(end_date)
        start_date = (end_dt - dt.timedelta(days=args.days)).strftime("%Y-%m-%d")

    exclude_ids: set[str] | None = None
    exclude_titles: set[str] | None = None
    if args.exclude_archived:
        exclude_ids, exclude_titles = load_archived_keys(out_root)
        safe_print(f"Loaded {len(exclude_ids)} archived ID keys / {len(exclude_titles)} archived title keys for strict deduplication")

    payload = fetch_all(
        start_date=start_date,
        end_date=end_date,
        max_per_group=args.max_per_group,
        min_score=args.min_score,
        exclude_ids=exclude_ids,
        exclude_titles=exclude_titles,
        rna_lookback_days=args.rna_lookback_days,
    )
    enrich_payload_with_summaries(payload, out_root)
    written = write_outputs(payload, out_root)
    safe_print("Written files:")
    for path in written:
        safe_print(f"  - {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
