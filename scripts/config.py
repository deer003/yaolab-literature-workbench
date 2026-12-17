"""Configuration for Yao Lab Literature Workbench.

Defines the 4 Yao Lab research subgroups (derived from the Yaolab ima knowledge base),
API query templates, weighted keyword scoring, Chinese sub-direction taggers,
noise-filtering penalties, and journal tier rules.
"""

from __future__ import annotations

# Shared 40 flagship peer-reviewed journals + 4 preprint servers for ALL 4 Yao Lab subgroups
PUBMED_CORE_JOURNAL_FILTER = (
    '("Nature"[Journal] OR "Nat Biotechnol"[Journal] OR "Nat Methods"[Journal] OR '
    '"Nat Chem Biol"[Journal] OR "Nat Chem"[Journal] OR "Nat Mater"[Journal] OR '
    '"Nat Nanotechnol"[Journal] OR "Nat Struct Mol Biol"[Journal] OR '
    '"Nat Photonics"[Journal] OR "Nat Synth"[Journal] OR '
    '"Nat Biomed Eng"[Journal] OR "Nat Commun"[Journal] OR "Nat Catal"[Journal] OR '
    '"Nat Food"[Journal] OR "Nat Cell Biol"[Journal] OR "Nat Metab"[Journal] OR '
    '"Nat Microbiol"[Journal] OR "Nat Water"[Journal] OR "Nat Sensors"[Journal] OR '
    '"Nature Sensors"[Journal] OR "Nat Sustain"[Journal] OR '
    '"Science"[Journal] OR "Sci Adv"[Journal] OR "Sci Transl Med"[Journal] OR "Sci Signal"[Journal] OR '
    '"Cell"[Journal] OR "Cell Chem Biol"[Journal] OR "Mol Cell"[Journal] OR '
    '"Cell Rep"[Journal] OR "Chem"[Journal] OR "Cell Syst"[Journal] OR '
    '"J Am Chem Soc"[Journal] OR "Angew Chem Int Ed Engl"[Journal] OR "Angew Chem Int Ed"[Journal] OR '
    '"Proc Natl Acad Sci U S A"[Journal] OR "ACS Nano"[Journal] OR "Nano Lett"[Journal] OR '
    '"ACS Cent Sci"[Journal] OR "Adv Mater"[Journal] OR "Adv Funct Mater"[Journal] OR '
    '"Anal Chem"[Journal] OR "Nucleic Acids Res"[Journal])'
)

PUBMED_RESEARCH_ONLY_FILTER = (
    'NOT ("Review"[Publication Type] OR "Editorial"[Publication Type] OR '
    '"Published Erratum"[Publication Type] OR "News"[Publication Type] OR '
    '"Comment"[Publication Type] OR "Retracted Publication"[Publication Type] OR '
    '"Case Reports"[Publication Type])'
)

YAOLAB_ALLOWED_JOURNALS = {
    # Nature series (20)
    "nature", "nature biotechnology", "nature methods", "nature chemical biology",
    "nature chemistry", "nature materials", "nature nanotechnology",
    "nature structural & molecular biology", "nature photonics", "nature synthesis",
    "nature biomedical engineering", "nature communications", "nature catalysis",
    "nature food", "nature cell biology", "nature metabolism", "nature microbiology",
    "nature water", "nature sensors", "nature sustainability",
    # Science series (4)
    "science", "science advances", "science translational medicine", "science signaling",
    # Cell series (6)
    "cell", "cell chemical biology", "molecular cell", "cell reports",
    "chem", "cell systems",
    # Chemistry & Multidisciplinary flagship (10)
    "journal of the american chemical society", "j am chem soc", "jacs",
    "angewandte chemie", "angewandte chemie international edition",
    "proceedings of the national academy of sciences",
    "proceedings of the national academy of sciences of the united states of america",
    "pnas",
    "acs nano", "nano letters", "acs central science",
    "advanced materials", "advanced functional materials",
    "analytical chemistry", "nucleic acids research",
}

YAOLAB_ALLOWED_PREPRINTS = (
    "biorxiv", "chemrxiv", "research square", "arxiv",
)

# Extended specialized RNA / Chemical Biology / Structural Biology journals for 探针组 RNA-focus papers
PROBE_RNA_EXTRA_JOURNALS = {
    "nature structural & molecular biology",
    "chemical science",
    "acs chemical biology",
    "jacs au",
    "acs sensors",
    "acs synthetic biology",
    "rna",
    "biosensors and bioelectronics",
    "biosensors & bioelectronics",
    "chemical communications",
    "structure",
}

PUBMED_PROBE_RNA_EXTRA_FILTER = (
    '("Nat Struct Mol Biol"[Journal] OR "Chem Sci"[Journal] OR "ACS Chem Biol"[Journal] OR '
    '"JACS Au"[Journal] OR "ACS Sens"[Journal] OR "ACS Synth Biol"[Journal] OR '
    '"RNA"[TA] OR "Biosens Bioelectron"[Journal] OR "Chem Commun (Camb)"[Journal] OR '
    '"Structure"[Journal])'
)
PUBMED_PROBE_RNA_JOURNAL_FILTER = f"({PUBMED_CORE_JOURNAL_FILTER} OR {PUBMED_PROBE_RNA_EXTRA_FILTER})"

# Backwards-compatible aliases
CAS_ALLOWED_JOURNALS = YAOLAB_ALLOWED_JOURNALS
CAS_ALLOWED_PREPRINTS = YAOLAB_ALLOWED_PREPRINTS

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
            f'(("aptamer"[Title/Abstract] OR "DNA logic"[Title/Abstract] OR "strand displacement"[Title/Abstract] OR "DNA circuit"[Title/Abstract] OR "DNA nanomachine"[Title/Abstract] OR "DNA nanorobot"[Title/Abstract] OR "DNAzyme"[Title/Abstract]) AND ("cell surface"[Title/Abstract] OR "receptor"[Title/Abstract] OR "cell signaling"[Title/Abstract] OR "cell regulation"[Title/Abstract] OR "cell function"[Title/Abstract] OR "membrane"[Title/Abstract] OR "T cell"[Title/Abstract] OR "immune cell"[Title/Abstract] OR "cancer cell"[Title/Abstract] OR "degradation"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("DNA nanotechnology"[Title/Abstract] OR "DNA origami"[Title/Abstract] OR "DNA tetrahedron"[Title/Abstract] OR "DNA framework"[Title/Abstract] OR "DNA scaffold"[Title/Abstract] OR "DNA-PAINT"[Title/Abstract] OR "DNA tension"[Title/Abstract]) AND ("cell"[Title/Abstract] OR "membrane"[Title/Abstract] OR "receptor"[Title/Abstract] OR "immune"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
        ],
        "openalex_queries": [
            "aptamer cell receptor",
            "DNA origami membrane",
        ],
        "epmc_preprint_query": 'SRC:PPR AND ("aptamer" OR "DNA origami" OR "DNA logic" OR "DNA tetrahedron" OR "DNA scaffold" OR "DNA-PAINT" OR "DNA tension") AND ("cell" OR "membrane" OR "receptor")',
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
            f'(("de novo protein"[Title/Abstract] OR "protein design"[Title/Abstract] OR "protein engineering"[Title/Abstract] OR "RFdiffusion"[Title/Abstract] OR "ProteinMPNN"[Title/Abstract] OR "protein binder"[Title/Abstract] OR "enzyme design"[Title/Abstract] OR "AlphaFold"[Title/Abstract] OR "ligand-binding protein"[Title/Abstract] OR "protein-ligand"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("lanmodulin"[Title/Abstract] OR "lanthanide"[Title/Abstract] OR "rare earth"[Title/Abstract] OR "uranyl"[Title/Abstract] OR "metalloprotein"[Title/Abstract] OR "protein crystal"[Title/Abstract] OR "protein assembly"[Title/Abstract] OR "protein self-assembly"[Title/Abstract] OR "protein hydrogel"[Title/Abstract]) AND ("protein"[Title/Abstract] OR "peptide"[Title/Abstract] OR "enzyme"[Title/Abstract] OR "binder"[Title/Abstract] OR "hydrogel"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
        ],
        "openalex_queries": [
            "de novo protein design",
            "lanmodulin lanthanide protein",
        ],
        "epmc_preprint_query": 'SRC:PPR AND ("de novo protein" OR "protein design" OR "RFdiffusion" OR "ProteinMPNN" OR "lanmodulin" OR "protein binder" OR "protein assembly")',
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
        "tagline": "荧光RNA · RNA成像 · RNA折纸与结构改造 · 活细胞/超分辨及发光探针",
        "positioning": (
            "以「荧光 RNA 发现与结构改造」「RNA 折纸（RNA Origami）与化学修饰纳米器件」「使用 RNA 进行活细胞/原位成像」为第一核心，"
            "联动化学生物学分子探针，打通从 SELEX 筛选、荧光 RNA-生色团复合物晶体/电镜结构解析、氢键与修饰核苷（m1Ψ / 2'-F）改造，"
            "到 iSpinach / Pepper / RhoBAST / GlycoRNA / dCas13 / 分子信标成像、邻近标记、RNA 相分离与近红外/超分辨/发光成像的完整链条。"
        ),
        "sub_directions": [
            "荧光 RNA 的发现与结构改造（Light-up RNA / FLAPs / 晶体与冷冻电镜结构 / 配体氢键与修饰核苷 m1Ψ 工程）",
            "RNA 折纸与化学修饰荧光 RNA 纳米器件（RNA Origami / 2'-F / iSpinach / Pepper / Broccoli / 血清稳定纳米开关）",
            "使用 RNA 进行活细胞与原位成像（荧光 RNA 成像 / mRNA & miRNA 成像 / GlycoRNA 成像 / dCas13 / 分子信标）",
            "荧光 RNA 传感应用、RNA 相分离与近红外/超分辨/生物化学发光探针",
        ],
        "core_tools": [
            "Fluorogenic RNA (FLAPs)", "RNA Origami / Nanodevice", "RNA Structure Engineering",
            "Pepper / RhoBAST / iSpinach / Clivia", "Live-cell RNA / GlycoRNA Imaging",
            "dCas13 / Molecular Beacon", "SMLM / STED 超分辨",
        ],
        "benchmark_labs": [
            "Samie Jaffrey", "Andres Jäschke", "Ebbe Sloth Andersen", "杨弋", "Ming Hammond",
            "Peter Unrau", "Robert Singer", "Michael Z. Lin", "Doron Shabat", "张凡", "李乐乐",
        ],
        "pubmed_queries": [
            f'(("fluorescent RNA"[Title/Abstract] OR "fluorogenic"[Title/Abstract] OR "RNA aptamer"[Title/Abstract] OR "RNA imaging"[Title/Abstract] OR "RNA condensate"[Title/Abstract] OR "phase separation"[Title/Abstract]) AND ("imaging"[Title/Abstract] OR "fluorescence"[Title/Abstract] OR "live cell"[Title/Abstract] OR "condensate"[Title/Abstract] OR "probe"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("bioluminescence"[Title/Abstract] OR "chemiluminescence"[Title/Abstract] OR "afterglow"[Title/Abstract] OR "fluorescent probe"[Title/Abstract] OR "near-infrared"[Title/Abstract] OR "super-resolution"[Title/Abstract]) AND ("imaging"[Title/Abstract] OR "probe"[Title/Abstract] OR "sensor"[Title/Abstract] OR "amyloid"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
        ],
        "rna_probe_pubmed_queries": [
            f'(("fluorescent RNA"[Title/Abstract] OR "fluorogenic RNA"[Title/Abstract] OR "light-up RNA"[Title/Abstract] OR "light-up aptamer"[Title/Abstract] OR "fluorogen-activating"[Title/Abstract] OR "fluorogenic aptamer"[Title/Abstract] OR "fluorophore-binding RNA"[Title/Abstract] OR "RNA-fluorophore"[Title/Abstract] OR "fluorescent RNA probe"[Title/Abstract] OR "RNA origami"[Title/Abstract] OR "RNA nanostructure*"[Title/Abstract] OR "RNA nanodevice*"[Title/Abstract] OR "fluorinated RNA"[Title/Abstract] OR "2\'-fluoropyrimidine"[Title/Abstract] OR "L-RNA sensor"[Title/Abstract] OR "RNA mimic"[Title/Abstract] OR "RhoBAST"[Title/Abstract] OR "biRhoBAST"[Title/Abstract] OR "DFHBI"[Title/Abstract] OR "DFHO"[Title/Abstract] OR "TO1-biotin"[Title/Abstract] OR "o-Coral"[Title/Abstract] OR "tDeg"[Title/Abstract] OR "Clivia"[Title/Abstract] OR "SiRA"[Title/Abstract] OR "iSpinach"[Title/Abstract] OR "Pepper"[Title/Abstract] OR "Broccoli"[Title/Abstract] OR "Spinach"[Title/Abstract] OR "Mango"[Title/Abstract] OR "Squash"[Title/Abstract] OR "Beetroot"[Title/Abstract] OR "Okra"[Title/Abstract] OR "FLAP"[Title/Abstract] OR "RNA aptamer"[Title/Abstract] OR "riboswitch"[Title/Abstract]) AND ("RNA"[Title/Abstract] AND ("fluorescen*"[Title/Abstract] OR "fluorogen*"[Title/Abstract] OR "fluorophore*"[Title/Abstract] OR "crystal structure"[Title/Abstract] OR "cryo-EM"[Title/Abstract] OR "cryogenic electron microscopy"[Title/Abstract] OR "structure-guided"[Title/Abstract] OR "structural basis"[Title/Abstract] OR "G-quadruplex"[Title/Abstract] OR "hydrogen-bonding"[Title/Abstract] OR "directed evolution"[Title/Abstract] OR "rational design"[Title/Abstract] OR "SELEX"[Title/Abstract] OR "nucleoside"[Title/Abstract] OR "aptamer"[Title/Abstract] OR "biosensor"[Title/Abstract] OR "imaging"[Title/Abstract] OR "proximity labeling"[Title/Abstract] OR "light-up"[Title/Abstract] OR "nanodevice*"[Title/Abstract]))) AND {PUBMED_PROBE_RNA_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("RNA imaging"[Title/Abstract] OR "mRNA imaging"[Title/Abstract] OR "miRNA imaging"[Title/Abstract] OR "live-cell RNA"[Title/Abstract] OR "live cell RNA"[Title/Abstract] OR "single-molecule RNA"[Title/Abstract] OR "RNA visualization"[Title/Abstract] OR "RNA tracking"[Title/Abstract] OR "mRNA tracking"[Title/Abstract] OR "glycoRNA"[Title/Abstract] OR "RNA labeling"[Title/Abstract] OR "RNA tag"[Title/Abstract] OR "dCas13"[Title/Abstract] OR "MS2"[Title/Abstract] OR "PP7"[Title/Abstract] OR "RNA-based imaging"[Title/Abstract] OR "molecular beacon"[Title/Abstract]) AND ("RNA"[Title/Abstract] OR "mRNA"[Title/Abstract] OR "miRNA"[Title/Abstract] OR "glycoRNA"[Title/Abstract] OR "transcript"[Title/Abstract]) AND ("imaging"[Title/Abstract] OR "fluorescence"[Title/Abstract] OR "fluorescent"[Title/Abstract] OR "FRET"[Title/Abstract] OR "microscopy"[Title/Abstract] OR "visualiz*"[Title/Abstract] OR "super-resolution"[Title/Abstract] OR "live-cell"[Title/Abstract] OR "live cell"[Title/Abstract])) AND {PUBMED_PROBE_RNA_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("functional RNA design"[Title/Abstract] OR "RNA origami"[Title/Abstract] OR "RNA nanotechnology"[Title/Abstract] OR "fluorogenic RNA"[Title/Abstract] OR "fluorescent RNA"[Title/Abstract] OR "light-up aptamer"[Title/Abstract] OR "RNA aptamer"[Title/Abstract]) AND ("structure-guided"[Title/Abstract] OR "crystal structure"[Title/Abstract] OR "cryo-EM"[Title/Abstract] OR "cryogenic electron microscopy"[Title/Abstract] OR "structural basis"[Title/Abstract] OR "directed evolution"[Title/Abstract] OR "rational design"[Title/Abstract] OR "de novo"[Title/Abstract] OR "programmable"[Title/Abstract] OR "fluorinated"[Title/Abstract] OR "serum-stable"[Title/Abstract]) AND ("fluorescen*"[Title/Abstract] OR "fluorogen*"[Title/Abstract] OR "aptamer"[Title/Abstract] OR "riboswitch"[Title/Abstract] OR "biosensor"[Title/Abstract] OR "nanodevice*"[Title/Abstract])) AND {PUBMED_PROBE_RNA_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
        ],
        "rna_probe_epmc_query": (
            'SRC:PPR AND ("fluorescent RNA" OR "fluorogenic RNA" OR "light-up RNA" OR "light-up aptamer" OR '
            '"fluorogenic aptamer" OR "fluorogen-activating" OR "fluorophore-binding RNA" OR "RNA-based biosensor" OR '
            '"RNA biosensor" OR "RNA-based probe" OR "fluorescent RNA probe" OR "RNA origami" OR "RNA nanodevice" OR '
            '"fluorinated RNA" OR "L-RNA sensor" OR "glycoRNA" OR '
            '"RhoBAST" OR "biRhoBAST" OR "iSpinach" OR "DFHBI" OR "DFHO" OR "TO1-biotin" OR "o-Coral" OR '
            '"split Broccoli" OR "split Spinach" OR "split Pepper" OR "functional RNA design" OR '
            '"RNA imaging" OR "mRNA imaging" OR "miRNA imaging" OR "live-cell RNA" OR '
            '"single-molecule RNA" OR "RNA visualization" OR "RNA tracking" OR ("dCas13" AND "imaging") OR '
            '("molecular beacon" AND "imaging") OR '
            '("RNA" AND ("RNA aptamer" OR "riboswitch" OR "Broccoli" OR "Spinach" OR "Mango" OR '
            '"Pepper" OR "Clivia" OR "Squash" OR "Beetroot" OR "Okra" OR "SiRA") AND '
            '("fluorogenic" OR "fluorophore" OR "fluorogen" OR "light-up" OR "biosensor" OR '
            '"proximity labeling" OR "live-cell RNA" OR "RNA imaging" OR "crystal structure" OR "cryo-EM")))'
        ),
        "openalex_queries": [
            "live-cell RNA imaging",
            "fluorogenic RNA aptamer",
            "RNA origami fluorogenic aptamer",
            "bioluminescence afterglow probe",
        ],
        "epmc_preprint_query": 'SRC:PPR AND ("fluorescent RNA" OR "RNA imaging" OR "mRNA imaging" OR "fluorogenic" OR "RNA aptamer" OR "RNA condensate" OR "bioluminescence" OR "chemiluminescence" OR "afterglow" OR "near-infrared" OR "fluorescent probe")',
        "keywords": {
            "live-cell rna imaging": 7.5,
            "rna imaging": 7.0,
            "mrna imaging": 6.5,
            "single-molecule rna": 6.5,
            "rna-based imaging": 6.5,
            "rna visualization": 6.0,
            "rna tracking": 6.0,
            "mrna tracking": 6.0,
            "dcas13": 5.5,
            "molecular beacon": 5.5,
            "rna tag": 5.5,
            "rna labeling": 5.5,
            "fluorescent rna": 6.0,
            "fluorogenic rna": 6.5,
            "rna origami": 7.5,
            "ispinach": 6.5,
            "rna nanostructure": 6.0,
            "rna nanodevice": 6.0,
            "rna nanotechnology": 5.5,
            "fluorinated rna": 5.5,
            "2'-fluoropyrimidine": 5.0,
            "co-transcriptional": 3.5,
            "fluorescence switching": 4.5,
            "light-up rna": 6.5,
            "light-up aptamer": 6.5,
            "fluorogenic aptamer": 6.5,
            "fluorogen-activating": 6.5,
            "fluorescent rna probe": 6.5,
            "rna-based biosensor": 6.0,
            "rna-based sensor": 5.5,
            "rna biosensor": 6.0,
            "rna-based probe": 6.0,
            "rna probe": 5.0,
            "l-rna sensor": 6.0,
            "rna aptamer": 5.0,
            "rna mimic": 5.0,
            "rhobast": 6.5,
            "rhobast-id": 7.0,
            "pepper-binding": 6.5,
            "dfhbi": 6.0,
            "dfho": 5.5,
            "to1-biotin": 6.0,
            "o-coral": 6.0,
            "clivia": 5.5,
            "sira": 5.0,
            "fluorogen": 4.5,
            "riboswitch": 4.5,
            "n1-methylpseudouridine": 3.0,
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
            "glycorna": 6.5,
            "mirna imaging": 6.5,
            "functional rna": 5.5,
            "cascade-activatable": 5.5,
            "split aptamer": 6.0,
            "structural basis": 4.0,
            "crystal structure": 3.5,
            "selex": 3.0,
            "rhodamine": 3.5,
        },
        "subtopic_rules": [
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
        "tagline": "改进Cas功能用于检测 · 蛋白质设计/定向进化 · 生物传感与生物分析（剔除CRISPR基因筛选）",
        "positioning": (
            "严格对标 Cas 组三大聚焦方向——「改进 Cas 功能用于检测（Cas12a/Cas13a/crRNA/PAM/变构改造）」「蛋白质设计/定向进化」「生物传感与生物分析」，"
            "自动过滤纯 CRISPR 基因筛选（CRISPR screen / CRISPRi / 敲除建株）无关文献；"
            "仅纳入 Nature / Science / Cell 系列等 36 核心顶刊及 4 大预印本原创研究，叠加 31 位蛋白质设计核心学者一作/通讯追踪。"
        ),
        "sub_directions": [
            "改进 Cas 功能用于检测（Cas12a/Cas13a 改造、crRNA/分体式 crRNA 工程、PAM-free、反式/顺式切割调控与非 FRET 报告体系）",
            "蛋白质设计 / 定向进化（De novo 设计、酶与 Cas 蛋白定向进化、31 学者追踪）",
            "生物传感 / 生物传感器（CRISPR-Cas 传感、无细胞传感、光电/电化学/荧光传感、POCT）",
            "生物分析 / 生物检测（超敏核酸与标志物检测、一锅法/免扩增/等温扩增、液态活检）",
        ],
        "core_tools": [
            "Cas功能改造与检测工程", "Cas12a / Cas13a / crRNA 工程",
            "PAM-free & Trans-cleavage", "蛋白质设计 / 定向进化",
            "CRISPR & Cell-Free Biosensor", "31学者定向追踪",
        ],
        "benchmark_labs": [
            "Jennifer Doudna", "Feng Zhang", "Julius Lucks", "Yingfu Li", "Feng Li",
            "David Baker", "卢培龙", "曹龙兴", "吴边", "Brian Kuhlman", "Bruno Correia",
        ],
        "pubmed_queries": [
            f'(("protein design"[Title/Abstract] OR "directed evolution"[Title/Abstract] OR "de novo protein"[Title/Abstract] OR "enzyme engineering"[Title/Abstract] OR "PAM variant"[Title/Abstract] OR "Cas12a engineering"[Title/Abstract] OR "Cas13 engineering"[Title/Abstract] OR "engineered Cas"[Title/Abstract] OR "crRNA engineering"[Title/Abstract] OR "PAM-free"[Title/Abstract] OR "PAM-independent"[Title/Abstract] OR "trans-cleavage"[Title/Abstract] OR "collateral cleavage"[Title/Abstract] OR "split crRNA"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'((("CRISPR"[Title/Abstract] OR "Cas12a"[Title/Abstract] OR "Cas13a"[Title/Abstract] OR "Cas12"[Title/Abstract] OR "Cas13"[Title/Abstract] OR "Cas14"[Title/Abstract]) AND ("biosensor"[Title/Abstract] OR "biosensing"[Title/Abstract] OR "detection"[Title/Abstract] OR "diagnostic*"[Title/Abstract] OR "sensing"[Title/Abstract] OR "sensor"[Title/Abstract] OR "trans-cleavage"[Title/Abstract] OR "collateral cleavage"[Title/Abstract] OR "cis-cleavage"[Title/Abstract] OR "PAM-free"[Title/Abstract] OR "one-pot"[Title/Abstract] OR "amplification-free"[Title/Abstract] OR "crRNA"[Title/Abstract] OR "engineered Cas"[Title/Abstract] OR "reporter"[Title/Abstract] OR "point-of-care"[Title/Abstract])) OR ("biosensor"[Title/Abstract] OR "biosensing"[Title/Abstract] OR "cell-free biosensor"[Title/Abstract] OR "aptasensor"[Title/Abstract] OR "point-of-care"[Title/Abstract])) NOT ("CRISPR screen"[Title/Abstract] OR "CRISPR screens"[Title/Abstract] OR "CRISPR screening"[Title/Abstract] OR "CRISPRi"[Title/Abstract] OR "Perturb-seq"[Title/Abstract] OR "knockout screen"[Title/Abstract] OR "genome-wide CRISPR"[Title/Abstract] OR "genetic screen"[Title/Abstract]) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
            f'(("bioanalysis"[Title/Abstract] OR "bioanalytical"[Title/Abstract] OR "biodetection"[Title/Abstract] OR "molecular diagnostics"[Title/Abstract] OR "nucleic acid detection"[Title/Abstract] OR "single-molecule detection"[Title/Abstract] OR "liquid biopsy"[Title/Abstract] OR "biomarker detection"[Title/Abstract])) AND {PUBMED_CORE_JOURNAL_FILTER} {PUBMED_RESEARCH_ONLY_FILTER}',
        ],
        "openalex_queries": [
            "directed evolution protein",
            "CRISPR Cas12a Cas13a biosensor detection",
            "engineered Cas12a Cas13 detection",
        ],
        "epmc_preprint_query": 'SRC:PPR AND ((("CRISPR" OR "Cas12a" OR "Cas13a" OR "Cas13" OR "Cas12") AND ("biosensor" OR "detection" OR "diagnostics" OR "trans-cleavage" OR "collateral cleavage" OR "PAM-free" OR "engineered Cas" OR "crRNA" OR "one-pot" OR "amplification-free")) OR "biosensor" OR "directed evolution" OR "cell-free biosensor" OR "molecular diagnostics") NOT ("CRISPR screen" OR "CRISPR screens" OR "CRISPR screening" OR "CRISPRi" OR "Perturb-seq" OR "knockout screen" OR "genome-wide CRISPR" OR "genetic screen")',
        "keywords": {
            "trans-cleavage": 6.5,
            "pam-free": 6.5,
            "pam-independent": 6.5,
            "split crrna": 6.5,
            "crrna engineering": 6.5,
            "engineered cas": 6.5,
            "cas engineering": 6.5,
            "collateral cleavage": 6.0,
            "cas12a": 6.0,
            "cas13a": 6.0,
            "suboptimal pam": 6.0,
            "allosteric cas": 6.0,
            "cis-cleavage": 5.5,
            "cas14": 5.5,
            "amplification-free": 5.5,
            "detectr": 5.5,
            "sherlock": 5.5,
            "directed evolution": 5.5,
            "cas12": 5.0,
            "cas13": 5.0,
            "one-pot": 5.0,
            "protein design": 4.5,
            "de novo protein": 4.5,
            "enzyme engineering": 4.5,
            "biosensor": 4.5,
            "biosensing": 4.5,
            "aptasensor": 4.5,
            "bioanalysis": 4.5,
            "biodetection": 4.5,
            "nucleic acid detection": 4.5,
            "non-fret": 4.5,
            "cas6": 4.0,
            "bioanalytical": 4.0,
            "molecular diagnostics": 4.0,
            "biomarker detection": 4.0,
            "cell-free": 4.0,
            "crrna": 4.0,
            "single-molecule": 3.5,
            "liquid biopsy": 3.5,
            "point-of-care": 3.5,
            "rpa": 3.5,
            "isothermal amplification": 3.5,
            "riboswitch": 3.5,
            "pam": 3.5,
            "lamp": 3.0,
            "lateral flow": 3.0,
            "photoelectrochemical": 3.0,
            "diagnostics": 2.5,
            "microfluidic": 2.5,
            "electrochemical": 2.5,
            "microrna": 2.5,
            "allosteric": 2.5,
            "crispr": 1.0,
        },
        "subtopic_rules": [
            ("Cas功能改造/检测工程", ["trans-cleavage", "collateral cleavage", "cis-cleavage", "pam-free", "pam-independent", "suboptimal pam", "split crrna", "crrna engineering", "engineered cas", "cas engineering", "allosteric cas", "non-fret", "cas12a", "cas13a", "cas14", "crrna"]),
            ("生物传感/生物传感器", ["biosensor", "biosensing", "aptasensor", "cell-free", "electrochemical", "photoelectrochemical", "point-of-care"]),
            ("生物分析/生物检测", ["bioanalysis", "bioanalytical", "biodetection", "molecular diagnostics", "nucleic acid detection", "single-molecule", "liquid biopsy", "biomarker detection", "microfluidic", "rpa", "lamp", "amplification-free", "one-pot"]),
            ("蛋白质设计/定向进化", ["directed evolution", "protein design", "de novo protein", "enzyme engineering", "pam", "allosteric", "generative", "rfdiffusion", "proteinmpnn", "language model"]),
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
    "lithium-oxygen": -10.0,
    "proton conductor": -10.0,
    "carbonatite": -10.0,
    "magmatism": -10.0,
}

PROTEIN_REQUIRED_ANCHORS = (
    "protein", "peptide", "enzyme", "lanmodulin", "binder", "antibody",
    "nanobody", "rfdiffusion", "rosettafold", "proteinmpnn", "alphafold",
    "luciferase", "de novo", "metalloprotein", "uranyl", "crystal",
)

# RNA-as-probe specialization rules for 探针组
RNA_PROBE_STRONG_PHRASES = (
    "fluorescent rna",
    "fluorogenic rna",
    "light-up rna",
    "light-up aptamer",
    "fluorogenic aptamer",
    "fluorogen-activating",
    "fluorescent rna probe",
    "rna-based fluorescent",
    "rna-based biosensor",
    "rna-based sensor",
    "rna biosensor",
    "rna-based probe",
    "l-rna sensor",
    "rhobast",
    "pepper-binding",
    "dfhbi",
    "dfho",
    "to1-biotin",
    "o-coral",
    "rna mimic of gfp",
    "rna mimic",
    "rna imaging",
    "mrna imaging",
    "live-cell rna",
    "live cell rna",
    "single-molecule rna",
    "rna visualization",
    "rna tracking",
    "mrna tracking",
    "rna-based imaging",
    "rna labeling",
    "rna tag",
    "glycorna",
    "mirna imaging",
    "fluorophore-binding rna",
    "rna-fluorophore",
    "birhobast",
    "split broccoli",
    "split spinach",
    "split pepper",
    "split mango",
    "functional rna design",
    "programmable functional rna",
    "cascade-activatable fluorescent rna",
    "aptamer-fluorogen",
    "rna origami",
    "ispinach",
    "rna nanodevice",
    "rna nanostructure",
    "fluorinated rna",
    "2'-fluoropyrimidine",
)

RNA_PROBE_FAMILY_TERMS = (
    "pepper", "broccoli", "spinach", "mango", "squash", "clivia",
    "beetroot", "okra", "sira", "flap", "chili", "dir2s",
    "corn", "lettuce", "riboswitch", "rna aptamer", "rna probe",
)

RNA_PROBE_CONTEXT_TERMS = (
    "fluorescen", "fluorogen", "fluorophore", "light-up", "biosensor",
    "sensor", "probe", "imaging", "selex", "proximity labeling",
    "live-cell", "live cell", "split", "allosteric",
    "n1-methylpseudouridine", "nucleoside", "hydrogen-bonding",
    "quantum yield", "photostability",
)

RNA_PROBE_EXCLUDE_TERMS = (
    "cultivar", "drought", "photosynth", "chlorophyll",
    "nonphotochemical quenching", "rig-i", "mda5", "tlr3",
    "pyroptosis", "coronavirus replication", "innate immune",
    "interferon", "soil", "crop", "fruit", "vegetable", "radiotherapy",
    "multi-omic atlas", "cell atlas", "transcriptomic atlas",
    "ribosomal rna", "ribosome function", "basal ganglia",
)

RNA_PROBE_DISCOVERY_ENG_TRIGGERS = (
    "discover", "novel", "new ", "selex", "in vitro selection",
    "structure-guided", "crystal structure", "cryo-em", "structural basis",
    "engineer", "adaptation", "modif", "mutagenesis", "directed evolution",
    "design", "fluorophore", "fluorogen", "hydrogen-bonding",
    "n1-methylpseudouridine", "nucleoside", "brightness",
    "photostability", "quantum yield", "rational", "optimize",
    "virtual scientist", "de novo", "g-quadruplex", "scaffold", "split",
    "dimeric", "tandem", "allosteric", "l-rna", "functional rna",
    "programmable", "interface engineering",
    "rna origami", "fluorinated", "2'-fluoropyrimidine",
    "co-transcriptional", "cotranscriptional", "serum-stable",
    "nuclease resistance", "nanostructure", "nanodevice",
)

RNA_PROBE_APPLICATION_TRIGGERS = (
    "proximity labeling", "rhobast-id", "imaging", "live-cell", "live cell",
    "single-molecule", "super-resolution", "biosensor", "sensor",
    "detection", "sensing", "probe", "multiplexed", "tracking",
    "intracellular", "endogenous", "cell-free", "in vivo",
    "metabolite", "diagnostics", "cascade-activatable",
)

RNA_IMAGING_TRIGGERS = (
    "rna imaging", "mrna imaging", "live-cell rna", "live cell rna",
    "single-molecule rna", "rna visualization", "rna tracking",
    "mrna tracking", "rna-based imaging",
    "dcas13", "molecular beacon", "rna labeling", "rna tag",
    "live-cell", "live cell", "imaging", "super-resolution",
    "microscopy", "tracking", "visualization",
)

# Cas 组 detection/engineering gate (exclude CRISPR genetic/knockout screens)
CAS_CRISPR_SCREEN_EXCLUDE_TERMS = (
    "crispr screen", "crispr screens", "crispr screening",
    "crispr knockout screen", "knockout screen", "genome-wide crispr",
    "genetic screen", "crispri", "crispra", "perturb-seq",
    "pooled crispr", "arrayed crispr screen", "synthetic lethal",
    "crispr-cas9 edits", "single-cell crispr", "sgrna efficacy",
    "crispr-generated deficient", "allele-selective excision",
)

CAS_DETECTION_OR_ENG_ANCHORS = (
    "biosensor", "biosensing", "detection", "diagnostic", "sensing",
    "sensor", "trans-cleavage", "collateral cleavage", "cis-cleavage",
    "pam-free", "pam-independent", "crrna engineering", "split crrna",
    "engineered cas", "cas engineering", "directed evolution",
    "protein design", "de novo protein", "enzyme engineering",
    "amplification-free", "one-pot", "aptasensor", "point-of-care",
    "assay", "lateral flow", "microfluidic", "electrochemical",
    "photoelectrochemical", "detectr", "sherlock", "non-fret",
)

CAS_KNOCKOUT_ONLY_TERMS = (
    "knockout", "deficient line", "allele-selective excision",
    "crispr-cas9 edits", "crispr/cas9-generated", "sgrna efficacy",
    "crispri", "crispra", "loss-of-function", "gene editing screen",
    "screen",
)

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
    "nature food", "nature microbiology", "nature water",
    "nature sensors", "nature sustainability",
    "science advances", "science translational medicine", "science immunology",
    "science signaling",
    "molecular cell", "cell chemical biology", "cell systems", "cell reports",
    "immunity", "chem", "matter", "joule",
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
    "acs sensors", "acs synthetic biology", "acs chemical biology", "acs catalysis", "jacs au",
    "macromolecules", "biomacromolecules", "acs macro letters",
    "acs applied materials & interfaces", "journal of medicinal chemistry",
    "bioconjugate chemistry", "accounts of chemical research",
    "chemical reviews", "journal of chemical theory and computation",
    # Polymer / materials / bioanalysis flagship journals
    "advanced materials", "advanced functional materials", "advanced science",
    "chemical science", "nucleic acids research", "rna", "structure",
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
