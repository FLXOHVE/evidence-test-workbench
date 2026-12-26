# Evidence Test Workbench

**改了一条需求，哪些用例需要重审？** 对照两版预期，定位引用这条需求的用例。每条都能回到编写者提供的原文，依据不足的规则单列。

[English](README.md) · [示例用例](docs/example-output.md) · [用例设计 Skill](skills/evidence-case-design/SKILL.md) · [下游自动化项目](https://github.com/FLXOHVE/case-to-automation)

## 一条命令体验

**[下载 Python 安装包](https://github.com/FLXOHVE/evidence-test-workbench/releases/download/v0.2.0/evidence_test_workbench-0.2.0-py3-none-any.whl)** · [用例设计 Skill](https://github.com/FLXOHVE/evidence-test-workbench/releases/download/v0.2.0/evidence-case-design.zip) · [安装步骤和校验和](https://github.com/FLXOHVE/evidence-test-workbench/releases/tag/v0.2.0)

使用 Python 3.10 或以上版本，在源码根目录或安装 wheel 后运行。演示不需要安装额外依赖、登录账号或配置模型。

```sh
python -m evidence_test_workbench demo --output demo-output
```

打开 **`demo-output/review.html`**。点击用例下的 **Source evidence** 展开证据。[演示需求](evidence_test_workbench/data/requirements.md)会生成 4 条待审用例。R5 未说明归档后的外部同步行为，审阅页会把它保留为待确认项。

![审阅页展示同步规则缺口和筛选用例的需求依据](docs/review.png)

## 试试需求变更

假设产品要求归档条目额外显示“可恢复”标记。运行完上面的演示，再执行以下三行。

```sh
python examples/revise_archive.py
python -m evidence_test_workbench compile build/revised.json --output build/after
python -m evidence_test_workbench compare demo-output/handoff.json build/after/handoff.json --output build/changes
```

打开 **`build/changes/changes.html`**。4 条用例中有 1 条预期改变，其 ID 不变。下游不能继续沿用旧的审核映射。只改变引用的原文也会提示重审。项目范围、阶段和待定项另外记录，这个比较不会推测两段话的含义是否相同。

![归档用例变更前后对照](docs/changes.png)

## 改一条需求，观察结果

把 `demo-output/contract.json` 另存为 `changed.json`，将 `CL-FILTER` 的 `semantic_status` 从 `confirmed` 改成 `proposal`。再次编译会保留归档用例，筛选规则缺少确认，依赖它的三条用例暂停生成。

```sh
python -m evidence_test_workbench compile changed.json --output build/revised
```

每次使用新输出目录，已有结果会保留。审阅页和 `cases.md` 适合人工审查，`cases.json` 和 `summary.json` 保存展开过程与统计，`handoff.json` 将用例、来源和缺口交给下游。

## 追到一条真实失败的断言

R3 要求任务归档后同时满足两个条件，即从默认列表消失，并能在归档中查到。把 [Case to Automation](https://github.com/FLXOHVE/case-to-automation) 放在同级目录，在本仓库中运行下方命令。

```sh
python ../case-to-automation/tools/demo.py --handoff demo-output/handoff.json --output build/proof
```

打开 `build/proof/report.html`，沿着 `TASK-e62daab2a5e6f8a8` 查看只破坏第一个条件时的失败记录。演示使用配套的预审映射。修改预期后，即使用例 ID 没变，也需要重新审查对应关系。

## 接入自己的需求

人工或编码代理结合[用例设计 Skill](skills/evidence-case-design/SKILL.md)阅读需求，可以独立输出 Markdown。要用编译器，先按[结构化契约](evidence_test_workbench/data/task-list.contract.json)整理依据、操作与预期。编译器不调用模型，不批准用例，也不执行产品测试。需求原文是否充分、解释是否正确，仍需人工复核。

```sh
python -m unittest discover -s tests -v
python tools/package_skill.py --output dist/evidence-case-design.zip
```

欢迎用最小虚构样例反馈漏掉的条件、预期与实际结果。请勿把真实客户需求提交到公开 issue。

[设计边界](docs/design.md) · [发布范围](docs/publication.md) · [MIT 许可证](LICENSE)
