/* 短语排序表 · 双模式排序的「人工序」部分
   ------------------------------------------------------------------
   只影响「短语模式」里卡片的先后顺序，不动任何词条数据。
   改这里就能调顺序，**不用重编译 wordnote_ph.js，不用重新打包**。

   结构：
     t1.top       40 条跨词头绝对高频，顺序即排名（第 1 天从这儿出）
     t1.clusters  其余必考，按动词簇分桶；模式 A 会**轮转交错**取，
                  所以 look into / take on / get through / go up 会挨在一起，
                  而模式 B 会把整簇连着放
     t2.clusters  同上，次高频
     _fixed       固定搭配 / 介词块 / be 结构（没有动词可归的）
     partW        只给 T4 兜底用的小品词权重

   两条队列：
     模式 A  = t1.top → 轮转(t1.clusters) → 轮转(t2.clusters 含 _fixed) → ref → 兜底
     模式 B  = T1/T2 按短语首词聚族，族间按族内最优排名；T3/T4 直接接在后面（不聚族）
   排名 = 档号 × 10000 + 序号（T1 = 一万段，T2 = 两万段，裸词 +90000 沉底）

   写法约定：全小写；撇号用 ASCII '；必须与 wordnote_ph.js 原名一致
   （`改进/_ph_order_check.js` 会逐条核对，缺失的会列出来）
*/
window.PH_ORDER = {

  t1: {
    /* ---- 前 40：跨词头，谁更常用谁在前 ---- */
    top: [
      "look up", "take off", "get up", "go on", "make sure",
      "come on", "put on", "turn on", "break down", "set up",
      "look at", "look for", "look after", "take care of", "get rid of",
      "get used to", "go out", "go back", "go through", "come back",
      "put off", "turn off", "take part in", "make up one's mind", "run out of",
      "look forward to", "find out", "give up", "pick up", "put up",
      "take place", "look out", "go over", "get on", "get off",
      "get along", "carry out", "bring up", "come up with", "deal with"
    ],
    clusters: {
      look: [
        "look into", "look over", "look around", "look back", "look through",
        "look down on", "look up to", "look like", "look on", "look ahead"
      ],
      take: [
        "take on", "take up", "take over", "take in", "take out",
        "take away", "take down", "take after", "take back", "take action",
        "take notice of", "take advantage of", "take charge of", "take pride in",
        "take effect", "take turns", "take steps", "take it easy"
      ],
      get: [
        "get through", "get over", "get into", "get out of", "get together",
        "get away", "get by", "get across", "get ahead", "get in touch", "get ready"
      ],
      go: [
        "go up", "go down", "go off", "go into", "go away",
        "go ahead", "go by", "go for", "go with", "go wrong",
        "go to bed", "go shopping"
      ],
      come: [
        "come out", "come up", "come in", "come down", "come over",
        "come along", "come across", "come true", "come about"
      ],
      make: [
        "make up", "make out", "make for", "make a difference", "make a decision",
        "make a mistake", "make a living", "make friends", "make money",
        "make progress", "make use of"
      ],
      put: [
        "put out", "put in", "put down", "put away", "put forward",
        "put up with", "put aside", "put together", "put to use", "put an end to"
      ],
      turn: [
        "turn up", "turn down", "turn out", "turn into", "turn over",
        "turn around", "turn back", "turn away", "turn to", "turn in"
      ],
      break: [
        "break up", "break out", "break in", "break into", "break off",
        "break through", "break the law"
      ],
      set: [
        "set off", "set out", "set in", "set about", "set aside",
        "set free", "set fire to", "set an example"
      ],
      run: [
        "run into", "run after", "run away", "run over", "run short of"
      ]
    }
  },

  t2: {
    clusters: {
      go: [
        "go bad", "go abroad", "go home", "go to school", "go along",
        "go around", "go beyond", "go under", "go in for"
      ],
      come: [
        "come down to", "come into being", "come into use", "come off",
        "come through", "come to", "come under", "come to an end",
        "come forward", "come apart", "come between"
      ],
      make: [
        "make up for", "make sense", "make room", "make way", "make ends meet",
        "make the most of", "make fun of", "make an effort", "make an attempt",
        "make an impression", "make a choice", "make a promise", "make it",
        "make believe", "make certain", "make clear", "make good",
        "make a face", "make a noise"
      ],
      take: [
        "take the lead", "take root", "take shape", "take risks", "take measures",
        "take responsibility", "take hold of", "take pity on", "take interest in"
      ],
      look: [
        "look out for", "look as if"
      ],
      put: [
        "put back", "put across", "put through", "put down to",
        "put emphasis on", "put pressure on"
      ],
      turn: [
        "turn against", "turn a blind eye", "turn the corner", "turn the tables",
        "turn heads", "turn over a new leaf"
      ],
      break: [
        "break away", "break even", "break the ice", "break the news",
        "break a record", "break silence", "break a promise"
      ],
      set: [
        "set sail", "set a record", "set to work",
        "set foot"
      ],
      run: [
        "run through", "run up", "run down", "run off", "run on",
        "run for", "run across", "run against", "run along", "run around",
        "run wild", "run dry", "run late", "run errands"
      ],
      bring: [
        "bring about", "bring back", "bring down", "bring forward", "bring in",
        "bring out", "bring together"
      ],
      give: [
        "give in", "give out", "give away", "give back", "give off",
        "give rise to", "give way to"
      ],
      keep: [
        "keep on", "keep up", "keep out", "keep away", "keep back",
        "keep from", "keep in touch", "keep an eye on", "keep in mind",
        "keep pace with", "keep track of", "keep quiet"
      ],
      call: [
        "call on", "call for", "call off", "call up", "call back", "call in", "call out"
      ],
      hold: [
        "hold on", "hold up", "hold back", "hold out", "hold down",
        "hold onto", "hold one's breath"
      ],
      fall: [
        "fall down", "fall off", "fall over", "fall apart", "fall behind",
        "fall asleep", "fall ill", "fall in love", "fall short of", "fall back on"
      ],
      carry: ["carry on", "carry away", "carry through"],
      pick: ["pick out", "pick on"],
      sit: [
        "sit down", "sit up", "sit back", "sit in", "sit on", "sit through", "sit around"
      ],
      stand: [
        "stand up", "stand by", "stand out", "stand for", "stand up for",
        "stand up to", "stand back"
      ],
      talk: ["talk about", "talk to", "talk over", "talk into", "talk back"],
      think: ["think about", "think of", "think over", "think through", "think up", "think twice"],
      throw: ["throw away", "throw up", "throw out", "throw off", "throw light on"],
      try: ["try on", "try out", "try for"],
      wear: ["wear out", "wear off", "wear down"],
      work: ["work out", "work on", "work at", "work up", "work off"],
      wait: ["wait for", "wait on", "wait up"],
      watch: ["watch out", "watch over", "watch for", "watch out for"],
      stay: ["stay up", "stay away", "stay in", "stay out", "stay behind"],
      pull: [
        "pull up", "pull out", "pull off", "pull down", "pull through",
        "pull together", "pull over", "pull back"
      ],
      push: ["push up", "push through", "push forward", "push back", "push for"],
      pass: [
        "pass on", "pass by", "pass away", "pass out", "pass through",
        "pass up", "pass over", "pass down"
      ],
      send: ["send for", "send out", "send off", "send in", "send away", "send back"],
      step: ["step up", "step down", "step in", "step forward", "step aside", "step back"],
      walk: ["walk out", "walk away", "walk up", "walk in", "walk through", "walk off"],
      show: ["show up", "show off", "show around", "show in", "show out"],
      open: ["open up", "open out"],
      close: ["close down", "close in", "close up"],
      start: ["start up", "start off", "start out", "start over"],
      stop: ["stop by", "stop off", "stop over"],
      end: ["end up", "end in", "end with"],
      wake: ["wake up"],
      warm: ["warm up"],
      write: ["write down", "write off", "write up", "write back"],

      /* ---- 固定搭配：没有动词可归，按形态分四组（模式 B 里也按这四组聚） ---- */
      _prep: [
        "at least", "at last", "at first", "at once", "at all", "at present",
        "at the same time", "at the age of", "at the end of",
        "in fact", "in time", "in short", "in general", "in detail", "in advance",
        "in vain", "in public", "in person", "in place", "in order", "in case",
        "in charge", "in common", "in danger", "in effect", "in front of",
        "in future", "in honour of", "in line with", "in no time", "in other words",
        "in practice", "in return", "in search of", "in spite of", "in terms of",
        "in the end", "in the long run", "in the meantime", "in the way",
        "in use", "in addition", "in contrast", "in case of",
        "on time", "on purpose", "on foot", "on duty", "on sale", "on board",
        "on the contrary", "on the other hand", "on the whole", "on average",
        "on behalf of", "on the spot", "on the way",
        "by accident", "by chance", "by mistake", "by hand", "by heart",
        "by means of", "by no means", "by all means", "by way of", "by far",
        "for example", "for instance", "for free", "for good", "for sale",
        "for the sake of", "for the time being"
      ],
      _conj: [
        "as well as", "as a result", "as usual", "as follows", "as for", "as to",
        "as if", "as long as", "as soon as", "as far as", "so far", "such as",
        "rather than", "more than", "no more than", "would rather", "had better"
      ],
      _be: [
        "be about to", "be able to", "be going to", "be supposed to", "be bound to",
        "be likely to", "be willing to", "be sure to", "be fond of", "be aware of",
        "be capable of", "be short of", "be proud of", "be afraid of", "be tired of",
        "be good at", "be interested in", "be busy with", "be familiar with",
        "be satisfied with", "be concerned about", "be based on", "be used to",
        "be subject to", "be devoted to", "be opposed to", "be exposed to",
        "be related to", "be equal to", "be similar to", "be due to"
      ],
      _adv: [
        "above all", "after all", "first of all", "all in all", "once and for all"
      ]
    }
  },

  /* 网络权威清单（新东方四六级动词词组 + 50 个常考固定搭配 + 考研帮历年高频词组），
     去重后 619 条。作用只有一个：**T1/T2 没排到的，靠这张表进 T3**，比纯自动排的 T4 靠前。
     表本身是 A-Z 抄的、没有频次含义，所以 T3 内部还会按末词权重+词长再排一次。
     原始出处见 `短语模式/10_网络权威清单_原始采集.md`。 */
  ref: [
      "yield to", "be worthy of", "absence of mind", "be absorbed in", "be concentrated on",
      "be focused on", "be abundant in", "access to", "by accident", "of one's own accord",
      "in accord with", "with one accord", "in accordance with", "on one's own account", "on account of",
      "on no account", "take into account", "account for", "accuse of", "be accustomed to",
      "be acquainted with", "adapt oneself to", "in addition", "in addition to", "adhere to",
      "adjacent to", "adjust to", "admit of", "in advance", "to advantage",
      "have an advantage over", "take advantage of", "agree with", "agree to", "in agreement with",
      "ahead of", "ahead of time", "in the air", "above all", "in all",
      "after all", "all at once", "once and for all", "first of all", "all in all",
      "all but", "allow for", "amount to", "answer for", "answer to",
      "be anxious about", "apologize to sb for sth", "appeal to", "apply for", "apply to",
      "approve of", "arise from", "arrange for", "arrive at", "arrive in",
      "be ashamed of", "assure sb of sth", "attach to", "make an attempt at", "attend to",
      "attend on", "attitude to", "attribute to", "on average", "be aware of",
      "at the back of", "in the back of", "on the back of", "at one's back", "turn one's back on",
      "behind one's back", "be based on", "on the basis of", "beat at", "begin with",
      "to begin with", "on behalf of", "believe in", "benefit from", "for the benefit of",
      "for the better", "get the better of", "by birth", "give birth to", "blame sb for sth",
      "blame sth on sb", "in blossom", "on board", "boast of", "out of breath",
      "in brief", "on business", "be busy with", "but for", "be capable of",
      "in any case", "in case", "in case of", "in the case of", "in no case",
      "be cautious of", "be certain of", "for certain", "be consistent with", "consult sb on sth",
      "to one's heart's content", "be content with", "contrary to", "on the contrary", "contrast with",
      "in contrast to", "by contrast", "contribute to", "under control", "out of control",
      "at one's convenience", "convince sb of sth", "cope with", "in the corner of", "delight in",
      "take delight in", "in demand", "on demand", "be dependent on", "deprive sb of sth",
      "derive from", "despair of", "in despair", "despite", "in detail",
      "deviate from", "on a diet", "differ from", "in difficulties", "in disorder",
      "on display", "dispose of", "beyond dispute", "in dispute", "in the distance",
      "count on", "dedicate to", "die down", "die off", "die out",
      "difference in", "doubt about", "due to", "dwell on", "enter for",
      "enter into", "even if", "even though", "ever since", "faithful to",
      "far from", "figure out", "focus on", "for all", "for example",
      "for instance", "for the purpose of", "for the sake of", "frankly speaking", "freedom from",
      "from now on", "gather up", "generally speaking", "get along with", "get away with",
      "get down to", "give way", "go beyond", "go in", "hand on",
      "have a bearing on", "have difficulty with", "hold down", "hold on to", "if only",
      "instead of", "instruct in", "insure for", "insure against", "intend for",
      "be intent on", "in the interests of", "interfere in", "interfere with", "at intervals",
      "intervene in", "invest in", "be involved in", "by itself", "in itself",
      "be jealous of", "jump at", "jump on", "junior to", "be keen on",
      "keep a close watch on", "to the best of one's knowledge", "at large", "lean against", "in the least",
      "at one's leisure", "lend itself to", "at length", "go to any length", "be liable to",
      "be liable for", "lie in", "for life", "in the light of", "throw light on",
      "in line with", "long for", "for long", "before long", "in the long run",
      "in the short term", "be at a loss", "major in", "as a matter of fact", "by all means",
      "by means of", "by no means", "in memory of", "on the mend", "at the mercy of",
      "be in a mess", "make a mess of", "bear in mind", "bring to mind", "call to mind",
      "by mistake", "at the moment", "for the moment", "at the last moment", "in the mood for",
      "no more than", "for the most part", "make the most of", "be something of", "name after",
      "native to", "by nature", "in nature", "be in the nature of", "none other than",
      "for nothing", "nothing but", "to say nothing of", "at short notice", "until further notice",
      "take notice of", "object to", "objection to", "on occasion", "occupy oneself with",
      "occur to", "once in a while", "for once", "by oneself", "operate on",
      "be of the opinion", "in one's opinion", "be opposed to", "be opposite to", "in order",
      "out of order", "made to order", "originate in", "originate from", "on the outskirts of",
      "owe to", "on one's own", "of one's own", "keep pace with", "take pains",
      "go to great pains", "part with", "participate in", "be particular about", "in particular",
      "passion for", "be patient with", "pay for", "be at peace with", "in peace",
      "peculiar to", "penalty for", "persist in", "in person", "in place",
      "in place of", "take pleasure in", "be on the point of", "beside the point", "come to the point",
      "to the point", "point at", "point out", "popular with", "popular among",
      "in the position of", "in practice", "be out of practice", "put into practice", "prefer to",
      "prepare for", "in the presence of", "for the present", "at present", "preside over",
      "prevail over", "prevent from", "previous to", "prior to", "take pride in",
      "pride oneself on", "in principle", "in private", "in public", "proceed from",
      "proceed with", "in progress", "prohibit from", "in proportion to", "protect from",
      "be proud of", "provide for", "on purpose", "to the purpose", "be qualified in",
      "be qualified for", "call in question", "beyond question", "out of the question", "in question",
      "without question", "be caught in the rain", "at random", "range over", "range between",
      "at any rate", "beyond the reach of", "out of reach", "within reach", "react to",
      "react on", "react against", "be ready for", "in reality", "beyond all reason",
      "by reason of", "reason with", "in the red", "refer to as", "with reference to",
      "with regard to", "regardless of", "in relation to", "relevant to", "to one's relief",
      "relieve of", "rely on", "remark on", "remedy for", "remind sb of",
      "in good repair", "under repair", "reply to", "beyond reproach", "beyond belief",
      "beyond hope", "resort to", "with respect to", "respond to", "in response to",
      "be responsible for", "rest on", "rest with", "restrain from", "restrict to",
      "result in", "with the result that", "in return for", "ask after", "ask for",
      "break down", "break in", "break into", "break off", "break out",
      "break through", "break up", "bring about", "bring down", "bring forth",
      "bring forward", "bring out", "bring up", "build up", "burn out",
      "burn up", "call for", "call off", "call on", "call up",
      "care for", "carry off", "carry on", "carry out", "catch at",
      "catch on", "check in", "check out", "cheer up", "clear away",
      "clear up", "come off", "come on", "come out", "come round",
      "come through", "come to", "come up", "count up", "cover up",
      "cross off", "cross out", "cut across", "cut back", "cut in",
      "cut out", "cut short", "deal with", "deep down", "do without",
      "draw in", "draw up", "dress up", "drop by", "drop in",
      "drop off", "drop out", "dry out", "dry up", "fall behind",
      "fall through", "find out", "get across", "get around", "get at",
      "get away", "get by", "get down", "get in", "get into",
      "get off", "get over", "get through", "get together", "get up",
      "give away", "give back", "give off", "go after", "go ahead",
      "go down", "go off", "go out", "go over", "go round",
      "go through", "go under", "go up", "go with", "go without",
      "hand down", "hand in", "hang about", "hang up", "hurry up",
      "improve on", "keep back", "keep off", "keep to", "keep up",
      "let down", "let off", "let out", "line up", "live on",
      "live through", "live up to", "look after", "look at", "look back",
      "look for", "look in", "look into", "look on", "look out",
      "look over", "look through", "look up", "make for", "make out",
      "make up", "mix up", "pass away", "pass out", "pay back",
      "pay off", "pay up", "pick out", "pick up", "pull down",
      "pull in", "pull off", "pull out", "pull together", "pull up",
      "put across", "put aside", "put away", "put in", "put on",
      "put out", "put up", "refer to", "ring off", "run down",
      "run into", "run off", "run over", "see off", "see through",
      "see to", "send for", "send in", "set aside", "set back",
      "set down", "set forth", "set off", "set out", "set up",
      "show off", "show up", "shut out", "sit up", "speed up",
      "stand by", "stand for", "stand out", "stand up", "step up",
      "stick out", "stick to", "take after", "take away", "take down",
      "take in", "take off", "take on", "take over", "take to",
      "take up", "think over", "throw away", "touch on", "turn down",
      "turn in", "turn off", "turn on", "turn out", "turn over",
      "turn to", "turn up", "use up", "warm up", "wear off",
      "wear out", "while away", "wipe out", "work out", "work up",
      "write off", "make a difference", "in terms of", "as a result", "in favor of",
      "at the expense of", "in the meantime", "in the event of", "in the face of", "in the wake of",
      "in the absence of", "in the course of", "in the interest of", "in the name of", "in the form of",
      "in the hope of", "in the process of", "in the context of", "in the pursuit of", "in the realm of",
      "in the vicinity of", "in the midst of", "in the shadow of", "in the spirit of",
  ],

  /* 只给 T4 兜底：大致对应「这个组合有多常见」 */
  partW: {
    "out": 100, "up": 98, "on": 96, "off": 90, "in": 88, "into": 86,
    "through": 80, "over": 78, "back": 76, "down": 74, "to": 72,
    "for": 70, "at": 68, "with": 66, "forward": 60, "about": 56,
    "away": 54, "around": 50, "round": 48, "along": 44, "of": 40,
    "across": 40, "by": 36, "after": 34, "from": 30, "together": 30,
    "under": 26, "against": 22, "behind": 20, "before": 18,
    "apart": 16, "aside": 14, "beyond": 12
  }
};
