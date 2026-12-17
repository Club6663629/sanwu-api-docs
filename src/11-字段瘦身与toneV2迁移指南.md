# 字段瘦身与迁移指南（2026-12-17，v9 最终口径）

> **给客户端的一句话**：`detail` 接口只保留可以直接展示的结论——大运读 `daYunList[].tone`（`level`/`label`/`unified`/`text`），流年读 `jiXiong` / `dongCnt` / `events[]`，客户解读文案读 `interpretation`（道长审定）。**顶层 `blindAnalysis` 与 `analysisBasis` 已整块下线**（v9），客户端不要再读；v7 的 `toneV2`、`liuNian[].v2`、`dayunTone`、`liangJi`、`xiang`（数组镜像）、`order` 以及旧 `mangpai` 层同样已取消。接口地址、鉴权、会员门槛均未变。
>
> 影响接口：仅 `GET /api/open/v1/mingli/detail`。`summary`、`/me/today`、问卦、问事等接口未改动。

## 一、v9 改了什么、为什么改

盲派十步推演（定体用、寻根基、观气势、看做功、找病药、取象、库开合）是引擎的**内部推演依据**，作用是算出大运基调与流年引动结论，不是给客户看的文案；之前把它整块返回给客户端，既不该外露，也带出了内部字段名。v9 起：

- 删除 `detail.blindAnalysis`（`tiYong`/`genJi`/`qiShi`/`zuoGong`/`bingYao`/`quXiang`/`ku`/`pendingReview`）
- 删除 `detail.analysisBasis`（框架、十步清单、维度、内部字段说明）
- `interpretation.note` 去掉内部字段名，只留「文案来自后台道长审定」
- 推演过程仅在调试台 `/lab` 可见（内部调用带 `opts.debug` → `_debug`），客户端接口不带

客户端能用的客户向文案：`detail.interpretation`（道长批命 / 命图破局，后台大师审定落库）。

## 二、删掉/改名的字段（客户端请同步改引用）

| 旧写法 | v9 现状 |
|---|---|
| `detail.blindAnalysis`（`.tiYong`/`.genJi`/`.qiShi`/`.zuoGong`/`.bingYao`/`.quXiang`/`.quXiang.dimensions`/`.ku`/`.pendingReview`） | **整块删除**，不要再读；客户向解读文案读 `detail.interpretation` |
| `detail.analysisBasis`（`framework`/`steps`/`dimensions`/`pendingReview`/`note`/`deprecated`） | **整块删除** |
| `daYunList[].toneV2` | 改读 `daYunList[].tone`（只剩 `level`/`label`/`unified`/`text`） |
| `toneV2.ganLevel` / `zhiLevel` / `ganCat` / `zhiCat` / `basis` / `actsOnChart` / `rule` | 已收回；要展示干支分看，读 `tone.unified` 与 `tone.text` |
| `liuNian[].v2` / `v2.dongCnt` / `v2.events` / `v2.liangJi` / `v2.xiang` / `v2.order` / `v2.text` | 已取消；改读 `liuNian[].dongCnt`、`liuNian[].events[]`（逐条的 `liang` / `xiang` / `text`） |
| `liuNian[].dayunTone` | 改读 `liuNian[].jiXiong`：`{level: ji/xiong/ping, label: 吉/凶/平}` |
| `liuNian[].level` / `dongXing*` / `suiYunNote` / `mangpai` | 已删除；改读上表字段 |
| `detail.mangpai`（旧 v1 层）/ `dayMasterStrength` / `mangpai.strength` | 已删除；四柱读 `siZhu`，客户向解读读 `interpretation` |
| `pillarsMap` / `pillars` | 已删除；四柱只读 `siZhu`（`pillarsMap` 与 `siZhu` 完全同结构） |
| `tone`（v6 旧口径）/ `tongKan` | 已删除；统一读 `daYunList[].tone`（v8 起） |

## 三、现在还能读的字段（`detail`）

| 区域 | 字段 |
|---|---|
| 客户解读文案 | `interpretation`（`textSource` / `sections[{key,label,text,source,pendingReview,taskId,taskStatus,note}]` / `note`） |
| 命盘 | `chartNo` / `subject` / `pillarBasis` / `siZhu` / `fourPillarsText` / `mainStars` / `shenSha` / `fiveElementStrength` / `extra{taiYuan,mingGong,shenGong}` / `fiveElements` / `startLuck` / `current` |
| 大运 | `daYunList[].index/ganZhi/isChild/isCurrent/startYear/endYear/startAge/endAge/tone/liuNian` |
| 流年 | `liuNian[].year/age/ganZhi/isCurrent/suiYunBingLin/months/jiXiong/dongCnt/events[]` |

### 大运 `daYunList[i].tone`

| 字段 | 取值 |
|---|---|
| `level` | `ji` / `xiong` / `ping` / `qianJiHouXiong` / `qianXiongHouJi` |
| `label` | `吉` / `凶` / `平` / `前吉后凶` / `前凶后吉` |
| `unified` | bool；`false`＝前五年看干、后五年看支 |
| `text` | 一整句结论，可直接展示 |

> **条件输出**：童限（`daYunList[0]`，`isChild=true`）无干支，**不返回 `tone`**；渲染前先判 `isChild` / `ganZhi`。

### 流年 `daYunList[i].liuNian[j]`

| 字段 | 说明 |
|---|---|
| `jiXiong` | `{level: ji/xiong/ping, label: 吉/凶/平}`（已按「大运定乾坤」缩放） |
| `dongCnt` | 动几星（＝应几件事）；无引动年份 `0` |
| `events[]` | 一件事一条：`{no, action, target, star, liang, xiang, text}`；无引动年份 `[]` |

`events[]` 各键：`action`（透/合/冲/穿/破/刑/自刑/三合/三会/干合/干冲）、`target`（被引动对象，如「月支卯」）、`star`（十神或类别）、`liang`（量级：小动/中动/大动）、`xiang`（取象，如「才华/子女/口才」）、`text`（可直接展示的一句话）。

## 四、改前改后对照（代码）

```js
// ❌ 旧写法（v9 已不存在）
const blind = detail.blindAnalysis;        // undefined
const lines = blind.tiYong.lines;          // TypeError
const basis = detail.analysisBasis;        // undefined
const t = dy.toneV2;                       // undefined
const moved = ln.v2.dongCnt;               // TypeError
const evts = ln.v2.events;                 // TypeError
const yearTone = ln.dayunTone;             // undefined

// ✅ v9 写法
const t = dy.tone;                         // { level, label, unified, text }
const toneText = t.text;                   // 直接展示
const TONE_LABEL = { ji: '吉', xiong: '凶', ping: '平', qianJiHouXiong: '前吉后凶', qianXiongHouJi: '前凶后吉' };
const jx = ln.jiXiong;                     // { level, label }
const moved = ln.dongCnt;                  // 数字
const evts = ln.events;                    // [{no,action,target,star,liang,xiang,text}]
const movedText = evts.map(e => e.text).join('；');
const interp = detail.interpretation;      // 道长审定文案（客户向）

// 童限步没有 tone —— 要判空
if (dy.isChild) { /* 只渲染年份区间与流年 */ }
```

## 五、体积对比（同一账号 sanxing7，同一张命盘实测）

| 版本 | `detail` 响应体 | 变化 |
|---|---|---|
| 最早版 | 252,923 字节 | — |
| v7 | 101,548 字节 | −60% |
| v8 | 76,681 字节 | −25% |
| **v9** | **70,983 字节 / 51,904 字符** | **−7%** |

v9 起 `detail` 返回中不含 `blindAnalysis`、`analysisBasis`、`tiYong`/`genJi`/`qiShi`/`zuoGong`/`bingYao`/`quXiang`、`toneV2`、`mangpai`、`_debug`、`dayunTone`、`liangJi`、`order` 等字样（已实测）。`interpretation.sections[].pendingReview` 是道长审定状态，仍在（属正常字段）。

## 六、必须知道的两件事

1. **结论会变，不是显示变化**：吉凶按盲派推演重算，历史命盘里某些大运/流年吉凶与旧版不同（如丙午、丁未由「凶」变「吉」，壬子由「吉」变「凶」）。这是口径纠偏，不是数据错误。
2. **推演文案仍在大师审定中**：细节以道长审定为准；客户端不展示推演过程，只展示 `tone` / `jiXiong` / `events` / `interpretation`。

## 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-17 | v9 | **盲派十步推演文案不再对客户端返回**：删除 `detail.blindAnalysis` 与 `detail.analysisBasis`；`interpretation.note` 去掉内部字段名；推演过程仅调试台 `/lab` 可见；体积 76,681 → 70,983 字节 |
| 2026-12-17 | v8.1 | 文档补充（接口未变）：写明 `ku` 条件输出样本（当时仍在 `blindAnalysis.ku`，v9 起该块已删） |
| 2026-12-17 | v8 | 按「修正输出格式」收敛：`toneV2` → `tone`；流年展平为 `jiXiong`/`dongCnt`/`events[]`；旧 `mangpai` 整块下线；体积 101,548 → 76,681 字节 |
| 2026-12-17 | v7 | `detail` 吉凶统一到盲派 v2 口径；删除 `tone`/`tongKan`/`pillarsMap`/`pillars` 等旧字段；体积 252,923 → 101,548 字节 |
