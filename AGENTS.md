# vector-db 课程协作规则

编写、修订或验收任一课及配套实验时，先加载项目技能 [$hello-vector-writing](.agents/skills/hello-vector-writing/SKILL.md)，按技能要求阅读 [课程大纲](syllabus.md) 第七节，尤其是“每课必守的证据与引用规则”。全部 40 课和已有初稿都适用。

先查阅原始资料，再写正文。每个概念、理论、观点、真实案例和数据都要有可核查的依据。检索算法优先读 Faiss 对应版本的实现，产品行为核对相应项目源码与官方文档。正文就近标注引用，每课末尾列出对应参考文献。区分来源事实、推导、教学示例和实测。逐条核对引用确实支持论断，缺证据的内容不得作为定论或通过验收。

## 目录约定

根目录 README.md 是课程入口，syllabus.md 是正式大纲。按 lessons/stageNN_主题/lessonNN_主题/ 组织课程，课号沿用全局 01–40。阶段目录依次使用 stage01_foundations、stage02_indexes、stage03_storage、stage04_scale、stage05_applications。按需创建目录。

每课的 lesson.md、配套实验 lab.md、示例脚本、test_*.py 和必要的 assets/ 就近存放。保留 Python 包标记，使根目录 unittest discover 可发现测试。命令从项目根目录执行，文档链接相对当前文件。新增章节时同步更新首页入口、[完成状态账本](docs/status.md)与[参考文献账本](docs/references.md)。
