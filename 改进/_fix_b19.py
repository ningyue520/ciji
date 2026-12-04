# -*- coding: utf-8 -*-
"""补全 _mk_cf_b19.py 的占位例句行：按行扫描，用 rows 第一个词作 key。"""
import io, ast
p = r'D:\软件实现\单词记忆软件\改进\_mk_cf_b19.py'
lines = io.open(p, encoding='utf-8').read().split('\n')

EGS = {
 'form': ["They discussed it on the public **forum**.", "Ice is a **form** of water."],
 'gasp': ["He could not **grasp** the rope.", "She **gasped** for air."],
 'hare': ["A **hare** dashed across the field.", "**Share** the cake with your brother."],
 'harp': ["This knife is very **sharp**.", "She played a tune on the **harp**."],
 'hear': ["I can **hear** music next door.", "His **heart** beat fast."],
 'heave': ["They **heaved** the box onto the truck.", "She believes in **heaven**."],
 'hell': ["The beach was full of **shells**.", "The doctor said it was **hell**."],
 'high': ["The plane flew **high** above us.", "He broke his **thigh** skiing."],
 'horn': ["The bull lowered its **horns**.", "A **thorn** pricked her finger."],
 'hose': ["Water sprayed from the **hose**.", "Their new **house** has a garden."],
 'insect': ["An **insect** landed on the leaf.", "Experts came to **inspect** the bridge."],
 'kill': ["The frost did not **kill** the plants.", "Driving is a useful **skill**."],
 'lack': ["A **lack** of sleep hurts health.", "The rope went **slack**."],
 'lane': ["Cars blocked the narrow **lane**.", "The **plane** took off on time."],
 'late': ["We arrived **late** for dinner.", "He washed his **plate**."],
 'lean': ["Do not **lean** on the glass door.", "Children **learn** by playing."],
 'light': ["Turn on the **light**, please.", "Nobody noticed the poor man's **plight**."],
 'mall': ["We met at the shopping **mall**.", "The **small** dog barked loudly."],
 'meal': ["A hot **meal** awaited them.", "Steel is a strong **metal**."],
 'money': ["She saves her **money**.", "The **monkey** climbed the tree."],
 'ouch': ["**Ouch**, that hurts!", "Do not **touch** the paint."],
 'pain': ["The **pain** kept him awake.", "They will **paint** the fence blue."],
 'park': ["We walked in the **park**.", "One **spark** started the fire."],
 'pear': ["She ate a ripe **pear**.", "The hunter carried a **spear**."],
 'pick': ["**Pick** the best apple for me.", "The needle gave a slight **prick**."],
 'pill': ["Take one **pill** after meals.", "Do not **spill** the milk."],
}

cur = None
n = 0
for i, ln in enumerate(lines):
    s = ln.strip()
    if s.startswith('dict(type='):
        cur = None
    elif s.startswith("('") and "'," in s and cur is None:
        cur = s[2:s.index("',")]
    if ln.rstrip() == "   egs='['),":
        assert cur in EGS, 'no egs for ' + str(cur)
        pair = EGS[cur]
        lines[i] = '   egs=[%s]),' % ', '.join('"%s"' % e for e in pair)
        n += 1
        cur = None

text = '\n'.join(lines)
ast.parse(text)
io.open(p, 'w', encoding='utf-8').write(text)
print('replaced', n, 'syntax OK')
