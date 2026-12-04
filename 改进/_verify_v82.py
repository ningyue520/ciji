# -*- coding: utf-8 -*-
"""CDP 验证：读取若干词的「词形家族」区块文本，并截屏一张。"""
import sys, time
sys.path.insert(0, 'C:/Users/mo/AppData/Local/Temp')
from cdp2 import C

WORDS = ['information', 'italy', 'policeman', 'new', 'conclusive', 'jupiter',
         'aware', 'advice', 'chinese']

JS = """(function(){
  var secs=document.querySelectorAll('.dt2-sec');
  for(var i=0;i<secs.length;i++){
    var h=secs[i].querySelector('.dt2-sec-h,.dt2-h,h3,h4');
    var t=secs[i].innerText||'';
    if(t.indexOf('词形家族')>=0){
      return t.split('\\n').filter(function(x){return x.trim();}).join(' | ').slice(0,500);
    }
  }
  return 'NOFORM';
})()"""


def main():
    c = C()
    for w in WORDS:
        c.eval("openDetail(%r)" % w)
        time.sleep(0.7)
        print("==", w, "==>", c.eval(JS))
    # 回到 information 截一张
    c.eval("openDetail('information')")
    time.sleep(0.8)
    c.eval("(function(){var e=document.querySelector('.dt2-fgrp');if(e)e.scrollIntoView({block:'center'});})()")
    time.sleep(0.5)
    c.shot(r'D:/软件实现/单词记忆软件/改进/_shots/v82_information.png')
    print('shot saved')
    c.close()


if __name__ == '__main__':
    main()
