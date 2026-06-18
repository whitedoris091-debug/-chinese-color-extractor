# 🤝 贡献指南

感谢你考虑为 **Chinese Color Extractor** 做贡献！

## 📋 目录

- [行为准则](#行为准则)
- [我能如何贡献](#我能如何贡献)
- [开发流程](#开发流程)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [Pull Request 流程](#pull-request-流程)

---

## 行为准则

### 我们的承诺

为了营造一个开放和友好的环境，我们承诺让参与项目和社区的每个人都享有无骚扰的体验，无论年龄、体型、残疾、种族、性别认同和表达、经验水平、教育程度、社会经济地位、国籍、外貌、种族、宗教或性取向如何。

### 我们的标准

积极行为示例：

- 使用友好和包容的语言
- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

---

## 我能如何贡献

### 报告 Bug

在提交 Bug 报告之前，请先：

1. 检查 [Issues](https://github.com/whitedoris091-debug/chinese-color-extractor/issues) 中是否已有相同问题
2. 确认你使用的是最新版本
3. 收集以下信息：
   - 操作系统和版本
   - Python 版本
   - 完整的错误信息和堆栈跟踪
   - 复现步骤
   - 预期行为和实际行为

### 提交功能建议

功能建议应包括：

- **清晰的标题**：简明扼要地描述建议
- **详细描述**：说明为什么需要这个功能
- **使用场景**：举例说明如何使用这个功能
- **替代方案**：描述你考虑过的替代方案

### 改进文档

文档改进包括：

- 修正拼写或语法错误
- 添加缺失的文档
- 改进现有文档的清晰度
- 添加更多使用示例

### 提交代码

参见下方的 [开发流程](#开发流程)

---

## 开发流程

### 1. Fork 和 Clone

```bash
# Fork 后 clone 你的仓库
git clone https://github.com/whitedoris091-debug/chinese-color-extractor.git
cd chinese-color-extractor

# 添加上游仓库
git remote add upstream https://github.com/original-owner/chinese-color-extractor.git
```

### 2. 创建分支

```bash
# 从 main 创建新分支
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/your-bug-fix
```

分支命名规范：

- `feature/` - 新功能
- `fix/` - Bug 修复
- `docs/` - 文档更新
- `refactor/` - 代码重构
- `test/` - 测试相关

### 3. 安装开发依赖

```bash
# 使用 uv 安装依赖
uv sync

# 或使用 pip
pip install -r requirements-dev.txt
```

### 4. 进行开发

- 遵循 [代码规范](#代码规范)
- 添加必要的测试
- 更新相关文档

### 5. 运行测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_color_extractor.py

# 检查代码覆盖率
pytest --cov=src tests/
```

### 6. 提交更改

参见 [提交规范](#提交规范)

---

## 代码规范

### Python 代码规范

我们遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范：

```python
# ✅ 好的示例
def extract_colors(image_url: str, n_colors: int = 4) -> Dict[str, Any]:
    """
    从图片中提取主要颜色
    
    Args:
        image_url: 图片URL
        n_colors: 提取颜色数量，默认4
    
    Returns:
        包含颜色信息的字典
    """
    pass


# ❌ 避免的示例
def extractColors(url,n=4):
    pass
```

### 代码格式化工具

推荐使用：

- **Black** - 代码格式化
- **isort** - import 排序
- **flake8** - 代码检查
- **mypy** - 类型检查

```bash
# 格式化代码
black src/

# 检查代码
flake8 src/

# 类型检查
mypy src/
```

### 文档字符串规范

使用 Google 风格的文档字符串：

```python
def function_name(param1: str, param2: int) -> bool:
    """
    函数简短描述
    
    详细描述（可选）
    
    Args:
        param1: 参数1说明
        param2: 参数2说明
    
    Returns:
        返回值说明
    
    Raises:
        ValueError: 何时抛出异常
    
    Example:
        >>> function_name("test", 42)
        True
    """
    pass
```

---

## 提交规范

我们使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

### 提交格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type 类型

- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式调整（不影响功能）
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动
- `perf`: 性能优化

### 示例

```bash
# 新功能
git commit -m "feat: 添加批量处理功能"

# Bug 修复
git commit -m "fix: 修复颜色命名重复问题"

# 文档更新
git commit -m "docs: 更新API使用文档"

# 带 scope
git commit -m "feat(extractor): 支持PNG透明背景"

# 带详细描述
git commit -m "feat: 添加色彩氛围分析

- 支持多种氛围判断
- 根据亮度和饱和度动态计算
- 添加相关测试用例

Closes #123"
```

---

## Pull Request 流程

### 1. Push 到你的 Fork

```bash
git push origin feature/your-feature-name
```

### 2. 创建 Pull Request

1. 访问你 Fork 的仓库页面
2. 点击 "New Pull Request"
3. 选择你的分支
4. 填写 PR 模板

### 3. PR 标题规范

与提交信息规范相同：

```
feat: 添加批量处理功能
fix: 修复颜色命名重复问题
docs: 更新API使用文档
```

### 4. PR 描述模板

```markdown
## 📝 更改描述

清晰描述这个 PR 做了什么

## 🔗 相关 Issue

Closes #issue-number

## ✅ 测试

- [ ] 已添加测试用例
- [ ] 所有测试通过
- [ ] 代码覆盖率未降低

## 📸 截图（如适用）

添加截图展示更改效果

## ✔️ 检查清单

- [ ] 代码遵循项目规范
- [ ] 已更新相关文档
- [ ] 已添加必要注释
- [ ] 提交信息符合规范
```

### 5. 代码审查

- 响应审查意见
- 及时更新代码
- 保持讨论专业和友好

### 6. 合并

维护者会审查你的 PR，如果通过：

- ✅ 会合并到 main 分支
- 🏷️ 会添加相关标签
- 📝 会在 CHANGELOG 中记录

---

## 🙋 获取帮助

如果你有任何问题：

1. 查看 [文档](./docs/)
2. 搜索 [Issues](https://github.com/whitedoris091-debug/chinese-color-extractor/issues)
3. 提出新的 [Issue](https://github.com/whitedoris091-debug/chinese-color-extractor/issues/new)
4. 发送邮件到：whitedoris091@gmail.com

---

## 📄 许可证

通过贡献代码，你同意你的代码将以 MIT 许可证授权。

---

<div align="center">

**感谢你的贡献！🎉**

</div>
