# SMS Spam Classifier

An English SMS classifier that combines word-frequency scoring with rules for code requests and safety reminders. The experiment tracks false positives and false negatives as the classifier changes.

## 运行项目

在项目目录运行 `python3 train_sms.py`。脚本使用 Python 标准库，从 [messages.csv](data/messages.csv) 读取 13 条训练短信和 6 条测试短信。所有样本都是虚构的。

程序先检查安全提醒、门禁码通知和索码规则，再用多项式朴素贝叶斯的词频方法给其余短信打分。得分较高的类别胜出。没有任何已知词且没有命中规则时，返回 `unknown`。

## 实验结果

误报是正常短信（`ham`）被判成垃圾短信（`spam`），漏报是垃圾短信被判成正常短信。

| 测试组 | 阶段 | 准确率 | 误报 | 漏报 | 未分类 |
| --- | --- | ---: | ---: | ---: | ---: |
| `messages.csv` 中的原始测试 | 当前回归测试 | 6/6 | 0 | 0 | 0 |
| [fresh_test.csv](data/fresh_test.csv) | 首次运行 | 5/6 | 1 | 0 | 0 |
| `fresh_test.csv` | 扩展安全提醒规则后 | 6/6 | 0 | 0 | 0 |
| [holdout_test.csv](data/holdout_test.csv) | 首次独立评估 | 4/8 | 3 | 1 | 0 |
| `holdout_test.csv` | 根据错例改进后的回归测试 | 8/8 | 0 | 0 | 0 |

**首次独立评估是 4/8。** 后来的 8/8 是看过错例、调整模型后，在同一批短信上重跑的结果。这几组手写样本规模很小，今后评估新说法时需要另建一组测试。

## 误判分析

| 错例 | 原因 | 调整与复测 |
| --- | --- | --- |
| 正常付款通知被判为 `spam` | `fee` 和 `release` 也出现在要求付款的垃圾训练短信中。把测试句的 `to release` 换成 `for` 后，预测变为 `ham`。 | 补充不同措辞、包含 `release` 的正常付款样本后，原句为 `ham`，要求付款的测试短信仍为 `spam`。 |
| 伪装成取件通知的索码短信被判为 `ham` | 单测索码后半句时是 `spam`，但整句的取件措辞让词频模型偏向 `ham`。 | 在词频打分前识别同一句中的 `send`、`share` 或 `reply with` 后接 `code` 的措辞。 |
| `Never share your one-time code with anyone.` 被判为 `spam` | `share … code` 触发拦截，原来的提醒例外只接受特定措辞。 | 放行匹配整条短信的 `Never share` 和 `one-time code` 提醒。 |
| 牙医改期通知被判为 `spam` | 模型跳过没见过的 `dentist` 等词。`to` 对垃圾类的贡献盖过了 `appointment` 对正常类的贡献。 | 补了一条不同措辞的牙医改期训练短信，原句改判为 `ham`。 |
| 要求付配送费的短信被判为 `ham` | `pay` 推向 `spam`，但 `the`、`parcel` 和 `will` 把总分拉回 `ham`，表示条件的 `unless` 未参与打分。 | 补了一条不同措辞的“不付款就退回”训练短信。原句改判为 `spam`，正常收费通知仍为 `ham`。 |
| 熟人说会发门禁码，被判为 `spam` | `send … code` 同样会匹配发送门禁码的通知。 | 只放行符合完整句式的门禁码通知。 |
| `Please do not reply with your login code.` 被判为 `spam` | `reply with … code` 触发拦截，旧例外没有覆盖这句否定式提醒。 | 扩展整条短信的提醒匹配。直接索要登录码，以及在提醒后追加索码请求的测试，仍为 `spam`。 |

门禁码规则也通过了两条边界检查。直接索要门禁码，以及在正常通知后追加索码请求，都判为 `spam`。
