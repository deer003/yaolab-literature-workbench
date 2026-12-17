"""Structured 3-part Chinese summarizer for Yao Lab Literature Workbench.

Produces `zh_summary` for every paper without character-length truncation:
  - what:       做了什么（研究内容、技术方案与关键定量结果）
  - innovation: 创新点（机制、分子设计或性能突破）
  - help:       课题帮助（对 Yao Lab 对应小组方向的启发与可复用思路）
  - source:     "ai" | "rule"

Supports persistent caching (`data/summaries_cache.json`), optional LLM batch
summarization via Gemini (`GEMINI_API_KEY`) or OpenAI-compatible endpoints
(`DEEPSEEK_API_KEY` / `OPENAI_API_KEY`), and a deterministic fallback.
Uses pure Python stdlib.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

GROUP_HINTS = {
    "cell": "细胞组（非遗传膜受体工程/DNA纳米/膜蛋白纳米环境/细胞力学/合成受体）",
    "protein": "蛋白组（AI从头蛋白设计/稀土铀酰结合蛋白/从头酶/蛋白自组装与表达纯化）",
    "probe": "探针组（使用RNA进行成像/荧光RNA发现与改造/RNA探针应用/RNA相分离与发光探针）",
    "cas": "Cas组（改进Cas功能用于检测/Cas与crRNA工程/蛋白质设计与定向进化/生物传感与POCT）",
}

HELP_BY_SUBTOPIC = {
    "膜受体编程/逻辑门控": "可借鉴其细胞膜表面受体的空间排布、多价结合与逻辑门控策略，用于细胞组非遗传受体信号重编程体系的设计与优化",
    "DNA纳米/膜纳米环境": "有助于指导细胞组开展膜蛋白纳米尺度的空间组织解析、DNA 折纸膜支架界面构建以及超分辨定量成像验证",
    "细胞力学/张力传感": "可为细胞组研发新型 DNA 张力探针、力触发信号转导机制研究及免疫细胞机械力感知评估提供直接参考",
    "合成受体/免疫与降解": "可拓展细胞组在靶向膜蛋白降解（如 LYTAC 思路）、合成 GPCR 或工程化免疫细胞治疗领域的工具库与体内验证方案",
    "AI从头设计/配体结合": "可直接参考其计算蛋白设计管线（骨架生成、序列设计、亲和力与可溶性优化），加速蛋白组小分子或靶点结合蛋白从头设计",
    "稀土/铀酰金属结合蛋白": "对蛋白组聚焦的 Lanmodulin、稀土元素选择性分离及海水提铀结合蛋白改造具有直接的机制参考与性能对标价值",
    "从头酶与功能蛋白": "可启发蛋白组在人工催化酶、时间分辨荧光蛋白及从头设计萤光素酶等高难度功能蛋白上的骨架与活性位点构建",
    "蛋白自组装与晶体工程": "为蛋白组设计 2D/3D 蛋白晶格、超分子水凝胶以及完善大肠杆菌可溶性表达和 FPLC 亲和纯化工艺提供参考",
    "RNA成像/活细胞示踪": "可直接为探针组提供使用荧光 RNA、dCas13、GlycoRNA、HCR 或分子信标在活细胞及组织原位实现高信噪比、单分子及多色 RNA 成像的技术参考",
    "荧光RNA结构改造": "可直接为探针组提供荧光 RNA（FLAPs）与 RNA 折纸（RNA origami）晶体/电镜结构解析、生色团氢键工程、修饰核苷（m1Ψ / 2'-F）适配、分体/二聚化与血清稳定纳米器件的设计范式",
    "荧光RNA发现与应用": "可启发探针组发掘新型点亮型荧光 RNA 并将其拓展至活细胞/超分辨动态成像、基因编码代谢物生物传感、核糖开关及邻近标记等创新应用",
    "荧光RNA发现与改造": "可直接为探针组提供新型点亮型荧光 RNA（FLAPs）筛选、结构解析、生色团氢键工程、修饰核苷（如 m1Ψ）适配及亮度/光稳定性提升的设计范式",
    "荧光RNA/RNA探针应用": "可启发探针组将荧光 RNA 与 RNA 探针拓展至活细胞/超分辨动态成像、基因编码小分子/代谢物生物传感、核糖开关及 RNA 邻近标记（如 RhoBAST-ID）等创新应用场景",
    "荧光RNA适配体/RNA成像": "可为探针组优化点亮型荧光 RNA 适配体亮度、光稳定性、双色正交性能及活细胞低背景 RNA 成像提供分子设计参考",
    "RNA相分离/无膜细胞器": "可拓展探针组在哺乳动物细胞内人工 RNA 凝聚体调控、相分离动态追踪及无膜亚细胞器成像工具构建上的研究思路",
    "生物/化学发光与余辉成像": "可启发探针组开发高信噪比化学发光、余辉纳米探针及新型萤光素底物，推动活体深层组织与多模态成像应用",
    "近红外/超分辨与分子探针": "可借鉴其近红外生色团结构修饰、AIE/分子转子荧光开关机制或超分辨成像策略，赋能探针组新型有机探针分子研发",
    "Cas功能改造/检测工程": "可直接参考其对 Cas12a/Cas13a 反式或顺式切割活性、crRNA/分体式 crRNA 架构、PAM 限制解除及非 FRET 报告体系的理性工程改造，赋能 Cas 组核心检测性能升级",
    "CRISPR诊断/反式切割": "可直接参考其 Cas12a/Cas13a 顺式或反式切割机制调控、免扩增增敏策略及低背景报告探针设计，提升检测灵敏度",
    "POCT/等温扩增与实际样品": "有助于 Cas 组攻克一锅法等温扩增与 Cas 切割兼容难题，以及血液/唾液/尿液/环境复杂实际样品中的抗干扰 POCT 转化",
    "无细胞生物传感/回路": "可启发 Cas 组将链置换电路、核糖开关或动态范围调控策略引入无细胞（Cell-Free）生物传感器与便携冻干检测体系",
    "Cas蛋白与PAM/变构工程": "可为 Cas 组联合蛋白组开展 Cas 变体 PAM 拓展、crRNA 支架重塑及变构蛋白开关的机器学习理性设计提供重要参照",
}


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val:
            os.environ[key] = val


def _clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def enforce_budget(summary: dict[str, Any], max_total: int | None = None) -> dict[str, str]:
    """Normalize 3-part summary fields without truncating when max_total is None."""
    what = _clean_text(str(summary.get("what") or "")) or "报道该领域最新实验或计算方法研究。"
    innovation = _clean_text(str(summary.get("innovation") or "")) or "结合新分子工具或算法策略提升目标体系性能。"
    help_txt = _clean_text(str(summary.get("help") or "")) or "为本组相关分子工具设计、机制验证或组会子刊对标提供直接参考。"
    source = str(summary.get("source") or "rule")

    if max_total is not None and len(what) + len(innovation) + len(help_txt) > max_total:
        # Optional explicit cap only if caller requests it
        cap = max(30, max_total // 3)
        what = what[:cap]
        innovation = innovation[:cap]
        help_txt = help_txt[: max(20, max_total - len(what) - len(innovation))]

    return {
        "what": what,
        "innovation": innovation,
        "help": help_txt,
        "source": source,
    }


def make_rule_summary(paper: dict[str, Any]) -> dict[str, str]:
    title = _clean_text(paper.get("title") or "")
    journal = _clean_text(paper.get("journal") or "")
    abstract = _clean_text(paper.get("abstract") or "")
    subtopics = paper.get("zh_subtopics") or []
    kws = paper.get("matched_keywords") or []
    subtopic = subtopics[0] if subtopics else "核心方向"
    kw_str = "、".join(kws[:5]) if kws else "核心分子工具"

    what = f"发表于《{journal}》的论文《{title}》围绕{subtopic}方向开展研究"
    if abstract:
        first_sent = abstract.split(". ")[0][:160].rstrip(".")
        what += f"，核心聚焦：{first_sent}。"
    else:
        what += "（当前公开数据库暂未返回完整英文摘要）。"

    tier = paper.get("journal_tier_label") or "期刊"
    innovation = f"该研究属于{tier}成果，重点围绕 {kw_str} 等关键技术或靶点进行设计、机理探索或性能验证。"
    help_txt = HELP_BY_SUBTOPIC.get(
        subtopic,
        "可结合摘要及原文实验细节，作为本组课题方案优化与组会子刊分析对比的参考素材。",
    ) + "。"

    return enforce_budget(
        {"what": what, "innovation": innovation, "help": help_txt, "source": "rule"},
        max_total=None,
    )


def _extract_json_block(text: str) -> Any:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if m:
        text = m.group(1).strip()
    return json.loads(text)


def _call_llm_batch(papers_batch: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip() or os.environ.get("GOOGLE_API_KEY", "").strip()
    deepseek_key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if not (gemini_key or deepseek_key or openai_key):
        return {}

    items_desc = []
    for p in papers_batch:
        gname = GROUP_HINTS.get(p.get("primary_group", ""), "科研组")
        items_desc.append(
            {
                "id": p["id"],
                "group": gname,
                "title": p.get("title", ""),
                "journal": p.get("journal", ""),
                "abstract": (p.get("abstract") or "")[:1800],
            }
        )

    prompt = (
        "你是湖南大学YAO LAB的资深科研文献分析助手。请为下列每篇文献撰写详实、专业、有深度的中文三段式深度总结（不限制字数，建议每篇总计约 220–360 字，每部分约 75–120 字）：\n"
        "1) what（做了什么）：讲清研究背景与科学问题、构建的分子工具/蛋白/探针/传感体系与关键实验或计算流程，以及摘要中报道的核心定量结果（如亲和力、检出限、增强倍数、体内外模型等）；\n"
        "2) innovation（创新点）：拆解相较于传统方法在分子机制、化学/结构设计、信号放大或计算算法上的具体突破与差异化优势；\n"
        "3) help（课题帮助）：紧扣该文献所属 Yao Lab 小组的研究方向与在研体系，给出具体的实验设计借鉴、分子改造切入点或组会子刊对比视角。\n"
        "严格要求：\n"
        "- 内容必须严格基于文献标题与摘要事实，若某篇摘要缺失或为勘误，不得编造未提及的数据或实验细节；\n"
        '- 仅输出一个 JSON 对象，键为文献 id，值为 {"what": "...", "innovation": "...", "help": "..."}。\n\n'
        f"文献列表：\n{json.dumps(items_desc, ensure_ascii=False)}"
    )

    raw_reply = ""
    if gemini_key:
        model = os.environ.get("LLM_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
        body = json.dumps(
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
            }
        ).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=60) as resp:
            res_json = json.loads(resp.read().decode("utf-8"))
        raw_reply = res_json["candidates"][0]["content"]["parts"][0]["text"]
    else:
        api_key = deepseek_key or openai_key
        default_base = "https://api.deepseek.com/v1" if deepseek_key else "https://api.openai.com/v1"
        base_url = (os.environ.get("OPENAI_BASE_URL") or default_base).rstrip("/")
        default_model = "deepseek-chat" if deepseek_key else "gpt-4o-mini"
        model = os.environ.get("LLM_MODEL", default_model).strip() or default_model
        body = json.dumps(
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            res_json = json.loads(resp.read().decode("utf-8"))
        raw_reply = res_json["choices"][0]["message"]["content"]

    parsed = _extract_json_block(raw_reply)
    out: dict[str, dict[str, str]] = {}
    if isinstance(parsed, dict):
        for pid, val in parsed.items():
            if isinstance(val, dict) and val.get("what"):
                out[pid] = enforce_budget(
                    {
                        "what": val.get("what", ""),
                        "innovation": val.get("innovation", ""),
                        "help": val.get("help", ""),
                        "source": "ai",
                    },
                    max_total=None,
                )
    return out


def load_cache(cache_path: Path) -> dict[str, dict[str, str]]:
    if not cache_path.exists():
        return {}
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_cache(cache_path: Path, cache: dict[str, dict[str, str]]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def enrich_payload_with_summaries(payload: dict[str, Any], repo_root: Path | None = None) -> dict[str, Any]:
    root = repo_root or REPO_ROOT
    load_dotenv(root / ".env")
    cache_path = root / "data" / "summaries_cache.json"
    cache = load_cache(cache_path)

    all_papers: list[dict[str, Any]] = []
    for gid in ("cell", "protein", "probe", "cas"):
        all_papers.extend(payload.get("papers", {}).get(gid, []))

    missing = [p for p in all_papers if p["id"] not in cache or cache[p["id"]].get("source") != "ai"]
    if missing:
        for i in range(0, len(missing), 8):
            batch = missing[i : i + 8]
            try:
                generated = _call_llm_batch(batch)
                cache.update(generated)
            except (urllib.error.URLError, TimeoutError, Exception):
                pass

    for p in all_papers:
        cached = cache.get(p["id"])
        if cached and cached.get("what") and cached.get("innovation") and cached.get("help"):
            summary = enforce_budget(cached, max_total=None)
        else:
            summary = make_rule_summary(p)
        p["zh_summary"] = summary
        cache[p["id"]] = summary

    save_cache(cache_path, cache)
    return payload


def merge_part_files(part_paths: list[Path], cache_path: Path) -> int:
    cache = load_cache(cache_path)
    added = 0
    for path in part_paths:
        if not path.exists():
            continue
        part = json.loads(path.read_text(encoding="utf-8"))
        for pid, val in part.items():
            if isinstance(val, dict):
                cache[pid] = enforce_budget(
                    {
                        "what": val.get("what", ""),
                        "innovation": val.get("innovation", ""),
                        "help": val.get("help", ""),
                        "source": val.get("source", "ai"),
                    },
                    max_total=None,
                )
                added += 1
    save_cache(cache_path, cache)
    return added


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage Yao Lab 3-part Chinese paper summaries.")
    parser.add_argument("--merge-parts", nargs="+", help="Merge per-group summary JSON files into cache")
    parser.add_argument("--output-root", default=str(REPO_ROOT), help="Repository root")
    args = parser.parse_args()

    root = Path(args.output_root)
    if args.merge_parts:
        count = merge_part_files([Path(p) for p in args.merge_parts], root / "data" / "summaries_cache.json")
        print(f"Merged {count} summaries into {root / 'data' / 'summaries_cache.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
