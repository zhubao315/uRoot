# -*- coding: utf-8 -*-
"""Generate data/ancestry/surnames/*.yml and data/ancestry/claims/*.yml (Prompt 03, 1.0).

Single source of truth for the first 20 surnames. Every claim is a documented
"说法" (statement) with an honest evidence_level and the mandatory caveat 同姓≠同宗.
No living persons, no invented lineages, no fabricated archive call numbers.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = "public_derived_reference"
VER = "desk_checked"
BOUNDARIES = [
    "同姓≠同宗：同一姓氏的人不必然出自同一祖先或同一宗族。",
    "同宗说法≠已证血缘：族谱、堂号、郡望与口传源流是说法，不是血缘证明。",
    "史实确凿≠世系已证：朝代与人物史实可以确凿，但没有原始谱页时不构成世系证据。",
]
CRM = "reference/chinese-naming-and-romanization.md"
GLOS = "reference/dialect-romanization-glossary.md"
ROM = "data/names/dialect-romanizations.yml"
CG02 = "data/catalog/topics/chinese-genealogy/CG02.md"
UROOT = "UROOT-DERIVED-RESEARCH"

SOURCE_SETS = {
    "base": [ROM, CRM, CG02],
    "glos": [ROM, GLOS, CRM, CG02],
}

# Each entry: han, traditional, pinyin, regions, romanizations(examples only), population_note,
# claims: [(claim_type, statement, era, place, evidence_level, sources)]
SURNAMES = [
    {
        "han": "陈", "slug": "CHEN", "traditional": "陳", "pinyin": "Chen",
        "regions": ["华南", "东南沿海", "东南亚", "海外华人社群"],
        "rom": ["Chen", "Chan", "Tan", "Chin", "Ting", "Tran"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模；以官方户籍与姓氏统计为准。",
        "claims": [
            ("origin", "传统姓氏书记载「陈」出自妫姓，以国名为氏：据传周初封舜后裔于陈（大致在今河南淮阳一带），后以「陈」为氏。此为姓氏书与地方志传统记载的源流说法。", "先秦（西周）", "河南淮阳一带", "moderate_signal", "base"),
            ("migration", "「陈」姓在历史上多次向南迁徙，闽南、粤东与东南亚华人社群中有大量陈氏分布；具体支派源流需以族谱与地方志原文核对。", "汉唐至近现代", "闽南、粤东、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "闽粤台谱牒传统中常见「颍川陈氏」等郡望标识；郡望是文化标签与谱牒叙事线索，不构成血缘证明。", "汉唐以降", "颍川（今河南境内）", "speculative", "base"),
        ],
    },
    {
        "han": "林", "slug": "LIN", "traditional": "林", "pinyin": "Lin",
        "regions": ["东南沿海", "福建", "台湾", "东南亚"],
        "rom": ["Lin", "Lam", "Lim", "Ling"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「林」氏有多支来源：一说出自子姓，据传商末忠臣比干之后，以「林」为氏；另有以邑、以字等说法并存。此属传统源流学说，具体以哪种为祖先需另考。", "商周之际", "中原（今河南一带）", "moderate_signal", "base"),
            ("migration", "「林」姓在福建、台湾与东南亚分布广泛，多与历代南迁及渡海移民相关；各支派源流不能仅凭姓氏推定。", "唐宋至近现代", "福建、台湾、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "福建、广东谱牒中常见「西河林氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "西河（今山西境内）", "speculative", "base"),
        ],
    },
    {
        "han": "黄", "slug": "HUANG", "traditional": "黃", "pinyin": "Huang",
        "regions": ["华南", "东南沿海", "东南亚"],
        "rom": ["Huang", "Wong", "Ng", "Ooi", "Uy"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「黄」氏主要说法为出自嬴姓，以国名为氏：据传伯益之后受封于黄（大致在今河南潢川一带），后以「黄」为氏。此为传统姓氏书源流说法。", "先秦（西周）", "河南潢川一带", "moderate_signal", "base"),
            ("migration", "「黄」姓在华南与东南亚分布广泛，与历代南迁及海外移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华南、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "广东、福建谱牒中常见「江夏黄氏」等郡望标识，属文化标签与谱牒叙事线索，不构成血缘证明。", "汉唐以降", "江夏（今湖北境内）", "speculative", "base"),
        ],
    },
    {
        "han": "王", "slug": "WANG", "traditional": "王", "pinyin": "Wang",
        "regions": ["华北", "华东", "全国", "海外华人社群"],
        "rom": ["Wang", "Wong", "Ong", "Heng"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "「王」氏来源多元：传统姓氏书载有出自姬姓、以王族身份为氏者（如周灵王太子晋之后），也有出自子姓、妫姓等说法；多源并存，不能以单一祖先概括。", "先秦（周代）", "中原", "moderate_signal", "base"),
            ("migration", "「王」姓分布遍及全国与海外华人社群，迁徙脉络多元；具体支派源流需以族谱与地方志原文核对。", "历代", "全国及海外", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「太原王氏」「琅琊王氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "太原、琅琊（今山西、山东境内）", "speculative", "base"),
        ],
    },
    {
        "han": "李", "slug": "LI", "traditional": "李", "pinyin": "Li",
        "regions": ["全国", "北方", "华南", "海外华人社群"],
        "rom": ["Li", "Lee", "Lei", "Ly"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「李」氏出自嬴姓：据传皋陶之后为理官，以官为氏作「理」，后改作「李」；亦有以树名、以国名为氏等异说并存。属传统源流学说。", "先秦", "中原", "moderate_signal", "base"),
            ("migration", "「李」姓自唐代以后分布极广，并与多次南迁及海外移民相关；具体支派源流需以族谱原文核对。", "汉唐至近现代", "全国及海外", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「陇西李氏」等郡望标识，属文化标签与谱牒叙事线索，不构成血缘证明。", "汉唐以降", "陇西（今甘肃境内）", "speculative", "base"),
        ],
    },
    {
        "han": "张", "slug": "ZHANG", "traditional": "張", "pinyin": "Zhang",
        "regions": ["华北", "全国", "海外华人社群"],
        "rom": ["Zhang", "Cheung", "Teo", "Chong"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「张」氏出自姬姓：据传黄帝之孙挥发明弓矢，被任为弓正（弓长），后以「张」为氏。此为传统姓氏书源流说法。", "上古传说时代", "中原", "moderate_signal", "base"),
            ("migration", "「张」姓分布遍及全国与海外，迁徙脉络多元；具体支派源流需以族谱与地方志原文核对。", "历代", "全国及海外", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「清河张氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "清河（今河北境内）", "speculative", "base"),
        ],
    },
    {
        "han": "刘", "slug": "LIU", "traditional": "劉", "pinyin": "Liu",
        "regions": ["华北", "华东", "华南", "海外华人社群"],
        "rom": ["Liu", "Lau", "Liew", "Luu"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「刘」氏出自祁姓：据传帝尧之后受封于刘（今河北唐县一带），后以「刘」为氏；另有出自姬姓等说法。属传统源流学说。", "先秦", "河北唐县一带", "moderate_signal", "base"),
            ("migration", "「刘」姓在汉以后分布很广，与历代南迁及海外移民相关；具体支派源流需以族谱原文核对。", "汉唐至近现代", "全国及海外", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「彭城刘氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "彭城（今江苏境内）", "speculative", "base"),
        ],
    },
    {
        "han": "吴", "slug": "WU", "traditional": "吳", "pinyin": "Wu",
        "regions": ["江南", "东南沿海", "东南亚"],
        "rom": ["Wu", "Ng", "Goh", "Go"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「吴」氏主要由以国名为氏而来：据传周太王之子太伯、仲雍奔吴，建立吴国（今江苏苏州一带），后以「吴」为氏；亦有出自虞舜之后等说法。属传统源流学说。", "先秦（西周）", "江苏苏州一带", "moderate_signal", "base"),
            ("migration", "「吴」姓在江南、福建与东南亚分布较广，与历代南迁及渡海移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "江南、东南沿海、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「延陵吴氏」等郡望标识，属文化标签与谱牒叙事线索，不构成血缘证明。", "汉唐以降", "延陵（今江苏常州一带）", "speculative", "base"),
        ],
    },
    {
        "han": "杨", "slug": "YANG", "traditional": "楊", "pinyin": "Yang",
        "regions": ["华北", "西南", "华南"],
        "rom": ["Yang", "Yeung", "Yeo", "Yong"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「杨」氏出自姬姓：据传周宣王之子尚父封于杨（今山西洪洞一带），后以「杨」为氏；亦有以邑为氏等说法。属传统源流学说。", "先秦（西周）", "山西洪洞一带", "moderate_signal", "base"),
            ("migration", "「杨」姓在西南与华南分布较广，与历代移民相关；具体支派源流需以族谱原文核对。", "汉唐至近现代", "华北、西南、华南", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「弘农杨氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "弘农（今河南灵宝一带）", "speculative", "base"),
        ],
    },
    {
        "han": "许", "slug": "XU3", "traditional": "許", "pinyin": "Xu",
        "regions": ["东南沿海", "华南", "台湾"],
        "rom": ["Xu", "Hui", "Koh", "Hsu"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「许」氏出自姜姓：据传许由之后、或炎帝之后受封于许（今河南许昌一带），后以「许」为氏。属传统源流学说。", "先秦", "河南许昌一带", "moderate_signal", "base"),
            ("migration", "「许」姓在闽粤台与海外华人社群中有分布，与历代南迁及移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "东南沿海、台湾、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「高阳许氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "高阳（今河北境内）", "speculative", "base"),
        ],
    },
    {
        "han": "蔡", "slug": "CAI", "traditional": "蔡", "pinyin": "Cai",
        "regions": ["东南沿海", "台湾", "东南亚"],
        "rom": ["Cai", "Choi", "Chua", "Tso"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「蔡」氏出自姬姓：据传周武王之弟叔度封于蔡（今河南上蔡一带），后以「蔡」为氏。属传统源流学说。", "先秦（西周）", "河南上蔡一带", "moderate_signal", "base"),
            ("migration", "「蔡」姓在福建、台湾与东南亚分布较广，与历代南迁及渡海移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "东南沿海、台湾、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「济阳蔡氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "济阳（今山东、河南一带）", "speculative", "base"),
        ],
    },
    {
        "han": "郑", "slug": "ZHENG", "traditional": "鄭", "pinyin": "Zheng",
        "regions": ["东南沿海", "台湾", "东南亚"],
        "rom": ["Zheng", "Cheng", "Teh"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「郑」氏出自姬姓：据传周宣王封其弟于郑（今陕西华县一带），后以「郑」为氏。属传统源流学说。", "先秦（西周）", "陕西华县一带", "moderate_signal", "base"),
            ("migration", "「郑」姓在闽粤台与东南亚分布较广，与历代南迁及渡海移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "东南沿海、台湾、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「荥阳郑氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "荥阳（今河南境内）", "speculative", "base"),
        ],
    },
    {
        "han": "谢", "slug": "XIE", "traditional": "謝", "pinyin": "Xie",
        "regions": ["东南沿海", "华南", "东南亚"],
        "rom": ["Xie", "Tse", "Chia", "Sia"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「谢」氏出自姜姓：据传炎帝之后、申伯受封于谢（今河南南阳一带），后以「谢」为氏。属传统源流学说。", "先秦（西周）", "河南南阳一带", "moderate_signal", "base"),
            ("migration", "「谢」姓在福建、广东与东南亚有分布，与历代南迁及移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "东南沿海、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「陈留谢氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "陈留（今河南境内）", "speculative", "base"),
        ],
    },
    {
        "han": "郭", "slug": "GUO", "traditional": "郭", "pinyin": "Guo",
        "regions": ["华北", "华南", "东南亚"],
        "rom": ["Guo", "Kwok", "Kuek", "Quek"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「郭」氏出自姬姓，以居住地为氏：据传周文王之后住在虢（郭）地，遂以「郭」为氏；亦有以国为氏等说法。属传统源流学说。", "先秦（西周）", "中原", "moderate_signal", "base"),
            ("migration", "「郭」姓在华北与华南分布较广，与历代南迁及海外移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华北、华南、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「太原郭氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "太原（今山西境内）", "speculative", "base"),
        ],
    },
    {
        "han": "梁", "slug": "LIANG", "traditional": "梁", "pinyin": "Liang",
        "regions": ["华南", "东南亚", "海外华人社群"],
        "rom": ["Liang", "Leung", "Neo"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「梁」氏出自嬴姓：据传伯益之后受封于梁（今陕西韩城一带），后以「梁」为氏；另有以国、以邑等说法。属传统源流学说。", "先秦", "陕西韩城一带", "moderate_signal", "base"),
            ("migration", "「梁」姓在广东、广西与东南亚分布较广，与历代南迁及渡海移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华南、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「安定梁氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "安定（今甘肃境内）", "speculative", "base"),
        ],
    },
    {
        "han": "赵", "slug": "ZHAO", "traditional": "趙", "pinyin": "Zhao",
        "regions": ["华北", "全国", "海外华人社群"],
        "rom": ["Zhao", "Chiu", "Teo", "Trieu"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「赵」氏出自嬴姓：据传造父受封于赵城（今山西洪洞一带），后以「赵」为氏。属传统源流学说。", "先秦（西周）", "山西洪洞一带", "moderate_signal", "base"),
            ("migration", "「赵」姓在北方与全国分布很广，并与历代移民相关；具体支派源流需以族谱原文核对。", "汉唐至近现代", "全国及海外", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「天水赵氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "天水（今甘肃境内）", "speculative", "base"),
        ],
    },
    {
        "han": "周", "slug": "ZHOU", "traditional": "周", "pinyin": "Zhou",
        "regions": ["华北", "华南", "东南亚"],
        "rom": ["Zhou", "Chow", "Chew", "Chou"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「周」氏主要说法为出自姬姓：据传周平王之后以国名为氏作「周」；另有出自周赧王之后等说法。属传统源流学说。", "先秦（东周）", "河南洛阳一带", "moderate_signal", "base"),
            ("migration", "「周」姓在全国与东南亚均有分布，与历代南迁及移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "全国及东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「汝南周氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "汝南（今河南境内）", "speculative", "base"),
        ],
    },
    {
        "han": "徐", "slug": "XU2", "traditional": "徐", "pinyin": "Xu",
        "regions": ["华东", "华南", "东南亚"],
        "rom": ["Xu", "Tsui", "Chee", "Hsu"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「徐」氏出自嬴姓：据传伯益之后受封于徐（今江苏徐州、泗洪一带），后以「徐」为氏。属传统源流学说。", "先秦", "江苏徐州、泗洪一带", "moderate_signal", "base"),
            ("migration", "「徐」姓在华东与东南沿海分布较广，与历代南迁及移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华东、东南沿海、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「东海徐氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "东海（今山东郯城一带）", "speculative", "base"),
        ],
    },
    {
        "han": "胡", "slug": "HU", "traditional": "胡", "pinyin": "Hu",
        "regions": ["华东", "华南", "东南亚"],
        "rom": ["Hu", "Woo", "Oh"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「胡」氏主要说法为出自妫姓：据传陈国公子完之后，谥号为「胡」者以谥为氏；另有出自归姓（胡国）等说法。属传统源流学说。", "先秦", "中原", "moderate_signal", "base"),
            ("migration", "「胡」姓在华东与华南分布较广，与历代南迁及移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华东、华南、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「安定胡氏」等郡望标识，属谱牒叙事线索，不构成血缘证明。", "汉唐以降", "安定（今甘肃境内）", "speculative", "base"),
        ],
    },
    {
        "han": "何", "slug": "HE", "traditional": "何", "pinyin": "He",
        "regions": ["华南", "东南沿海", "东南亚"],
        "rom": ["He", "Ho", "Hor"],
        "note": "常见姓氏。所属人口与分布为概略印象，不代表任何具体宗族规模。",
        "claims": [
            ("origin", "传统姓氏书记载「何」氏出自姬姓：据传周成王弟叔虞之后受封于韩，春秋末韩灭，子孙以「韩」为氏，后因音近而写作「何」。属传统源流学说。", "先秦", "中原", "moderate_signal", "base"),
            ("migration", "「何」姓在广东、福建与东南亚分布较广，与历代南迁及渡海移民相关；具体支派需以族谱原文核对。", "汉唐至近现代", "华南、东南沿海、东南亚", "moderate_signal", "base"),
            ("genealogy_school", "谱牒中常见「庐江何氏」等郡望标识，属谱牒文化叙事线索，不构成血缘证明。", "汉唐以降", "庐江（今安徽境内）", "speculative", "base"),
        ],
    },
]


def load_romanization():
    import yaml

    data = yaml.safe_load((ROOT / "data/names/dialect-romanizations.yml").read_text(encoding="utf-8"))
    groups = {}
    for g in data.get("groups", []):
        groups[g["han"]] = g
    return groups


def dump_yaml(obj, header: str) -> str:
    import yaml

    body = yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)
    return header + body


def main() -> None:
    rom_groups = load_romanization()
    created_at = "2026-12-30"
    updated_at = "2026-12-30"

    # Per-surname profiles + claims
    for entry in SURNAMES:
        han = entry["han"]
        # Stable ASCII slug: pinyin + tone digit when the same syllable is shared (许 Xu3 / 徐 Xu2)
        s_id = entry["slug"]
        sid = f"SURN-{s_id}"
        group = rom_groups.get(han)
        assert group, f"missing romanization group for {han}"
        romanizations = []
        for h in group.get("hints", []):
            romanizations.append({
                "text": h.get("text"),
                "variety": h.get("variety", ""),
                "scheme": h.get("scheme", ""),
                **({"caution": h["caution"]} if h.get("caution") else {}),
            })
        claims = []
        claim_list = []
        for idx, (ctype, statement, era, place, level, src_key) in enumerate(entry["claims"], start=1):
            cid = f"CLAIM-{entry['slug']}-{idx:02d}"
            croom = {
                "entity_id": cid,
                "claim_id": cid,
                "entity_type": "SurnameOriginClaim",
                "surname_id": sid,
                "claim_type": ctype,
                "statement": statement,
                "era": era,
                "place": place,
                "source_refs": SOURCE_SETS[src_key],
                "evidence_level": level,
                "caveat": "同姓≠同宗",
                "rights_status": PUB,
                "verification_status": VER,
                "lineage_auto_completed": False,
                "created_at": created_at,
                "updated_at": updated_at,
                "scientific_boundary_note": "本条目为源流说法，不指向具体家族世系，不构成血缘结论。",
            }
            claims.append(cid)
            claim_list.append(croom)

        profile = {
            "entity_id": sid,
            "entity_type": "SurnameProfile",
            "surname_id": sid,
            "character": han,
            "traditional": entry["traditional"],
            "pinyin": entry["pinyin"],
            "romanizations": romanizations,
            "regions": entry["regions"],
            "origin_claims": claims,
            "population_note": entry["note"],
            "sources": [UROOT, "SHL-OPEN-DATA"] + SOURCE_SETS["base"],
            "rights_status": PUB,
            "verification_status": VER,
            "candidate_identity": False,
            "lineage_auto_completed": False,
            "concept_boundaries": BOUNDARIES,
            "created_at": created_at,
            "updated_at": updated_at,
        }

        # write surname profile
        header = (
            "# 姓氏百科 · SurnameProfile（Prompt 03 / 1.0）\n"
            "# 仅收录姓氏层面的源流说法与历史地理线索，不指向任何具体个人或家族世系。\n"
            "# 三条概念边界：同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。\n"
            "# 数据由 scripts/build_surnames.py 生成，字段遵循 schema/ancestry/surname-profile.schema.json。\n"
        )
        (ROOT / "data/ancestry/surnames" / f"{sid}.yml").write_text(dump_yaml(profile, header), encoding="utf-8")

        # write claims bundle
        cheader = (
            f"# 姓氏源流说法 · SurnameOriginClaim（{han} / {sid}，Prompt 03 / 1.0）\n"
            "# 每条说法均为「说法」，非血缘结论；caveat 固定为「同姓≠同宗」。\n"
            "# 字段遵循 schema/ancestry/surname-origin-claim.schema.json。\n"
        )
        bundle = {
            "schema": "uRoot-surname-claims/1.0",
            "surname_id": sid,
            "character": han,
            "generated_by": "scripts/build_surnames.py",
            "caveat_notice": "同姓≠同宗；以下为源流说法，不指向具体家族世系，不构成血缘结论。",
            "claims": claim_list,
        }
        (ROOT / "data/ancestry/claims" / f"{sid}.yml").write_text(dump_yaml(bundle, cheader), encoding="utf-8")

    # write index manifest
    index = {
        "schema": "uRoot-surname-index/1.0",
        "version": "1.0.0",
        "generated_by": "scripts/build_surnames.py",
        "notice": "首批 20 个常见姓氏；每条仅收录可追溯的源流说法与检索线索，不指向具体个人或家族。",
        "total_profiles": len(SURNAMES),
        "total_claims": sum(len(s["claims"]) for s in SURNAMES),
        "concept_boundaries": BOUNDARIES,
        "surnames": [
            {
                "surname_id": f"SURN-{s['slug']}",
                "character": s["han"],
                "traditional": s["traditional"],
                "pinyin": s["pinyin"],
                "profile_path": f"data/ancestry/surnames/SURN-{s['slug']}.yml",
                "claims_path": f"data/ancestry/claims/SURN-{s['slug']}.yml",
                "claim_count": len(s["claims"]),
            }
            for s in SURNAMES
        ],
    }
    header = (
        "# 中国姓氏百科索引（Prompt 03 / 1.0）\n"
        "# 首批 20 个常见姓氏。同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。\n"
    )
    (ROOT / "data/ancestry/surnames-index.yml").write_text(dump_yaml(index, header), encoding="utf-8")
    print(f"wrote {len(SURNAMES)} profiles, {index['total_claims']} claims")


if __name__ == "__main__":
    main()
