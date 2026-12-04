# -*- coding: utf-8 -*-
"""功能词黑名单（覆盖率/盘点统一口径，与 _cov_cf.py 一致）。

内容词 = 四书并集(gk+cet4+cet6+ky) - 本表 - 非纯字母词。
任何新脚本都从这里 import，不要各自复制，否则口径会漂移（曾出现差 6 个词）。
"""
FUNC = set("""a an the and or but if then than so as of at by for with about into over after before
to from in on off out up down under above below near far
i you he she it we they me him her us them my your his its our their mine yours ours theirs
this that these those there here what which who whom whose when where why how
be am is are was were been being do does did doing done have has had having
will would shall should can could may might must not no yes
one two three four five six seven eight nine ten
just very too also only even still yet ever never always often sometimes usually
well good big small new old young long short high low
mr mrs ms dr prof etc
let lets get got go goes going went come came came take took make made say said
like need want know think see look use find give tell
""".split())
