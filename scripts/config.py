"""Configuration for Yao Lab Literature Workbench.

Defines the 4 Yao Lab research subgroups (derived from the Yaolab ima knowledge base),
API query templates, weighted keyword scoring, Chinese sub-direction taggers,
noise-filtering penalties, and journal tier rules.
"""

from __future__ import annotations

SUBGROUPS = {
    "cell": {
        "id": "cell",
        "name": "细胞组",
        "full_name": "细胞组（细胞调控组）",
        "pi": "王洪辉",
        "accent": "#2563EB",
        "accent_soft": "#EFF6FF",
        "tagline": "核酸适配体门控/逻辑门 · DNA纳米调控细胞功能 · 膜受体与力学编程",
        "positioning": (
            "严格聚焦以核酸适配体（Aptamer）、DNA 逻辑门控/链置换电路及 DNA 纳米结构"
            "（折纸、四面体、框架核酸等）为核心工程工具，对细胞膜表面受体激活、二聚化/聚集、"
            "跨膜信号转导、免疫识别或靶向膜蛋白降解等细胞功能进行非遗传可编程调控的研究。"
        ),
        "sub_directions": [
            "核酸适配体门控与 DNA 逻辑电路调控细胞功能（Aptamer gating / DNA logic / TMSD / DNAzyme）",
            "DNA 纳米支架调控膜受体空间组织与动力学（DNA Origami / Tetrahedron / 多价适配体）",
            "适配体介导免疫细胞识别与靶向膜蛋白降解（双特异性适配体 / Aptamer-LYTAC）",
            "DNA 张力探针与膜蛋白超分辨纳米解析（DNA tension probe / DNA-PAINT）",
        ],
        "core_tools": [
            "Aptamer Gating", "DNA Logic Gate", "TMSD 链置换",
            "DNA Origami / Tetrahedron", "DNAzyme", "Aptamer-LYTAC",
            "DNA Tension Probe", "DNA-PAINT",
        ],
        "benchmark_labs": [
            "Wendell A. Lim", "Peng Yin", "Ralf Jungmann",
            "Erik Winfree", "Yamuna Krishnan", "谭蔚泓", "刘郑",
        ],
        "pubmed_queries": [
            '("aptamer"[Title/Abstract] OR "DNA logic"[Title/Abstract] OR "strand displacement"[Title/Abstract] OR "DNA circuit"[Title/Abstract] OR "DNA nanomachine"[Title/Abstract] OR "DNA nanorobot"[Title/Abstract] OR "DNAzyme"[Title/Abstract]) AND ("cell surface"[Title/Abstract] OR "receptor"[Title/Abstract] OR "cell signaling"[Title/Abstract] OR "cell regulation"[Title/Abstract] OR "cell function"[Title/Abstract] OR "membrane"[Title/Abstract] OR "T cell"[Title/Abstract] OR "immune cell"[Title/Abstract] OR "cancer cell"[Title/Abstract] OR "degradation"[Title/Abstract]) NOT ("case report"[Publication Type] OR "review"[Publication Type])',
            '("DNA nanotechnology"[Title/Abstract] OR "DNA origami"[Title/Abstract] OR "DNA tetrahedron"[Title/Abstract] OR "DNA framework"[Title/Abstract] OR "DNA scaffold"[Title/Abstract] OR "DNA-PAINT"[Title/Abstract] OR "DNA tension"[Title/Abstract]) AND ("cell"[Title/Abstract] OR "membrane"[Title/Abstract] OR "receptor"[Title/Abstract]) NOT ("case report"[Publication Type])',
        ],
        "openalex_queries": [
            "aptamer cell receptor",
            "aptamer logic cell",
            "DNA tetrahedron cell",
            "DNA origami membrane",
            "DNA scaffold cell",
            "aptamer membrane",
        ],
        "keywords": {
            "aptamer": 5.5,
            "aptamer-gated": 6.0,
            "bispecific aptamer": 6.0,
            "multivalent aptamer": 6.0,
            "aptamer-lytac": 6.0,
            "dna logic": 6.0,
            "logic gate": 5.5,
            "logic circuit": 5.5,
            "strand displacement": 5.5,
            "toehold": 4.5,
            "dna origami": 5.0,
            "dna tetrahedron": 5.0,
            "dna framework": 5.0,
            "dna scaffold": 5.0,
            "dna nanomachine": 5.5,
            "dna nanorobot": 5.5,
            "dna walker": 5.0,
            "dna nanotechnology": 4.5,
            "dna-paint": 4.5,
            "dnazyme": 4.5,
            "dna tension": 5.0,
            "tension probe": 4.0,
            "receptor dimerization": 4.5,
            "lytac": 4.5,
            "synthetic gpcr": 4.5,
            "synnotch": 4.5,
            "cell surface": 2.5,
            "membrane protein": 2.0,
            "receptor": 1.0,
            "t cell": 2.0,
            "immune cell": 2.0,
            "nanodomain": 3.0,
            "targeted protein degradation": 2.5,
        },
        "subtopic_rules": [
            ("适配体门控/DNA逻辑电路", ["aptamer", "aptamer-gated", "dna logic", "logic gate", "logic circuit", "strand displacement", "toehold", "dnazyme", "dna nanomachine", "dna nanorobot"]),
            ("DNA纳米支架/膜受体调控", ["dna origami", "dna tetrahedron", "dna framework", "dna scaffold", "dna nanotechnology", "receptor dimerization", "multivalent aptamer"]),
            ("适配体免疫/靶向蛋白降解", ["bispecific aptamer", "aptamer-lytac", "lytac", "targeted protein degradation", "synthetic gpcr", "synnotch", "t cell", "immune cell"]),
            ("DNA力学探针/膜超分辨", ["dna tension", "tension probe", "dna-paint", "nanodomain"]),
        ],
    },
    "protein": {
        "id": "protein",
        "name": "蛋白组",
        "full_name": "蛋白组",
        "pi": "黄燕",
        "accent": "#7C3AED",
        "accent_soft": "#F5F3FF",
        "tagline": "AI蛋白从头设计 · 稀土/铀酰结合蛋白 · 蛋白自组装与表达纯化",
        "positioning": (
            "以“重组蛋白表达纯化与互作表征”为湿实验底座，深度融合 AI/计算驱动的"
            "蛋白从头设计（De Novo Protein Design），重点攻坚小分子/药物结合蛋白、"
            "稀土（Lanmodulin）与铀酰离子超高亲和力捕获蛋白、从头酶/萤光素酶"
            "以及 2D/3D 蛋白晶体自组装。"
        ),
        "sub_directions": [
            "AI 从头设计配体/小分子结合蛋白（RFdiffusion / RoseTTAFold / AlphaFold 3）",
            "稀土与铀酰选择性识别蛋白（Lanmodulin / RTX / TIM barrel 金属结合）",
            "从头酶与时间分辨/发光蛋白设计（De novo luciferase / enzyme design）",
            "蛋白超分子晶体自组装与表达纯化工程（2D/3D 晶格 / 蛋白水凝胶）",
        ],
        "core_tools": [
            "RFdiffusion", "RoseTTAFold", "AlphaFold 3", "ProteinMPNN",
            "Lanmodulin", "AMBER / MMPBSA", "Ni-NTA / FPLC 纯化",
        ],
        "benchmark_labs": [
            "David Baker", "Joseph Cotruvo", "Akif Tezcan", "Chuan He",
        ],
        "pubmed_queries": [
            '("de novo protein design"[Title/Abstract] OR "RFdiffusion"[Title/Abstract] OR "ProteinMPNN"[Title/Abstract] OR "protein design"[Title/Abstract]) AND ("binding"[Title/Abstract] OR "enzyme"[Title/Abstract] OR "structure"[Title/Abstract] OR "AlphaFold"[Title/Abstract]) NOT ("case report"[Publication Type])',
            '("lanmodulin"[Title/Abstract] OR "lanthanide binding"[Title/Abstract] OR "uranyl"[Title/Abstract] OR "protein crystal"[Title/Abstract] OR "protein assembly"[Title/Abstract]) AND ("protein"[Title/Abstract] OR "peptide"[Title/Abstract]) NOT ("case report"[Publication Type])',
        ],
        "openalex_queries": [
            "de novo protein design RFdiffusion binder",
            "lanmodulin lanthanide separation protein",
            "de novo enzyme design luciferase protein",
            "protein self-assembly 2D 3D crystal",
        ],
        "keywords": {
            "de novo protein": 5.0,
            "protein design": 4.5,
            "rfdiffusion": 5.0,
            "rosettafold": 4.5,
            "proteinmpnn": 4.5,
            "alphafold": 3.0,
            "ligand-binding protein": 4.5,
            "ligand binding": 3.0,
            "binder": 3.0,
            "lanmodulin": 5.5,
            "lanthanide": 4.0,
            "rare earth": 4.0,
            "uranyl": 5.0,
            "uranium": 3.5,
            "de novo enzyme": 4.5,
            "luciferase": 3.0,
            "protein assembly": 3.5,
            "protein crystal": 4.0,
            "supramolecular protein": 4.0,
            "molecular dynamics": 2.0,
            "crystallography": 2.5,
            "allosteric": 2.5,
            "hydrogel": 2.0,
            "purification": 1.8,
            "recombinant": 1.5,
            "zero-shot": 3.0,
            "generative": 2.2,
        },
        "subtopic_rules": [
            ("AI从头设计/配体结合", ["de novo protein", "protein design", "rfdiffusion", "rosettafold", "proteinmpnn", "alphafold", "binder", "zero-shot", "ligand binding"]),
            ("稀土/铀酰金属结合蛋白", ["lanmodulin", "lanthanide", "rare earth", "uranyl", "uranium"]),
            ("从头酶与功能蛋白", ["de novo enzyme", "luciferase", "allosteric", "enzyme"]),
            ("蛋白自组装与晶体工程", ["protein assembly", "protein crystal", "supramolecular", "crystallography", "hydrogel"]),
        ],
    },
    "probe": {
        "id": "probe",
        "name": "探针组",
        "full_name": "探针组",
        "pi": "旷实",
        "accent": "#059669",
        "accent_soft": "#ECFDF5",
        "tagline": "荧光RNA适配体 · 活细胞/超分辨成像 · 生物发光与多模态探针",
        "positioning": (
            "以化学生物学分子探针与点亮型荧光 RNA 适配体（Light-up Fluorescent RNA Aptamers）"
            "为双核心，打通从染料生色团设计、RNA 适配体晶体结构解析与 SELEX 筛选，"
            "到活细胞 RNA 超分辨成像、RNA 相分离无膜细胞器、Aβ 斑块多模态成像与生物/化学发光成像的完整链条。"
        ),
        "sub_directions": [
            "荧光 RNA/DNA 适配体与活细胞 RNA 成像（Pepper / RhoBAST / Squash / Clivia）",
            "RNA 相分离与人工无膜亚细胞器（RNA condensates）",
            "近红外/AIE/分子转子染料与多模态探针（Aβ 斑块 / 糖 RNA / 超分辨 SMLM）",
            "生物发光、化学发光与余辉成像（Luciferin / CFz / 二氧杂环丁烷）",
        ],
        "core_tools": [
            "Fluorogenic RNA Aptamer", "Pepper / RhoBAST / Broccoli",
            "SMLM / STED 超分辨", "AIE / 分子转子", "Bioluminescence / Afterglow",
            "SELEX", "QMFluor / Aβ 探针",
        ],
        "benchmark_labs": [
            "Samie Jaffrey", "Andres Jäschke", "Michael Z. Lin",
            "Doron Shabat", "Matthew Disney", "Robert Singer", "张凡", "李乐乐",
        ],
        "pubmed_queries": [
            '("fluorescent RNA"[Title/Abstract] OR "fluorogenic RNA"[Title/Abstract] OR "RNA aptamer"[Title/Abstract] OR "RNA imaging"[Title/Abstract]) AND ("live cell"[Title/Abstract] OR "fluorescence"[Title/Abstract] OR "imaging"[Title/Abstract] OR "condensate"[Title/Abstract]) NOT ("case report"[Publication Type])',
            '("bioluminescence"[Title/Abstract] OR "chemiluminescence"[Title/Abstract] OR "afterglow"[Title/Abstract] OR "fluorescent probe"[Title/Abstract]) AND ("imaging"[Title/Abstract] OR "amyloid"[Title/Abstract] OR "near-infrared"[Title/Abstract] OR "super-resolution"[Title/Abstract]) NOT ("case report"[Publication Type])',
        ],
        "openalex_queries": [
            "fluorogenic RNA aptamer live-cell imaging",
            "bioluminescence chemiluminescence afterglow imaging probe",
            "RNA condensates phase separation mammalian cells",
            "near-infrared fluorescent probe amyloid beta imaging",
        ],
        "keywords": {
            "fluorescent rna": 5.0,
            "fluorogenic rna": 5.5,
            "rna aptamer": 4.5,
            "rna imaging": 4.5,
            "rhobast": 5.5,
            "broccoli": 4.0,
            "spinach": 3.5,
            "pepper": 3.5,
            "squash": 4.0,
            "clivia": 5.0,
            "fluorogenic": 4.0,
            "bioluminescence": 4.0,
            "chemiluminescence": 4.5,
            "afterglow": 4.5,
            "luciferin": 4.0,
            "fluorescent probe": 3.5,
            "near-infrared": 3.0,
            "nir-ii": 4.0,
            "aie": 3.5,
            "aggregation-induced emission": 4.0,
            "molecular rotor": 4.5,
            "amyloid": 3.0,
            "phase separation": 3.5,
            "rna condensate": 4.5,
            "membraneless": 3.5,
            "super-resolution": 3.0,
            "smlm": 4.0,
            "sted": 3.5,
            "glycorna": 5.0,
            "selex": 3.0,
            "rhodamine": 3.5,
        },
        "subtopic_rules": [
            ("荧光RNA适配体/RNA成像", ["fluorescent rna", "fluorogenic rna", "rna aptamer", "rna imaging", "rhobast", "broccoli", "pepper", "squash", "clivia", "glycorna", "selex"]),
            ("RNA相分离/无膜细胞器", ["phase separation", "rna condensate", "membraneless"]),
            ("生物/化学发光与余辉成像", ["bioluminescence", "chemiluminescence", "afterglow", "luciferin"]),
            ("近红外/超分辨与分子探针", ["fluorescent probe", "near-infrared", "nir-ii", "aie", "aggregation-induced emission", "molecular rotor", "amyloid", "super-resolution", "smlm", "sted", "rhodamine"]),
        ],
    },
    "cas": {
        "id": "cas",
        "name": "Cas 组",
        "full_name": "Cas 组",
        "pi": "雷春阳",
        "accent": "#D97706",
        "accent_soft": "#FFFBEB",
        "tagline": "CRISPR-Cas生物传感 · 无细胞诊断回路 · Cas/蛋白设计31学者追踪",
        "positioning": (
            "围绕 CRISPR-Cas 生物分析与分子诊断以及无细胞（Cell-Free）生物传感器两条主线，"
            "深入挖掘 Cas12a / Cas13a / Cas9 / Cas6 的顺式/反式切割机制、蛋白与 PAM 理性工程改造，"
            "结合等温扩增、DNA 链置换与微流控/纸基平台，实现高灵敏、免扩增、便携式（POCT）与实际复杂样品检测；"
            "同时叠加蛋白质设计领域 31 位核心学者（A线方法与生成模型 / B线应用与验证）的一作/通讯设计导向进展追踪。"
        ),
        "sub_directions": [
            "CRISPR-Cas12a/13a 核酸超敏诊断与实际样品（POCT / 免扩增 / 一锅法）",
            "非核酸靶标拓展与力/酶耦合传感（小分子 / 酶活性 / MCATS）",
            "无细胞生物传感器与信号放大回路（Cell-Free / ROSALIND / 核糖开关）",
            "Cas 蛋白、PAM 变体与变构开关的 AI/蛋白质工程改造",
            "AI 蛋白质设计核心学者定向追踪（31位 A线方法与生成模型 / B线应用与验证）",
        ],
        "core_tools": [
            "Cas12a / Cas13a / Cas9", "Trans-cleavage 反式切割",
            "DETECTR / SHERLOCK", "RPA / LAMP 等温扩增",
            "Cell-Free Biosensor", "PAM Engineering", "AI蛋白设计 (31学者追踪)",
        ],
        "benchmark_labs": [
            "Jennifer Doudna", "Feng Zhang", "Julius Lucks", "Yingfu Li", "Feng Li",
            "David Baker", "卢培龙", "曹龙兴", "吴边", "Brian Kuhlman", "Bruno Correia",
        ],
        "pubmed_queries": [
            '("CRISPR"[Title/Abstract] OR "Cas12a"[Title/Abstract] OR "Cas13a"[Title/Abstract]) AND ("biosensor"[Title/Abstract] OR "detection"[Title/Abstract] OR "diagnostics"[Title/Abstract] OR "trans-cleavage"[Title/Abstract] OR "point-of-care"[Title/Abstract]) NOT ("case report"[Publication Type])',
            '("cell-free biosensor"[Title/Abstract] OR "cell-free transcription"[Title/Abstract] OR "PAM variant"[Title/Abstract] OR "Cas9 engineering"[Title/Abstract] OR "amplification-free"[Title/Abstract]) AND ("CRISPR"[Title/Abstract] OR "biosensor"[Title/Abstract] OR "Cas"[Title/Abstract]) NOT ("case report"[Publication Type])',
        ],
        "openalex_queries": [
            "CRISPR Cas12a Cas13a biosensor diagnostics trans-cleavage",
            "cell-free biosensor transcription genetic circuit",
            "CRISPR Cas9 PAM engineering protein variant",
            "amplification-free CRISPR point-of-care diagnostics",
        ],
        "keywords": {
            "cas12a": 5.0,
            "cas12": 4.0,
            "cas13a": 5.0,
            "cas13": 4.0,
            "cas14": 4.5,
            "cas6": 4.0,
            "crispr": 3.0,
            "trans-cleavage": 5.5,
            "collateral cleavage": 5.0,
            "biosensor": 3.5,
            "diagnostics": 2.5,
            "point-of-care": 3.5,
            "amplification-free": 4.5,
            "one-pot": 4.0,
            "rpa": 3.5,
            "lamp": 3.0,
            "isothermal amplification": 3.5,
            "cell-free": 4.0,
            "riboswitch": 3.5,
            "pam": 3.5,
            "crrna": 4.0,
            "detectr": 5.0,
            "sherlock": 5.0,
            "lateral flow": 3.0,
            "microfluidic": 2.5,
            "electrochemical": 2.5,
            "microrna": 2.5,
            "allosteric": 2.5,
        },
        "subtopic_rules": [
            ("CRISPR诊断/反式切割", ["cas12a", "cas13a", "cas12", "cas13", "trans-cleavage", "collateral cleavage", "detectr", "sherlock", "amplification-free", "one-pot"]),
            ("POCT/等温扩增与实际样品", ["point-of-care", "rpa", "lamp", "isothermal amplification", "lateral flow", "microfluidic", "electrochemical", "diagnostics"]),
            ("无细胞生物传感/回路", ["cell-free", "riboswitch", "biosensor", "microrna"]),
            ("Cas蛋白与PAM/变构工程", ["pam", "crrna", "cas6", "cas9", "allosteric"]),
            ("蛋白设计·A线方法/生成", ["generative", "diffusion", "rfdiffusion", "proteinmpnn", "inverse folding", "language model", "sequence design"]),
            ("蛋白设计·B线应用/验证", ["binder", "antibody design", "enzyme design", "de novo", "protein design", "miniprotein", "nanomaterial"]),
        ],
    },
}

# 31 Protein-Design Core Scholars tracked for Cas 组 (merged lightweight tracking)
CAS_TRACKED_SCHOLARS = [
    # A线（方法与生成模型）
    {"name_zh": "David Baker", "name_en": "David Baker", "institution": "华盛顿大学蛋白质设计研究所", "line": "A线", "openalex_id": "A5053192926", "institution_hint": "Washington"},
    {"name_zh": "Brian Kuhlman", "name_en": "Brian Kuhlman", "institution": "北卡罗来纳大学", "line": "A线", "openalex_id": "A5013989048", "institution_hint": "North Carolina"},
    {"name_zh": "Tanja Kortemme", "name_en": "Tanja Kortemme", "institution": "加州大学旧金山分校", "line": "A线", "openalex_id": "A5000906927", "institution_hint": "San Francisco"},
    {"name_zh": "Po-Ssu Huang", "name_en": "Po-Ssu Huang", "institution": "斯坦福大学", "line": "A线", "openalex_id": "A5021369429", "institution_hint": "Stanford"},
    {"name_zh": "Dek Woolfson", "name_en": "Dek Woolfson", "institution": "布里斯托大学", "line": "A线", "openalex_id": "A5023900250", "institution_hint": "Bristol"},
    {"name_zh": "Sarel Fleishman", "name_en": "Sarel Fleishman", "institution": "魏茨曼研究所", "line": "A线", "openalex_id": "A5031768744", "institution_hint": "Weizmann"},
    {"name_zh": "Bruno Correia", "name_en": "Bruno Correia", "institution": "洛桑联邦理工", "line": "A线", "openalex_id": "A5040838563", "institution_hint": "Lausanne"},
    {"name_zh": "Alexander Rives", "name_en": "Alexander Rives", "institution": "EvolutionaryScale", "line": "A线", "openalex_id": "A5029063409", "institution_hint": "New York"},
    {"name_zh": "Minkyung Baek", "name_en": "Minkyung Baek", "institution": "首尔大学", "line": "A线", "openalex_id": "A5044961635", "institution_hint": "Seoul"},
    {"name_zh": "Sergey Ovchinnikov", "name_en": "Sergey Ovchinnikov", "institution": "麻省理工", "line": "A线", "openalex_id": "A5084204507", "institution_hint": "Massachusetts"},
    {"name_zh": "Martin Steinegger", "name_en": "Martin Steinegger", "institution": "首尔大学", "line": "A线", "openalex_id": "A5019985343", "institution_hint": "Seoul"},
    {"name_zh": "Mohammed AlQuraishi", "name_en": "Mohammed AlQuraishi", "institution": "哥伦比亚大学", "line": "A线", "openalex_id": "A5002987125", "institution_hint": "Columbia"},
    {"name_zh": "Debora Marks", "name_en": "Debora Marks", "institution": "哈佛医学院", "line": "A线", "openalex_id": "A5022191527", "institution_hint": "Harvard"},
    {"name_zh": "Noelia Ferruz", "name_en": "Noelia Ferruz", "institution": "巴塞罗那 CRG", "line": "A线", "openalex_id": "A5004684799", "institution_hint": "Genomic Regulation"},
    {"name_zh": "Gevorg Grigoryan", "name_en": "Gevorg Grigoryan", "institution": "达特茅斯学院 / Generate Biomedicines", "line": "A线", "openalex_id": "A5031865026", "institution_hint": "Dartmouth"},
    {"name_zh": "Joshua Meier", "name_en": "Joshua Meier", "institution": "Chai Discovery 团队", "line": "A线", "openalex_id": "A5013933539", "institution_hint": "Meta"},
    {"name_zh": "卢培龙", "name_en": "Peilong Lu", "institution": "西湖大学", "line": "A线", "openalex_id": "A5102865471", "institution_hint": "Westlake"},
    {"name_zh": "曹龙兴", "name_en": "Longxing Cao", "institution": "西湖大学", "line": "A线", "openalex_id": "A5007320992", "institution_hint": "Westlake"},
    {"name_zh": "陈子博", "name_en": "Zibo Chen", "institution": "西湖大学", "line": "A线", "openalex_id": "A5067021586", "institution_hint": "Westlake"},
    {"name_zh": "刘海燕", "name_en": "Haiyan Liu", "institution": "中国科学技术大学", "line": "A线", "openalex_id": "A5049584421", "institution_hint": "Science and Technology of China"},
    {"name_zh": "陈泉", "name_en": "Quan Chen", "institution": "中国科学技术大学", "line": "A线", "openalex_id": "A5101604337", "institution_hint": "Science and Technology of China"},
    {"name_zh": "豆佳宜", "name_en": "Jiayi Dou", "institution": "上海科技大学", "line": "A线", "openalex_id": "A5064586384", "institution_hint": "ShanghaiTech"},
    {"name_zh": "来鲁华", "name_en": "Luhua Lai", "institution": "北京大学", "line": "A线", "openalex_id": "A5064049271", "institution_hint": "Peking"},
    # B线（应用与验证）
    {"name_zh": "Neil P. King", "name_en": "Neil P. King", "institution": "华盛顿大学", "line": "B线", "openalex_id": "A5016851342", "institution_hint": "Washington"},
    {"name_zh": "William DeGrado", "name_en": "William DeGrado", "institution": "加州大学旧金山分校", "line": "B线", "openalex_id": "A5021623971", "institution_hint": "San Francisco"},
    {"name_zh": "K. Christopher Garcia", "name_en": "K. Christopher Garcia", "institution": "斯坦福大学", "line": "B线", "openalex_id": "A5017426114", "institution_hint": "Stanford"},
    {"name_zh": "Gabriel Rocklin", "name_en": "Gabriel Rocklin", "institution": "西北大学", "line": "B线", "openalex_id": "A5065846695", "institution_hint": "Northwestern"},
    {"name_zh": "张岩", "name_en": "Yan Zhang", "institution": "浙江大学", "line": "B线", "openalex_id": "A5100456327", "institution_hint": "Zhejiang"},
    {"name_zh": "吴边", "name_en": "Bian Wu", "institution": "北京化工大学", "line": "B线", "openalex_id": "A5045104920", "institution_hint": "Beijing University of Chemical Technology"},
    {"name_zh": "王顺智", "name_en": "Shunzhi Wang", "institution": "华盛顿大学蛋白质设计研究所", "line": "B线", "openalex_id": "A5085448302", "institution_hint": "Washington"},
    # 观察名单
    {"name_zh": "杨为", "name_en": "Wei Yang", "institution": "深圳医学科学院", "line": "观察名单", "openalex_id": "", "institution_hint": "Shenzhen Medical Academy"},
]

CAS_DESIGN_ORIENTED_KEYWORDS = (
    "de novo",
    "protein design",
    "binder",
    "antibody design",
    "nanobody",
    "enzyme design",
    "nanomaterial",
    "protein assembly",
    "generative",
    "diffusion",
    "rfdiffusion",
    "proteinmpnn",
    "inverse folding",
    "sequence design",
    "miniprotein",
    "scaffold",
    "allosteric",
    "switch",
    "engineered protein",
    "design-build",
    "language model",
)

CAS_PURE_STRUCTURE_PREDICTION_TERMS = (
    "structure prediction",
    "fold prediction",
    "3d structure prediction",
    "homolog detection",
    "msa",
    "benchmarking structure",
)

# Mandatory relevance gates for 细胞组 (must match >=1 anchor AND >=1 cell/regulation context)
CELL_REQUIRED_ANCHORS = (
    "aptamer", "dna logic", "logic gate", "logic circuit", "strand displacement",
    "toehold", "dna origami", "dna nanotechnology", "dna tetrahedron",
    "dna framework", "dna scaffold", "dna nanomachine", "dna nanorobot",
    "dna walker", "dna-paint", "dnazyme", "dna tension", "dna-mediated",
    "dna-programmed", "dna-engineered", "dna-guided", "dna-anchored",
    "nucleic acid nano", "oligonucleotide", "bispecific aptamer",
    "multivalent aptamer", "aptamer-lytac", "synthetic gpcr", "synnotch",
)

CELL_REQUIRED_CONTEXT = (
    "cell", "membrane", "receptor", "signaling", "immune", "tumor",
    "cancer", "degradation", "endocytosis", "dimerization", "clustering",
    "mobility", "migration", "adhesion", "traction", "t cell", "nk cell",
    "macrophage",
)

# Negative penalty terms to push out unrelated clinical/agricultural/plant/noise entries
NEGATIVE_KEYWORDS = {
    "case report": -8.0,
    "clinical trial": -3.5,
    "retrospective study": -4.0,
    "meta-analysis": -3.5,
    "wheat": -5.0,
    "rice": -4.0,
    "maize": -5.0,
    "soybean": -5.0,
    "crop yield": -5.0,
    "cattle": -5.0,
    "piglet": -5.0,
    "questionnaire": -5.0,
    "nursing": -5.0,
    "plant immunity": -8.0,
    "phytopath": -8.0,
    "mycology": -8.0,
    "fusarium": -8.0,
    "consciousness": -10.0,
    "world war": -10.0,
}

# Journal tier matching (normalized lowercase without trailing parentheticals or subtitles)
TIER_S_JOURNALS = {
    # CNS & top sister journals
    "nature", "science", "cell",
    "nature biotechnology", "nature methods", "nature chemistry",
    "nature chemical biology", "nature biomedical engineering",
    "nature nanotechnology", "nature materials",
    "nature structural & molecular biology", "nature cell biology",
    "nature immunology", "nature medicine", "nature metabolism",
    "nature catalysis", "nature synthesis", "nature photonics",
    "nature physics", "nature communications",
    "science advances", "science translational medicine", "science immunology",
    "molecular cell", "cell chemical biology", "cell systems", "immunity",
    "chem", "matter", "joule",
    "proceedings of the national academy of sciences",
    "proceedings of the national academy of sciences of the united states of america",
    "pnas",
    # Flagship Chemistry: JACS & Angewandte Chemie
    "journal of the american chemical society", "j am chem soc", "jacs",
    "angewandte chemie", "angewandte chemie international edition",
}

TIER_S_SUBSTRINGS = (
    "angewandte chemie",
    "journal of the american chemical society",
)

TIER_A_JOURNALS = {
    # ACS flagship, polymer & chemical biology journals
    "acs nano", "acs central science", "analytical chemistry", "nano letters",
    "acs sensors", "acs synthetic biology", "acs catalysis", "jacs au",
    "macromolecules", "biomacromolecules", "acs macro letters",
    "acs applied materials & interfaces", "journal of medicinal chemistry",
    "bioconjugate chemistry", "accounts of chemical research",
    "chemical reviews", "journal of chemical theory and computation",
    # Polymer / materials / bioanalysis flagship journals
    "advanced materials", "advanced functional materials", "advanced science",
    "chemical science", "nucleic acids research",
    "biosensors and bioelectronics", "biosensors & bioelectronics",
    "small", "biomaterials", "progress in polymer science",
    "polymer chemistry", "macromolecular rapid communications",
    "chemical communications", "chemical society reviews",
    "coordination chemistry reviews",
    "sensors and actuators b", "sensors and actuators b: chemical",
    "theranostics", "journal of extracellular vesicles",
    "elife", "the embo journal", "embo journal", "embo reports",
    "journal of biological chemistry",
}

TIER_A_PREFIXES = (
    "nature ", "acs ", "embo ",
)

TIER_A_EXCLUDE = (
    "science of food", "food science", "animal science", "plant science",
    "soil science", "marine science", "dairy science",
    "cell biology international", "cell biochemistry and biophysics",
    "acs omega",
)

PREPRINT_HINTS = [
    "biorxiv", "chemrxiv", "medrxiv", "research square", "arxiv", "ssrn",
]
