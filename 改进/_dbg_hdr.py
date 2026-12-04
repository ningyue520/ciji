# -*- coding: utf-8 -*-
import io, re, glob, os

CF_H = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\uff08(.+?)\uff09$')
CF_H2 = re.compile(r'^## 组 (\S+)\u3000(.+?)\u3000〔(.+?)〕$')

fs = sorted(glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md'))
print('files:', len(fs))
t = io.open(fs[0], encoding='utf-8').read()
line = [l for l in t.splitlines() if l.startswith('## 组')][0]
print('header repr:', repr(line))
print('CF_H match:', bool(CF_H.match(line)))
print('CF_H2 match:', bool(CF_H2.match(line)))
n1 = sum(len(CF_H.findall(io.open(f, encoding='utf-8').read())) for f in fs)
n2 = sum(len(CF_H2.findall(io.open(f, encoding='utf-8').read())) for f in fs)
print('total CF_H:', n1, 'total CF_H2:', n2)
