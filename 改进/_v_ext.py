"""验收：拓展素材装车（懒加载 + 详情渲染）。"""
import sys, time, base64
sys.path.insert(0, r'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C

OUT = r'D:/软件实现/单词记忆软件/改进/_shots'
c = C()

def ev(e, g=False):
    r = c.cmd('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True, userGesture=g)
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return 'EXC ' + json.dumps(res['exceptionDetails'], ensure_ascii=False)[:220]
    return res.get('result', {}).get('value')

print('=== 1. 冷启动态（不该加载数据）===')
print('  _extLoaded:', ev('typeof _extLoaded!=="undefined"?_extLoaded:"?"'), '（0=还没开始）')
print('  WN_EG 未定义:', ev('typeof WN_EG==="undefined"'))
print('  首屏可达:', ev('document.body.innerText.slice(0,40).replace(/\\n/g," / ")'))

print('=== 2. 打开一个词的详情页 ===')
# 直接用 hash 打开 state 的详情
wid = ev("""(()=>{const w=words.find(x=>String(x.word).toLowerCase()==='state'); return w?String(w.id):null;})()""")
print('  state 的 id:', wid)
if wid:
    ev("location.hash='#/detail?id=%s'" % wid)
    t0 = time.time()
    for _ in range(40):
        time.sleep(0.25)
        if ev('typeof WN_EG!=="undefined"'):
            break
    print('  数据到货耗时: %.1fs' % (time.time() - t0))
    print('  _extLoaded:', ev('_extLoaded'))
    print('  WN_EG 词数:', ev('typeof WN_EG!=="undefined"?Object.keys(WN_EG).length:"未加载"'))
    print('  WN_PH 词数:', ev('typeof WN_PH!=="undefined"?Object.keys(WN_PH).length:"未加载"'))
    print('  WN_CF 组数:', ev('typeof WN_CF!=="undefined"?Object.keys(WN_CF).length:"未加载"'))

print('=== 3. 详情页渲染出来的分区 ===')
print('  标题:', ev("[...document.querySelectorAll('#detailWrap .dt2-h')].map(x=>x.textContent).join(' | ')"))
print('  义项数:', ev("document.querySelectorAll('#detailWrap .dt2-sense').length"))
print('  可见例句数:', ev("document.querySelectorAll('#detailWrap .dt2-ex').length"))
print('  折叠例句按钮:', ev("[...document.querySelectorAll('#detailWrap .dt2-more')].map(b=>b.textContent).join(' , ')||'无'"))
print('  搭配条数:', ev("document.querySelectorAll('#detailWrap .dt2-ph').length"))
print('  带类型徽标:', ev("document.querySelectorAll('#detailWrap .dt2-ph .pt').length"))
print('  近义词条数:', ev("document.querySelectorAll('#detailWrap .dt2-syn').length"))
print('  易混组数:', ev("document.querySelectorAll('#detailWrap .dt2-conf').length"))
print('  易混三列行:', ev("document.querySelectorAll('#detailWrap .dt2-conf-row').length"))
print('  首条义项文本:', ev("(()=>{const s=document.querySelector('#detailWrap .dt2-sense'); return s?s.innerText.replace(/\\n/g,' / ').slice(0,160):'-';})()"))
print('  首条搭配文本:', ev("(()=>{const s=document.querySelector('#detailWrap .dt2-ph'); return s?s.innerText.replace(/\\n/g,' / ').slice(0,140):'-';})()"))
print('  首条易混文本:', ev("(()=>{const s=document.querySelector('#detailWrap .dt2-conf'); return s?s.innerText.replace(/\\n/g,' / ').slice(0,180):'-';})()"))

open(OUT + '/验收_详情装车_浅色.png', 'wb').write(
    base64.b64decode(c.cmd('Page.captureScreenshot', format='png')['result']['data']))
print('  截图 ok')
c.close()
