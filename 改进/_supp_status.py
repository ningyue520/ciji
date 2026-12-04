# -*- coding: utf-8 -*-
"""抓取进度监控：随时运行，显示 进程状态 / 进度 / 运行时长 / 预计剩余。
判定存活只看「心跳时间戳」(脚本每5词写一次)，不依赖 ps —— 之前 ps 在 Git Bash
下不显示脚本名，会误报。用法：python _supp_status.py
"""
import os, json, time

OUT    = r"D:\软件实现\单词记忆软件\改进\_supp_candidates.json"
STATUS = r"D:\软件实现\单词记忆软件\改进\_supp_status.json"
HEARTBEAT_TIMEOUT = 120   # 超过120秒没心跳就判定为中断

def main():
    st = None
    if os.path.exists(STATUS):
        try:
            st = json.load(open(STATUS, encoding="utf-8"))
        except Exception:
            st = None
    if not st:
        print("=" * 44)
        print("【例句抓取状态】", time.strftime("%Y-%m-%d %H:%M:%S"))
        print("  （未找到状态文件，脚本还没开始跑，或已被清空）")
        print("=" * 44)
        return

    pid = st.get("pid")
    hb = st.get("last_heartbeat")
    done = st.get("done", 0)
    total = st.get("total")
    start = st.get("start_epoch")
    finished = st.get("finished", False)

    # 存活判定：心跳新鲜(且未标记 finished)
    alive = bool(hb) and (time.time() - hb < HEARTBEAT_TIMEOUT) and not finished

    skip = review = 0
    if os.path.exists(OUT):
        try:
            d = json.load(open(OUT, encoding="utf-8"))
            skip = sum(1 for x in d if x.get("skip"))
            review = sum(1 for x in d if x.get("need_review"))
        except Exception:
            pass

    print("=" * 44)
    print("【例句抓取状态】", time.strftime("%Y-%m-%d %H:%M:%S"))
    if finished and total and done >= total:
        print("  进程 : ✅ 已正常完成")
    else:
        print("  进程 :", "🟢 运行中" if alive else "🔴 已停止 / 中断")
    if total:
        pct = (done / total * 100) if total else 0
        print(f"  进度 : {done} / {total}  ({pct:.1f}%)")
    else:
        print(f"  已完成(总数未知): {done}")
    print(f"  其中 : 无例句skip={skip}, 待复核={review}")
    if alive and start:
        el = time.time() - start
        print(f"  已运行 : {el/60:.1f} 分钟")
        if done > 0 and total:
            rate = done / el
            rem = total - done
            eta = rem / rate if rate > 0 else 0
            print(f"  预计剩余 : {eta/60:.1f} 分钟")
    elif (not alive) and total and done < total:
        print(f"  ⚠️ 已停但进度未满（{done}/{total}），重新运行 _supp_build.py 会自动续跑")
    elif finished:
        print("  ✅ 全部抓取完毕，可以进行下一阶段（校对+插入）")
    if pid:
        print(f"  (pid={pid})")
    print("=" * 44)

if __name__ == "__main__":
    main()
